/* Declarative benchmark & Pareto dataset for WebAssembly & WASI sandbox deck (window.DECK_RESULTS). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_RESULTS = {
    schema: 'deckwright-results/v1',
    status: 'campaign_final',
    status_labels: {
      campaign_preview: 'Baseline Preview',
      campaign_partial: 'Partial Run',
      campaign_final: 'Verified Benchmark'
    },
    generated_at: '2026-12-20',
    slots: {
      'summary-kpis': {
        kind: 'kpis',
        compact: true,
        items: [
          { label: 'Pooled Cold Instantiation', value: '18.4', unit: 'us P50', sub: '31 us P99 - fresh per request', badge: '0 mmap()', tooltip: 'Wasmtime PoolingAllocationConfig with CoW data reset on x86_64' },
          { label: 'Active Sandbox Density', value: '10.4', unit: 'K / GiB', sub: '~96 KiB dirty state per slot', badge: '300x vs VM', tooltip: 'Concurrent resident isolated instances per GiB of physical DRAM' },
          { label: 'AOT + Guard-Page Speed', value: '0.88', unit: 'x native', sub: '128-bit Wasm SIMD vs clang -O3', badge: 'Sightglass', tooltip: 'Geometric mean across Sightglass codec, hash, and parser benchmarks' },
          { label: 'Ambient Host Authority', value: '0', unit: 'syscalls', sub: 'Explicit WASI 0.2 handles only', badge: 'least-priv', tooltip: 'Zero ambient filesystem, env, or network sockets exposed by default' }
        ]
      },
      'pareto-main': {
        kind: 'pareto',
        cols: 2,
        x_unit: 'K req/s',
        y_unit: 'Sandboxes / GiB',
        views: ['coldburst', 'edgejson', 'cpuimg'],
        view_labels: { coldburst: 'Cold-Start Burst', edgejson: 'Edge JSON UDF', cpuimg: 'CPU Image SIMD' },
        workload_slot: 'pareto-workload',
        workload_label: '16-Core EPYC - Fresh Sandbox Per Request (Where Supported)',
        limits_slot: 'pareto-limits',
        limits: [
          'Wasmtime & V8 spawn fresh contexts; Firecracker & OCI reuse warm pool on Edge/SIMD',
          'Cranelift AOT trails LLVM -O3 native code by ~10-15% on register-heavy SIMD loops',
          'WASI 0.2 excludes POSIX fork(), sysv shm, and raw packet sockets by design',
          'Hostile multi-tenant clouds layer Wasmtime pools inside per-tenant KVM workers'
        ],
        candidates: [
          { slug: 'wasmtime', short: 'Wasmtime', label: 'Wasmtime 27 (Pooling AOT)', sub: 'Guard Pages + WASI 0.2' },
          { slug: 'v8iso', short: 'V8-Isolate', label: 'V8 Isolate (Snapshot)', sub: 'workerd Heap Cage' },
          { slug: 'firecracker', short: 'Firecracker', label: 'Firecracker MicroVM', sub: 'KVM EPT + Warm/Snap' },
          { slug: 'oci', short: 'OCI-runc', label: 'Linux OCI Container', sub: 'cgroups + seccomp' }
        ],
        points: [
          { cand: 0, meta: ['64 slots/core - 18 us init', 'Fresh wipe every call'], views: { coldburst: [420, 10400], edgejson: [285, 9200], cpuimg: [18.5, 4800] } },
          { cand: 0, meta: ['128 slots/core - 21 us init', 'Fresh wipe every call'], views: { coldburst: [640, 9800], edgejson: [410, 8600], cpuimg: [24.2, 4400] } },
          { cand: 0, meta: ['256 slots/core - 29 us init', 'Fresh wipe every call'], views: { coldburst: [780, 9100], edgejson: [495, 7900], cpuimg: [26.8, 4100] } },
          { cand: 1, meta: ['Isolate snapshot - 1.8 ms', '2.6 MiB base heap'], views: { coldburst: [8.8, 390], edgejson: [310, 360], cpuimg: [11.4, 290] } },
          { cand: 1, meta: ['Warm isolate reuse', '3.4 MiB active heap'], views: { coldburst: [14.2, 340], edgejson: [440, 310], cpuimg: [15.2, 260] } },
          { cand: 2, meta: ['Snapshot restore ~9 ms', '32 MiB guest VM'], views: { coldburst: [1.6, 32], edgejson: [195, 30], cpuimg: [27.4, 28] } },
          { cand: 2, meta: ['Cold kernel boot ~125 ms', '36 MiB guest VM'], views: { coldburst: [0.13, 28], edgejson: [260, 27], cpuimg: [30.5, 26] } },
          { cand: 3, meta: ['Cold runc init ~380 ms', '64 MiB alpine/glibc'], views: { coldburst: [0.04, 16], edgejson: [245, 15], cpuimg: [31.0, 14] } },
          { cand: 3, meta: ['Warm container pool', '72 MiB resident'], views: { coldburst: [0.09, 14], edgejson: [330, 14], cpuimg: [31.2, 13] } }
        ]
      }
    }
  };
})();
