/* Declarative benchmark & Pareto dataset for HTTP/3 & QUIC transport deck (window.DECK_RESULTS). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_RESULTS = {
    schema: 'deckwright-results/v1',
    status: 'campaign_final',
    status_labels: {
      campaign_preview: 'Testbed Preview',
      campaign_partial: 'Partial Sweep',
      campaign_final: 'Verified Testbed'
    },
    generated_at: '2026-12-20',
    slots: {
      'summary-kpis': {
        kind: 'kpis',
        compact: true,
        items: [
          { label: 'P99 TTFB Reduction', value: '-42', unit: '%', sub: '60 ms RTT / 2% random loss', badge: 'vs HTTP/2', tooltip: '32-resource multiplexed page fetch on impaired Wi-Fi profile' },
          { label: 'Wi-Fi -> 5G Roam Drops', value: '0.0', unit: '%', sub: 'CID + PATH_CHALLENGE < 1 RTT', badge: 'seamless', tooltip: 'Zero interrupted streams across 500 forced NAT IP rebindings' },
          { label: 'UDP GSO Batch Speedup', value: '2.1', unit: 'x Gbps/core', sub: '64-pkt UDP_SEGMENT vs sendmsg', badge: 'Linux GSO', tooltip: 'User-space QUIC throughput per CPU core with GSO+GRO+eBPF enabled' },
          { label: 'Resumed Handshake RTTs', value: '0', unit: 'RTT (GET)', sub: '1-RTT cold vs 2-3 RTT TCP+TLS', badge: 'RFC 9001', tooltip: 'Idempotent HTTP/3 GET transmitted inside first client datagram flight' }
        ]
      },
      'pareto-main': {
        kind: 'pareto',
        cols: 2,
        x_unit: 'Mbps',
        y_unit: 'Mbps/CPU%',
        views: ['lossy2', 'roam5', 'fiber0'],
        view_labels: { lossy2: '2% Wi-Fi', roam5: '5% Roam', fiber0: '0% Fiber' },
        workload_slot: 'pareto-workload',
        workload_label: '32 Concurrent Streams - BBR Pacing - AES-128-GCM',
        limits_slot: 'pareto-limits',
        limits: [
          'Linux 6.8 testbed with tc-netem loss/RTT and dual-interface NAT rebind',
          'On 0% loss 2 ms datacenter links, kernel TCP TSO retains ~14% CPU lead',
          '0-RTT early data restricted exclusively to idempotent GET requests',
          'Enterprise UDP-443 block rates (~3-5%) require Alt-Svc TCP fallback'
        ],
        candidates: [
          { slug: 'quic-gso', short: 'QUIC+GSO', label: 'HTTP/3 QUIC (GSO+eBPF)', sub: '64-pkt batch + BBR' },
          { slug: 'h2-tcp', short: 'H2/TCP', label: 'HTTP/2 (Kernel TCP+kTLS)', sub: 'TSO + SACK + BBR' },
          { slug: 'h1-pool', short: 'H1x6', label: 'HTTP/1.1 (6x TCP Pool)', sub: '6 Sockets + TLS 1.3' },
          { slug: 'quic-nogso', short: 'QUIC-Raw', label: 'HTTP/3 QUIC (No GSO)', sub: '1 sendmsg / datagram' }
        ],
        points: [
          { cand: 0, meta: ['16 streams - GSO 64', 'P99 98 ms @ 2% loss'], views: { lossy2: [310, 8.6], roam5: [145, 5.2], fiber0: [4200, 38.0] } },
          { cand: 0, meta: ['32 streams - GSO 64', 'P99 112 ms @ 2% loss'], views: { lossy2: [465, 9.4], roam5: [215, 5.9], fiber0: [6800, 41.5] } },
          { cand: 0, meta: ['64 streams - GSO 64', 'P99 134 ms @ 2% loss'], views: { lossy2: [540, 8.9], roam5: [248, 5.5], fiber0: [8400, 39.2] } },
          { cand: 1, meta: ['16 streams - TCP TSO', 'Global HoL stall on loss'], views: { lossy2: [165, 5.5], roam5: [58, 2.2], fiber0: [4600, 44.5] } },
          { cand: 1, meta: ['32 streams - TCP TSO', 'Global HoL stall on loss'], views: { lossy2: [210, 5.8], roam5: [74, 2.4], fiber0: [7400, 48.0] } },
          { cand: 1, meta: ['64 streams - TCP TSO', 'Global HoL stall on loss'], views: { lossy2: [228, 5.4], roam5: [82, 2.1], fiber0: [9200, 46.2] } },
          { cand: 2, meta: ['6 TCP sockets', '6x TLS state overhead'], views: { lossy2: [275, 4.1], roam5: [92, 1.7], fiber0: [3800, 22.0] } },
          { cand: 2, meta: ['6 TCP sockets - burst', 'Queue HoL > 6 items'], views: { lossy2: [315, 3.9], roam5: [104, 1.6], fiber0: [5100, 20.5] } },
          { cand: 3, meta: ['32 streams - No GSO', '1 syscall per 1200 B pkt'], views: { lossy2: [390, 4.2], roam5: [190, 2.8], fiber0: [3100, 17.5] } },
          { cand: 3, meta: ['64 streams - No GSO', 'Syscall CPU saturated'], views: { lossy2: [430, 3.9], roam5: [208, 2.6], fiber0: [3650, 16.2] } }
        ]
      }
    }
  };
})();
