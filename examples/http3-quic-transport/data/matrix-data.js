/* Multi-lens web transport protocol comparison dataset (window.DECK_MATRIX). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_MATRIX = {
    col_class_label: 'Substrate',
    col_tool_label: 'Transport Stack',
    col_tool_sub: 'Standard',
    note_labels: { w: 'Latency', k: 'CPU / Offload', s: 'Mobility' },
    classes: [
      { id: 'quic', name: 'Encrypted UDP Streams', sub: 'User-space QUIC + TLS 1.3' },
      { id: 'tcp', name: 'Kernel TCP Byte Pipe', sub: 'OS socket + layered TLS' },
      { id: 'sctp', name: 'Message / Media Datagrams', sub: 'SCTP over DTLS or raw IP' }
    ],
    lenses: {
      t1: {
        short: 'T1 Tail Latency & Loss Isolation',
        text: 'Setup RTTs & Loss Behavior',
        foot: 'Grades score protocol latency mechanics; empirical lossy-link metrics appear in the middle column.',
        grades: [
          ['w1', 'Cold Setup', 'RTTs'],
          ['w2', 'Resume', '0-RTT'],
          ['k', 'Stream HoL', 'Loss Stall'],
          ['s1', 'ACK Ranges', 'Recovery'],
          ['s2', 'Header HoL', 'QPACK/HPACK']
        ]
      },
      t2: {
        short: 'T2 Host CPU & Kernel Offload (Higher = Lighter)',
        text: 'Syscall & NIC Offload Maturity',
        foot: 'Higher grades indicate lower server CPU cycles per gigabit delivered.',
        grades: [
          ['w', 'Batch I/O', 'TSO vs GSO'],
          ['k', 'Crypto Path', 'AEAD / kTLS'],
          ['s', 'NIC Hardware', 'Offload']
        ]
      },
      t3: {
        short: 'T3 Mobility & Anti-Ossification',
        text: 'Roaming & Middlebox Traversal',
        foot: 'Evaluates NAT survival, Wi-Fi-to-cellular migration, and wire-format evolvability.',
        grades: [
          ['w', 'NAT / FW', 'Pass Rate'],
          ['k', 'IP Roaming', 'Handoff'],
          ['s', 'Wire Upgrade', 'Cadence']
        ]
      }
    },
    tools: [
      {
        id: 'quicv1', cls: 'quic', core: true, primary: true, badge_impl: 'RFC 9000 / 9114', name: 'HTTP/3 over QUIC v1', when: '2021-2026 - UDP + TLS 1.3 + QPACK',
        t1: { m: 'Fused 1-RTT/0-RTT TLS 1.3 + independent UDP streams', acc: '-42% P99 TTFB @ 2% loss - 0% roam drop', w1: 'Highest', w2: 'Highest', k: 'Highest', s1: 'Highest', s2: 'High', n: { w: '1-RTT cold start; 0-RTT early data on resumed tickets', k: 'UDP GSO + eBPF CID steering narrows CPU gap to ~12%', s: 'Connection ID survives NAT rebinding & cellular handoff' } },
        t2: { m: 'User-space AEAD + Linux UDP_SEGMENT (GSO/GRO)', w: 'High', k: 'Mid-High', s: 'Mid' },
        t3: { m: 'Encrypted transport headers + Connection ID migration', w: 'High', k: 'Highest', s: 'Highest' },
        insp: {
          facts: ['Eliminates TCP byte-stream head-of-line blocking across multiplexed HTTP/3 requests', 'Monotonic packet numbers + up to 256 ACK ranges deliver exact RTT samples under loss'],
          trade: 'Dominates mobile and lossy WANs; ~10-15% higher CPU than kernel TCP TSO on lossless 100GbE',
          caveat: ['Requires Alt-Svc TCP fallback for ~3-5% UDP-blocked corporate networks'],
          src: 'IETF RFC 9000, RFC 9001, RFC 9002, RFC 9114, RFC 9204'
        }
      },
      {
        id: 'h2tcp', cls: 'tcp', core: true, name: 'HTTP/2 over TCP + TLS 1.3', when: 'RFC 9113 - Single TCP Socket',
        t1: { m: 'Layered TCP 3WHS -> TLS 1.3 -> single ordered byte stream', acc: '2 RTT cold start / 1 drop stalls all streams', w1: 'Mid', w2: 'Mid-High', k: 'Low', s1: 'Mid', s2: 'Low-Mid', n: { w: 'Kernel holds back all HTTP/2 frames behind a single missing TCP segment', k: 'Mature NIC TSO/LRO and kTLS sendfile offloads' } },
        t2: { m: 'Kernel TCP TSO/GRO + kTLS zero-copy NIC offload', w: 'Highest', k: 'Highest', s: 'Highest' },
        t3: { m: '4-tuple IP:Port lock + cleartext TCP header ossification', w: 'Highest', k: 'Lowest', s: 'Low' },
        insp: {
          facts: ['Universal 99.9% firewall traversal and lowest CPU cost on lossless datacenter links', 'TCP SACK limited to 3 ranges inside 40-byte TCP option header ceiling'],
          trade: 'Gold standard for lossless intra-DC traffic; degrades sharply on lossy mobile links',
          caveat: ['IP change on Wi-Fi->5G transition tears down TCP connection'],
          src: 'IETF RFC 9113 (HTTP/2) & RFC 9293 (TCP)'
        }
      },
      {
        id: 'webrtc_sctp', cls: 'sctp', core: true, name: 'WebRTC DataChannel (SCTP)', when: 'RFC 8831 - SCTP over DTLS/UDP',
        t1: { m: 'ICE + DTLS handshake + user-space SCTP messages', acc: '3-4 RTT setup / independent & partial-reliable streams', w1: 'Low', w2: 'Low-Mid', k: 'High', s1: 'Mid-High', s2: 'Mid-High', n: { w: 'Supports unordered and partially reliable game/media messages' } },
        t2: { m: 'Double framing (SCTP inside DTLS inside UDP)', w: 'Low-Mid', k: 'Mid', s: 'Low' },
        t3: { m: 'ICE STUN/TURN NAT traversal for peer-to-peer', w: 'High', k: 'High', s: 'Mid-High' },
        insp: {
          facts: ['Provides peer-to-peer NAT hole punching via ICE plus unordered message delivery', 'Triple handshake layering (ICE + DTLS + SCTP INIT) inflates cold setup latency'],
          trade: 'Built for P2P browser media/gaming, too heavy for general HTTP web requests',
          src: 'IETF RFC 8831 & RFC 8261 (SCTP over DTLS)'
        }
      },
      {
        id: 'h1_sharded', cls: 'tcp', core: false, name: 'HTTP/1.1 (6x TCP Shards)', when: 'RFC 9112 - Browser 6-Socket Pool',
        t1: { m: '6 independent TCP+TLS sockets per origin (1 req/socket)', acc: '6x TLS memory & slow-start / partial loss isolation', w1: 'Low-Mid', w2: 'Mid', k: 'Mid', s1: 'Mid', s2: 'Mid-High' },
        t2: { m: '6x separate congestion windows & TLS state contexts', w: 'Mid', k: 'Low-Mid', s: 'High' },
        t3: { m: 'Universal compatibility; severe queue HoL past 6 items', w: 'Highest', k: 'Lowest', s: 'Lowest' },
        insp: {
          facts: ['Accidentally outperforms single-socket HTTP/2 at >=2% loss because 5 of 6 TCP sockets keep moving', 'Multiplies handshake CPU, memory, and uncoordinated congestion bursts by 6x'],
          trade: 'Historical workaround that motivated QUIC multi-streaming',
          src: 'IETF RFC 9112 & Chromium QUIC Experiment Reports'
        }
      },
      {
        id: 'mpquic_draft', cls: 'quic', core: true, goal: true, badge_goal: 'IETF Draft', name: 'Multipath QUIC (MP-QUIC)', when: 'draft-ietf-quic-multipath',
        t1: { m: 'Simultaneous Wi-Fi + 5G packet-number spaces & bonding', w1: { goal: 'Highest' }, w2: { goal: 'Highest' }, k: { goal: 'Highest' }, s1: { goal: 'Highest' }, s2: { goal: 'High' } },
        t2: { m: 'Per-path AEAD nonce derivation + GSO pacing', w: { goal: 'High' }, k: { goal: 'Mid-High' }, s: { goal: 'Mid' } },
        t3: { m: 'Active-active multi-radio aggregation without drop', w: { goal: 'High' }, k: { goal: 'Highest' }, s: { goal: 'Highest' } },
        insp: {
          facts: ['Assigns dedicated Packet Number spaces per active network path for clean per-radio ACK tracking', 'Stripes or duplicates latency-critical streams across Wi-Fi and cellular simultaneously'],
          trade: 'Tracked separately from RFC 9000 v1 until IETF WG publication completes',
          src: 'IETF QUIC Working Group draft-ietf-quic-multipath'
        }
      }
    ]
  };
})();
