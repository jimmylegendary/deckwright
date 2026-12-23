# HTTP/3 & QUIC Transport Protocol Architecture -- Production Speaker Script & Interactive Demo Cues (8 Slides)

- **Launch Presenter View**: Press `S` on the deck to open the 4-card Presenter Window (or press `N` to toggle the bottom notes drawer).
- **Two-Way Remote Widget Control**: Clicking any green action chip (`Click: ...`) in Presenter View simultaneously switches the active widget state (tabs, matrix rows, counterfactual toggles, sequence steps, Pareto views, and chapter FAQs) on both the audience projector window and the presenter preview.

---

## Slide 01 - Cover
> **Slide Headline**: HTTP/3 & QUIC Transport Protocol Architecture

- **Step 1** - `[Gaze: One-line subtitle under title]`
  Welcome everyone. HTTP/2 promised to solve web concurrency by multiplexing dozens of requests onto one TCP socket, yet on a 2% lossy mobile network HTTP/2 actually trails six parallel HTTP/1.1 connections. Today we dissect how **QUIC and HTTP/3 move transport state into encrypted UDP frames** to eliminate kernel head-of-line blocking.

- **Step 2** - `[Gesture: Five-stage packet pipeline 01 to 05]`
  Walk left to right across the five stages. Connection IDs decouple sessions from client IP addresses, TLS 1.3 handshake messages ride inside initial QUIC CRYPTO frames, and **per-stream reorder buffers pair with monotonic packet numbers** so one lost datagram never stalls unrelated assets.

- **Q&A Defense**: **Defense Memo (Cover)** -- "Why build QUIC over UDP instead of defining a new IP protocol number?" -> Consumer NATs and enterprise firewalls drop unknown IP protocol numbers like SCTP (132), whereas UDP port 443 traverses >95% of internet paths unmodified.

---

## Slide 02 - Transport Ossification & Axes
> **Slide Headline**: 3 Axes x 3 Lenses -- Escaping TCP Head-of-Line Stall & Ossification

- **Step 1** - `[Gaze: Left 3x3 transport grid (Panel A)]`
  Why couldn't we just add stream IDs to TCP options? Check the three lenses on the left grid: T1 tail latency, T2 host CPU efficiency, and T3 real-world middlebox deployability. Years of transparent proxies inspecting cleartext TCP headers ossified the wire format so severely that **new TCP options routinely get stripped or reset**.

- **Step 2** - `[Gaze: Right transport evolution 01 to 04 (Panel B)]`
  Look across the four stacks on the right. Native SCTP solved multi-streaming twenty years ago, yet home routers drop IP protocol 132 packets on sight. By encapsulating transport headers inside UDP and encrypting almost every byte, **QUIC evolves at user-space application cadence** without waiting a decade for OS kernel upgrades.

- **Q&A Defense**: **Defense Memo (Framing)** -- "What happens on the ~5% of enterprise networks that block UDP port 443?" -> Browsers race HTTP/3 over UDP against HTTP/2 over TCP via Alt-Svc Happy Eyeballs and fall back seamlessly within tens of milliseconds.

---

## Slide 03 - 3-Lens Transport Stack Matrix
> **Slide Headline**: Web Transport & Multiplexing Stack Comparison Matrix

- **Step 1** - `[Click: T1 Latency & Loss]` (`lens:t1`) `[Click: HTTP/3 QUIC v1]` (`tool:quicv1`)
  Explore the matrix to compare every transport tradeoff. Under T1 Latency, **HTTP/3 over QUIC v1** leads across handshake RTTs, stream loss isolation, and 256-range ACK recovery, cutting P99 time-to-first-byte by 42% under 2% packet loss.

- **Step 2** - `[Click: HTTP/2 over TCP]` (`tool:h2tcp`) `[Click: T2 Host CPU]` (`lens:t2`)
  Now select HTTP/2 over TCP and switch to T2 Host CPU Efficiency. Here TCP fights back hard: mature kernel TSO and NIC hardware offloads still hold a 10 to 20 percent CPU edge on lossless datacenter fiber.

