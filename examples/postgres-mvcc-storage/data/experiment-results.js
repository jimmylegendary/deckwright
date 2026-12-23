/* Declarative benchmark & Pareto dataset for PostgreSQL MVCC storage deck (window.DECK_RESULTS). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_RESULTS = {
    schema: 'deckwright-results/v1',
    status: 'campaign_final',
    status_labels: {
      campaign_preview: 'Preview Run',
      campaign_partial: 'Partial Matrix',
      campaign_final: 'Verified Benchmark'
    },
    generated_at: '2026-12-20',
    slots: {
      'summary-kpis': {
        kind: 'kpis',
        compact: true,
        items: [
          { label: 'Sustained TPC-B OLTP', value: '94.2', unit: 'K TPS', sub: '16-core NVMe - LZ4 WAL FPW', badge: 'PG 17.2', tooltip: 'pgbench scale 500 (75M accounts) with synchronous fdatasync ON' },
          { label: 'In-Page HOT Update Ratio', value: '97.4', unit: '%', sub: 'fillfactor=85 - 5 sec indexes', badge: 'zero idx bloat', tooltip: 'Percentage of non-key updates chained inside the same 8 KiB page' },
          { label: 'Index-Only VM Read QPS', value: '610', unit: 'K QPS', sub: '99.8% Visibility Map skip', badge: 'lock-free', tooltip: 'Point & range covering index scans skipping heap page fetches' },
          { label: 'TidStore Vacuum Memory', value: '20', unit: 'x smaller', sub: 'Radix tree vs PG 16 flat array', badge: 'PG 17 Radix', tooltip: 'Memory required to hold dead tuple IDs during large table vacuum' }
        ]
      },
      'pareto-main': {
        kind: 'pareto',
        cols: 2,
        x_unit: 'K TPS',
        y_unit: 'TPS / MB-written',
        views: ['tpcb', 'hotupd', 'idxread'],
        view_labels: { tpcb: 'TPC-B Mixed', hotupd: 'Non-Key Update', idxread: 'Index-Only Read' },
        workload_slot: 'pareto-workload',
        workload_label: '75M Rows (Scale 500) - 5 Indexes - NVMe ext4 - fsync ON',
        limits_slot: 'pareto-limits',
        limits: [
          'Single 16-core EPYC host with 64 GiB RAM and enterprise NVMe SSD',
          'HOT gains apply only when updated columns are absent from indexes',
          'All configurations enforce durable WAL/redo fsync on commit',
          'Multi-hour checkpoint steady state (checkpoint_timeout = 15min)'
        ],
        candidates: [
          { slug: 'pg17-hot', short: 'PG17+HOT', label: 'PG 17 (HOT + LZ4 WAL)', sub: 'fillfactor=85 + LZ4 FPW' },
          { slug: 'innodb', short: 'InnoDB', label: 'MySQL 8.4 InnoDB', sub: 'Clustered PK + DWB' },
          { slug: 'rocksdb', short: 'RocksDB', label: 'MyRocks LSM-Tree', sub: 'Zstd Leveled SST' },
          { slug: 'pg-nohot', short: 'PG-ff100', label: 'PG 17 (Idx Churn / No-HOT)', sub: 'fillfactor=100 + Raw FPW' }
        ],
        points: [
          { cand: 0, meta: ['32 clients - WAL LZ4', 'P99 1.1 ms - HOT 98%'], views: { tpcb: [62, 420], hotupd: [88, 690], idxread: [410, 4800] } },
          { cand: 0, meta: ['64 clients - WAL LZ4', 'P99 1.8 ms - HOT 97%'], views: { tpcb: [94.2, 395], hotupd: [134, 640], idxread: [610, 4650] } },
          { cand: 0, meta: ['128 clients - WAL LZ4', 'P99 3.4 ms - HOT 96%'], views: { tpcb: [108, 355], hotupd: [152, 585], idxread: [680, 4400] } },
          { cand: 1, meta: ['32 clients - 16K DWB', 'P99 1.3 ms - Undo ON'], views: { tpcb: [58, 310], hotupd: [84, 520], idxread: [340, 3900] } },
          { cand: 1, meta: ['64 clients - 16K DWB', 'P99 2.1 ms - Undo ON'], views: { tpcb: [86, 290], hotupd: [126, 495], idxread: [490, 3750] } },
          { cand: 1, meta: ['128 clients - 16K DWB', 'P99 4.0 ms - Undo ON'], views: { tpcb: [98, 265], hotupd: [142, 450], idxread: [545, 3500] } },
          { cand: 2, meta: ['32 clients - Leveled SST', 'P99 1.9 ms - Zstd'], views: { tpcb: [49, 465], hotupd: [76, 740], idxread: [185, 2200] } },
          { cand: 2, meta: ['64 clients - Leveled SST', 'P99 3.1 ms - Zstd'], views: { tpcb: [74, 440], hotupd: [112, 710], idxread: [265, 2050] } },
          { cand: 3, meta: ['32 clients - No HOT', '5 B-tree splits + raw FPW'], views: { tpcb: [34, 98], hotupd: [35, 115], idxread: [380, 3100] } },
          { cand: 3, meta: ['64 clients - No HOT', '5 B-tree splits + raw FPW'], views: { tpcb: [48, 86], hotupd: [49, 102], idxread: [550, 2950] } }
        ]
      }
    }
  };
})();
