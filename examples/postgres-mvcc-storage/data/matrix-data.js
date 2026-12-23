/* Multi-lens storage engine comparison dataset (window.DECK_MATRIX). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_MATRIX = {
    col_class_label: 'Architecture',
    col_tool_label: 'Engine',
    col_tool_sub: 'Release',
    note_labels: { w: 'Concurrency', k: 'Indexing', s: 'Recovery' },
    classes: [
      { id: 'heap', name: 'Heap-Append MVCC', sub: 'Slotted page + ctid chain' },
      { id: 'undo', name: 'In-Place + Undo Log', sub: 'Clustered B-tree + rollback seg' },
      { id: 'lsm', name: 'LSM / Page-Frame', sub: 'Compaction or embedded WAL' }
    ],
    lenses: {
      t1: {
        short: 'T1 Concurrency & Scan Speed',
        text: 'MVCC Model & Lookup Path',
        foot: 'Grades score structural access speed; measured TPS appears in the lookup column.',
        grades: [
          ['w1', 'Snapshot', 'Readers'],
          ['w2', 'Sec Index', 'Lookup'],
          ['k', 'PK Range', 'Locality'],
          ['s1', 'Idx-Only', 'Scan'],
          ['s2', 'Bulk Scan', 'AIO']
        ]
      },
      t2: {
        short: 'T2 Write Amplification (Higher = Leaner)',
        text: 'Update Path & Torn-Page Guard',
        foot: 'Higher grades denote fewer bytes written per logical row mutation.',
        grades: [
          ['w', 'Non-Key Upd', 'HOT / In-Place'],
          ['k', 'Key Update', 'Idx Churn'],
          ['s', 'Torn Guard', 'FPW vs DWB']
        ]
      },
      t3: {
        short: 'T3 Recovery & Operational Stability',
        text: 'Crash Restart & Space Reclamation',
        foot: 'Compares post-crash open latency, long-abort behavior, and GC predictability.',
        grades: [
          ['w', 'Long Abort', 'Rollback'],
          ['k', 'Crash Open', 'No-Undo'],
          ['s', 'GC Stability', 'Vacuum/Purge']
        ]
      }
    },
    tools: [
      {
        id: 'pg17', cls: 'heap', core: true, primary: true, badge_impl: 'PostgreSQL 17', name: 'PostgreSQL 17 (Heap+HOT)', when: '2024 - Slotted Heap + TidStore',
        t1: { m: 'xmin/xmax heap versions + direct 6B TID B-trees', acc: '94.2K TPC-B TPS - 610K idx-only QPS', w1: 'Highest', w2: 'Highest', k: 'Mid-High', s1: 'High', s2: 'Highest', n: { w: 'Zero read locks; hint bits cache CLOG commit state', k: 'Secondary B-trees point directly to 6-byte heap TID', s: 'PG 17 streaming read_stream API prefetches sequential & bitmap scans' } },
        t2: { m: 'In-page HOT ctid chain + LZ4/Zstd WAL FPW', w: 'High', k: 'Low-Mid', s: 'Mid-High' },
        t3: { m: 'O(1) CLOG abort + zero-undo crash open + Radix Vacuum', w: 'Highest', k: 'Highest', s: 'Mid-High' },
        insp: {
          facts: ['HOT updates keep secondary B-tree indexes untouched when fillfactor headroom exists', 'PG 17 Radix-tree TidStore shrinks vacuum dead-tuple memory up to 20x'],
          trade: 'Instant rollbacks and direct secondary indexes in exchange for XID freeze and fillfactor tuning',
          caveat: ['Updating an indexed column disables HOT and writes every index on the table'],
          src: 'PostgreSQL 17 src/backend/access/heap & Release Notes'
        }
      },
      {
        id: 'innodb', cls: 'undo', core: true, name: 'MySQL 8.4 InnoDB', when: '2024 - Clustered B-Tree + Undo',
        t1: { m: 'Clustered PK B-tree + rollback segment undo chain', acc: 'Fast PK scan / 2-hop secondary index lookup', w1: 'Highest', w2: 'Mid', k: 'Highest', s1: 'Highest', s2: 'Mid-High', n: { w: 'In-place leaf update keeps secondary indexes untouched on non-PK updates', k: 'Secondary index leaf stores PK value, requiring second PK B-tree traversal' } },
        t2: { m: 'In-place non-PK update + 16 KiB Doublewrite Buffer', w: 'Highest', k: 'Mid', s: 'Mid' },
        t3: { m: 'Synchronous undo replay on abort + background purge', w: 'Low', k: 'Mid', s: 'High' },
        insp: {
          facts: ['Rows physically ordered by Primary Key; secondary indexes hold logical PK copies', '16 KiB Doublewrite Buffer writes dirty pages twice instead of WAL full-page images'],
          trade: 'Superior PK range locality and non-key update stability, but expensive secondary lookups and long aborts',
          caveat: ['Large aborted transactions block on random undo application'],
          src: 'MySQL 8.4 InnoDB Storage Engine Internals Manual'
        }
      },
      {
        id: 'rocksdb', cls: 'lsm', core: true, name: 'RocksDB (MyRocks)', when: '2024 - Leveled LSM-Tree',
        t1: { m: 'MemTable + immutable SSTables + Bloom filters', acc: 'High ingest / multi-level range-merge CPU cost', w1: 'High', w2: 'Mid-High', k: 'Mid', s1: 'Mid-High', s2: 'Mid', n: { k: 'Point lookups check Bloom filters across L0..Ln SST levels' } },
        t2: { m: 'Sequential WAL + background leveled SST compaction', w: 'High', k: 'High', s: 'Highest' },
        t3: { m: 'Copy-on-write SST immunity + compaction I/O pacing', w: 'High', k: 'High', s: 'Mid-High' },
        insp: {
          facts: ['Never overwrites SST blocks in place, eliminating torn-page doublewrite taxes', 'Prefix dictionary & Zstd compression achieve 2-3x smaller disk footprint'],
          trade: 'Ideal for high-churn ingestion and dense flash storage; higher CPU per point/range read',
          src: 'Matsunobu et al., MyRocks: LSM-Tree Database Storage (VLDB 2020)'
        }
      },
      {
        id: 'sqlite', cls: 'lsm', core: false, name: 'SQLite 3.47 (WAL Mode)', when: '2024 - Embedded Page-Frame WAL',
        t1: { m: 'Append-only page-frame WAL + shm wal-index', acc: 'Concurrent readers / 1 serialized writer lock', w1: 'High', w2: 'High', k: 'High', s1: 'High', s2: 'Mid' },
        t2: { m: 'Full 4 KiB page frame appended per transaction touch', w: 'Low-Mid', k: 'Low-Mid', s: 'High' },
        t3: { m: 'Passive/TRUNCATE checkpointing; zero background daemon', w: 'High', k: 'High', s: 'Mid' },
        insp: {
          facts: ['Appends full modified 4 KiB B-tree pages to -wal file; readers check wal-index hash', 'Zero server process -- runs in-process with microsecond local read latency'],
          trade: 'Unmatched embedded simplicity, bounded by single-writer serialization',
          src: 'SQLite Write-Ahead Logging Specification (sqlite.org/wal.html)'
        }
      },
      {
        id: 'pg_undo_target', cls: 'undo', core: true, goal: true, badge_goal: 'Extension TAM', name: 'PG + Undo TAM (OrioleDB)', when: 'Ecosystem - Pluggable Undo AM',
        t1: { m: 'Page-level undo + dual-pointer B-tree on PG executor', w1: { goal: 'Highest' }, w2: { goal: 'High' }, k: { goal: 'Highest' }, s1: { goal: 'Highest' }, s2: { goal: 'Highest' } },
        t2: { m: 'In-place row update + 64-bit XID (no wraparound freeze)', w: { goal: 'Highest' }, k: { goal: 'Mid-High' }, s: { goal: 'High' } },
        t3: { m: 'Eliminates XID wraparound vacuum via undo retention', w: { goal: 'Mid' }, k: { goal: 'High' }, s: { goal: 'Highest' } },
        insp: {
          facts: ['Uses PostgreSQL Table Access Method hooks to swap heap storage for undo-backed B-trees', 'Removes 32-bit XID wraparound freezing while keeping SQL planner compatibility'],
          trade: 'Evaluated separately from core PostgreSQL 17 heap guarantees',
          src: 'PostgreSQL Pluggable Table AM API & OrioleDB Architecture'
        }
      }
    ]
  };
})();