- **Step 3** - `[Click: T3 Mobility & Evolution]` (`lens:t3`) `[Click: Full View]` (`view:full`) `[Click: Core Stacks]` (`view:core`)
  Switch to T3 Mobility, open Full View to inspect HTTP/1.1 connection sharding, and return to Core Stacks. Only **Connection ID routing survives cellular handoffs cleanly** while Multipath QUIC remains separated as an upcoming IETF draft target.

- **Q&A Defense**: **Defense Memo (Matrix)** -- "Should internal microservice meshes inside a lossless datacenter switch from HTTP/2 to HTTP/3?" -> Usually no. On 0.001% loss intra-AZ links with 100GbE TCP offload NICs, kernel TCP+TLS1.3 consumes fewer CPU cycles per gigabit than user-space QUIC.

---

## Slide 04 - QUIC Endpoint Architecture Map
> **Slide Headline**: User-Space QUIC Endpoint -- eBPF CID Steering to RFC 9002 Recovery

- **Step 1** - `[Click: eBPF Demux]` (`select:demux`) `[Click: quic-tls13-aead]` (`select:tls13`) `[Click: stream-multiplexer]` (`select:streams`)
  Click each block to trace a packet from NIC to HTTP/3. At ingress, an **eBPF SO_REUSEPORT filter inspects the Destination Connection ID** so roaming clients always land on the exact same worker thread, where TLS 1.3 removes header protection and feeds independent stream queues. Every packet header stays authenticated end to end.

- **Step 2** - `[Click: h3-qpack-codec]` (`select:qpack`) `[Click: mp-quic-sched]` (`select:mpquic`) `[Click: monotonic-loss]` (`select:recovery`)
  Above stream multiplexing, **h3-qpack-codec** decodes headers out of order while active multipath striping stays gated in the dashed draft module. At the bottom, **monotonic-loss-detector** combines 256 ACK ranges with host-subtracted ack_delay to feed clean RTT signals into BBR pacing.

- **Q&A Defense**: **Defense Memo (Architecture Map)** -- "Why encrypt even the packet number header with a separate mask?" -> If packet numbers or ACK frames travelled in cleartext, Carrier-Grade NATs and TCP-spoofing middleboxes would quickly ossify around them and break future QUIC versions.

---

## Slide 05 - Counterfactual Protocol Ablation
> **Slide Headline**: Counterfactual Ablation -- Isolating Streams, Fused TLS & CID Roaming

- **Step 1** - `[Click: per-stream-queues OFF]` (`cf:streams`) `[Click: fused-1rtt-tls13 OFF]` (`cf:handshake`)
  People often ask which half of QUIC actually drives the speedup: 1-RTT handshakes or stream isolation? Toggle **per-stream-queues OFF** first: even with fast setup, losing a single packet freezes all 32 multiplexed web assets and multiplies P99 load latency 2.4x. Toggle **fused-1rtt-tls13 OFF** next: short API calls pay an extra 120 milliseconds before sending a single HTTP byte.

- **Step 2** - `[Click: cid-nat-migration OFF]` (`cf:cid`) `[Click: Restore All ON]` (`cf:all`)
  Finally, flip **cid-nat-migration OFF**. The moment a user walks out of office Wi-Fi onto 5G, the changed source IP tears down active uploads and resets congestion windows to zero. Restoring all three switches shows why mobile apps gain across every percentile.

- **Q&A Defense**: **Defense Memo (Ablation)** -- "Doesn't connection migration let an attacker hijack a victim's IP address?" -> No. RFC 9000 Section 9 requires the server to send an unpredictable 8-byte PATH_CHALLENGE to the new IP and caps data to 3x bytes received until PATH_RESPONSE proves address ownership.

---

## Slide 06 - Handshake & Recovery Stepper
> **Slide Headline**: QUIC Wire Lifecycle -- 1200 B Initial Guard to Seamless IP Migration

