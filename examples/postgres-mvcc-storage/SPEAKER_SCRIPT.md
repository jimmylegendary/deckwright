# PostgreSQL MVCC, Heap Tuples & ARIES WAL Recovery -- Production Speaker Script & Interactive Demo Cues (8 Slides)

- **Launch Presenter View**: Press `S` on the deck to open the 4-card Presenter Window (or press `N` to toggle the bottom notes drawer).
- **Two-Way Remote Widget Control**: Clicking any green action chip (`Click: ...`) in Presenter View simultaneously switches the active widget state (tabs, matrix rows, counterfactual toggles, sequence steps, Pareto views, and chapter FAQs) on both the audience projector window and the presenter preview.

---

## Slide 01 - Cover
> **Slide Headline**: PostgreSQL MVCC, Heap Tuples & ARIES WAL Recovery

- **Step 1** - `[Gaze: Subtitle under main title]`
  Welcome everyone. Every production engineer eventually hits a moment where PostgreSQL flies through 100,000 queries a second or stalls under dead-tuple bloat. Today we open the hood on **multi-version concurrency control, Heap-Only Tuples, and ARIES write-ahead logging** to see exactly why those behaviors happen.

- **Step 2** - `[Gesture: Five-stage storage pipeline 01 to 05]`
  Trace the five blocks across the middle diagram. Readers take a lock-free xmin/xmax snapshot, scan 8 KiB slotted buffer pages, follow in-page HOT redirect chains without touching B-tree indexes, and rely on **LSN-ordered WAL records plus background Radix-tree vacuuming** to keep disk usage bounded.

- **Q&A Defense**: **Defense Memo (Cover)** -- "Why didn't PostgreSQL adopt in-place undo logs from day one?" -> Stonebraker's original Postgres design prioritized instant zero-I/O transaction rollback and time-travel versioning; PG 17's Radix TidStore and HOT pruning mitigate most heap-GC overhead.

---

## Slide 02 - MVCC Storage Design Space
> **Slide Headline**: 3 Axes x 3 Lenses -- Concurrency, Write Amplification & Crash Recovery

- **Step 1** - `[Gaze: Left 3x3 storage evaluation grid (Panel A)]`
  Every transactional storage engine makes an irrevocable bet on where old row versions live. On the left grid, we score Snapshot isolation, Secondary indexing, and Crash recovery across **three independent lenses**: T1 concurrency, T2 write amplification cost, and T3 operational stability. Lower write amplification earns a higher T2 score.

- **Step 2** - `[Gaze: Right versioning spectrum 01 to 04 (Panel B)]`
  Compare the four architectures on the right. InnoDB overwrites rows in place and pushes old bytes to an undo segment, which keeps heap pages tidy until a massive batch aborts and spends minutes replaying undo records. PostgreSQL appends new tuple versions so **any abort finishes instantaneously in ten microseconds**.

- **Q&A Defense**: **Defense Memo (Framing)** -- "Doesn't InnoDB avoid vacuum entirely?" -> No. InnoDB still runs background purge threads to clean history-list undo segments and delete-marked secondary index entries; runaway long transactions stall InnoDB purge just like PG vacuum.

---

## Slide 03 - 3-Lens Storage Engine Matrix
> **Slide Headline**: Relational & KV Transactional Storage Engine Matrix

- **Step 1** - `[Click: T1 Concurrency & Scan]` (`lens:t1`) `[Click: PostgreSQL 17 Row]` (`tool:pg17`)
  Click through the matrix rows to inspect primary source trade-offs on the right. Under T1 Concurrency, **PostgreSQL 17 Heap plus HOT** delivers direct 6-byte TID secondary index lookups without traversing a clustered primary key B-tree, while Visibility Map bits keep analytical index-only scans fast.

- **Step 2** - `[Click: InnoDB Row]` (`tool:innodb`) `[Click: T2 Write Amplification]` (`lens:t2`)
  Select MySQL InnoDB and switch to T2 Write Amplification. Clustered primary keys excel on PK range scans, yet every secondary index stores the full primary key payload and uses a 16 KiB doublewrite buffer.