- **Step 1** - `[Click: Step 1 1200 B Initial]` (`step:1`) `[Click: Step 2 1-RTT Streams]` (`step:2`)
  Trace the four wire invariants of a QUIC session. Step 1 mandates padding the very first UDP Initial packet to at least 1,200 bytes so spoofed source IPs cannot use QUIC servers as DDoS amplifiers. At Step 2, flow-control budgets ride directly inside encrypted transport parameters so **stream 0, 4, and 8 launch in a single round-trip**.

- **Step 2** - `[Click: Step 3 New-Pkt Retry]` (`step:3`) `[Click: Step 4 Path Migrate]` (`step:4`)
  Step 3 shows RFC 9002's cleanest trick: when packet 42 drops, its STREAM frame is repackaged inside brand-new packet 57, giving the sender an unambiguous RTT measurement. Finally, Step 4 rotates to a **fresh pre-shared Connection ID during path migration** so passive observers cannot link your home Wi-Fi IP to your cellular IP.

- **Q&A Defense**: **Defense Memo (Stepper)** -- "Why client-initiated bidirectional stream IDs 0, 4, 8 instead of 1, 2, 3?" -> QUIC encodes two low bits into every stream ID: bit 0 picks client (0) vs server (1) initiator, and bit 1 picks bidirectional (0) vs unidirectional (1).

---

## Slide 07 - Lossy-Network Goodput Pareto
> **Slide Headline**: Multiplexed Web Goodput vs. Server CPU-Efficiency Pareto

- **Step 1** - `[Click: 2% Loss Wi-Fi]` (`pview:lossy2`)
  Every point on these three views comes straight from our declarative results file. Check the four KPIs first: 42% lower P99 TTFB on lossy Wi-Fi, zero dropped streams across NAT rebinds, and 2.1x CPU gain from UDP GSO batching. Under 2% Wi-Fi loss, **QUIC v1 with GSO leads effective goodput** because unharmed streams keep draining.

- **Step 2** - `[Click: 5% Cellular Handoff]` (`pview:roam5`) `[Click: 0% Clean Fiber]` (`pview:fiber0`)
  Click 5% Cellular Handoff to watch Connection ID migration widen the gap to 2.9x, then switch to 0% Clean Fiber for an honest reality check: on lossless intra-datacenter fiber, **kernel TCP TSO still edges out user-space QUIC on Gbps per core**. Both regimes belong in an engineering review.

- **Q&A Defense**: **Defense Memo (Pareto)** -- "Why does QUIC without UDP GSO drop so far down on the Y-axis?" -> Issuing one sendmsg() system call per 1,200-byte UDP packet spends over half of CPU time inside kernel-user context switches; 64-packet UDP_SEGMENT restores parity.

---

## Slide 08 - QUIC & HTTP/3 RFC FAQ
> **Slide Headline**: Four Deep-Dive Questions -- Packet Numbers, QPACK, UDP CPU & 0-RTT

- **Step 1** - `[Click: Q1 Packet Numbers]` (`select:q1`) `[Click: Q2 QPACK Headers]` (`select:q2`)
  Let us close with four crisp RFC takeaways. First, monotonic packet numbers kill Karn's forty-year-old retransmission ambiguity so congestion controllers sample exact RTTs right through heavy loss. Second, QPACK prevents header compression from reintroducing **head-of-line blocking across out-of-order HTTP/3 streams**.

- **Step 2** - `[Click: Q3 UDP GSO & eBPF]` (`select:q3`) `[Click: Q4 0-RTT Replay]` (`select:q4`)
  Third, never deploy a production QUIC terminator without enabling Linux UDP_SEGMENT, UDP_GRO, and eBPF Connection ID socket steering. Fourth, restrict 0-RTT early data strictly to idempotent reads and return **HTTP 425 Too Early** whenever an uncertain mutation arrives on flight one. Happy to take questions.

- **Q&A Defense**: **Defense Memo (FAQ)** -- "Can NIC hardware offload QUIC encryption the same way TLS-offload NICs handle kTLS?" -> Yes; modern SmartNICs/DPUs implement QUIC crypto-offload queues keyed by Connection ID, bringing 100GbE host CPU usage down to TCP kTLS parity.

---