- **Step 3** - `[Click: T3 Recovery & Ops]` (`lens:t3`) `[Click: Full View]` (`view:full`) `[Click: Core Engines]` (`view:core`)
  Flip to T3 Recovery, open Full View to see SQLite WAL, and return to Core Engines. Notice why **PostgreSQL restarts cleanly with zero undo phase**: uncommitted rows sit harmlessly in the heap and remain invisible via two-bit CLOG lookups.

- **Q&A Defense**: **Defense Memo (Matrix)** -- "When does RocksDB beat both PostgreSQL and InnoDB?" -> On write-dominated append/timeseries ingestion where small random updates would dirty 8-16 KiB B-tree pages; RocksDB trades higher range-query CPU for sequential SST compaction.

---

## Slide 04 - Storage Subsystem Map
> **Slide Headline**: PostgreSQL 17 Storage Map -- ProcArray Snapshots to Radix Vacuum

- **Step 1** - `[Click: Snapshot]` (`select:snapshot`) `[Click: shared-buffer-pool]` (`select:buffers`) `[Click: heap-hot-updater]` (`select:hot`)
  Click through the six subsystems on our storage map. At the top, ProcArray builds an MVCC snapshot without locking any table rows. Inside the middle tier, **shared-buffer-pool** caches 8 KiB slotted pages while **heap-hot-updater** chains updated versions inside the exact same page so secondary B-tree indexes never move.

- **Step 2** - `[Click: xlog-wal-writer]` (`select:wal`) `[Click: undo-table-am]` (`select:undotam`) `[Click: autovacuum]` (`select:vacuum`)
  Every dirty buffer obeys the WAL-before-data rule enforced by **xlog-wal-writer**. Down at the base, PostgreSQL 17 replaces flat dead-tuple arrays with a compressed **Radix-tree TidStore**, cutting vacuum RAM by an order of magnitude while external Undo Table Access Methods remain modular.

- **Q&A Defense**: **Defense Memo (Architecture Map)** -- "Why do clean SELECT queries sometimes dirty pages in PostgreSQL?" -> The first reader that checks pg_xact after a transaction commits sets HEAP_XMIN_COMMITTED hint bits on the tuple header so all future readers skip CLOG lookups.

---

## Slide 05 - Counterfactual Storage Ablation
> **Slide Headline**: Counterfactual Ablation -- Why HOT, Visibility Map & FPW All Matter

- **Step 1** - `[Click: heap-only-tuples OFF]` (`cf:hot`) `[Click: visibility-map OFF]` (`cf:vm`)
  Watch what happens when we disable each storage safeguard. Toggle **heap-only-tuples OFF** first: because pages lack headroom, every single status update allocates a cross-page tuple and writes five separate B-tree leaf pages, multiplying WAL volume 4.2x. Toggle **visibility-map OFF** next: because PostgreSQL indexes omit transaction IDs, every covering query must fetch the heap page anyway.

- **Step 2** - `[Click: full-page-writes OFF]` (`cf:fpw`) `[Click: Restore All ON]` (`cf:all`)
  Now flip **full-page-writes OFF**. Benchmarks look artificially fast right until power drops mid-flush on a 4 KiB Linux filesystem, leaving a half-written 8 KiB block that WAL deltas cannot replay. Restoring all three switches balances speed with mathematical crash safety.

- **Q&A Defense**: **Defense Memo (Ablation)** -- "How do we tame the WAL spike caused by full_page_writes right after a checkpoint?" -> Enable wal_compression = lz4 or zstd and spread checkpoint_completion_target = 0.9 so FPI writes trickle smoothly across the interval.

---

## Slide 06 - ARIES Crash Recovery Stepper
> **Slide Headline**: Zero-Undo Crash Recovery -- Redo Pointer to Instant Client Readiness

- **Step 1** - `[Click: Step 1 Redo Pointer]` (`step:1`) `[Click: Step 2 FPI Restore]` (`step:2`)
  Trace what runs right after an unclean reboot. Step 1 reads pg_control to locate the Redo LSN where the last completed checkpoint began. Step 2 is the torn-page cure: whenever a WAL record carries a **compressed 8 KiB Full-Page Image**, recovery overwrites that block blindly without trusting broken bytes on disk.

- **Step 2** - `[Click: Step 3 LSN Redo]` (`step:3`) `[Click: Step 4 Instant Open]` (`step:4`)
  At Step 3, subsequent physiological deltas compare their LSN against the page header pd_lsn and replay forward with async I/O prefetching. Then look at Step 4: unlike traditional ARIES engines that block traffic to run a backward undo pass, **PostgreSQL opens client connections immediately** because crashed XIDs default to aborted in pg_xact.

- **Q&A Defense**: **Defense Memo (Stepper)** -- "Why is redo_lsn earlier than checkpoint_lsn in Step 1?" -> Checkpoints stream dirty buffers over minutes while concurrent transactions keep running; recovery must start from the LSN captured when the checkpoint began, not when it finished.

---

## Slide 07 - OLTP Benchmarks & Pareto
> **Slide Headline**: Transactional Throughput vs. NVMe Write-Efficiency Pareto

- **Step 1** - `[Click: TPC-B Mixed]` (`pview:tpcb`)
  Every metric here renders from one external data file. Scan the four top KPIs first: 94.2K mixed TPC-B TPS, 97.4% HOT chain efficiency with fillfactor 85, and 20x lower vacuum RAM from TidStore. On the TPC-B view, **LZ4 WAL compression plus HOT** puts PostgreSQL 17 right on the global frontier.

- **Step 2** - `[Click: Non-Key HOT Update]` (`pview:hotupd`) `[Click: Index-Only Read]` (`pview:idxread`)
  Switch to Non-Key HOT Update to see fillfactor=85 outperform fillfactor=100 by 2.7x, then click Index-Only Read where **Visibility Map bitmaps reach 610K queries per second** with almost zero disk traffic. Keep the right-hand boundary card in mind: updating indexed keys directly disables HOT and shifts favor toward LSM or undo engines.

- **Q&A Defense**: **Defense Memo (Pareto)** -- "Doesn't fillfactor=85 waste 15% of RAM and disk capacity?" -> Only on heavily updated hot tables; read-mostly fact tables keep fillfactor=100, and saving 5 B-tree index splits more than pays back the 15% heap reservation.

---

## Slide 08 - PostgreSQL Storage FAQ
> **Slide Headline**: Four Classic Internals Questions -- Aborts, XID Freeze, HOT & FPW

- **Step 1** - `[Click: Q1 Append vs. Undo]` (`select:q1`) `[Click: Q2 XID Freezing]` (`select:q2`)
  Let us wrap up with four practical production takeaways. First, appending tuple versions makes transaction rollback an **instantaneous two-bit flip in pg_xact** and removes the crash-recovery undo phase completely. Second, setting the all-frozen Visibility Map bit ensures cold historical partitions are never scanned again for XID wraparound.

- **Step 2** - `[Click: Q3 HOT Rules]` (`select:q3`) `[Click: Q4 Full-Page Writes]` (`select:q4`)
  Third, audit your hot tables to keep frequently mutated status or counter columns out of secondary indexes and set fillfactor to 85 so HOT pruning reclaims space inline. Fourth, never disable **full_page_writes on standard 4 KiB ext4 or XFS mounts**; turn on LZ4 WAL compression instead. Questions are welcome.

- **Q&A Defense**: **Defense Memo (FAQ)** -- "Why didn't PostgreSQL simply switch XIDs from 32-bit to 64-bit in every tuple header?" -> Doubling xmin and xmax would add 8 bytes to every single HeapTupleHeaderData row (+35% header bloat); 64-bit FullTransactionId + page-epoch extensions solve this without enlarging tuples.

---
