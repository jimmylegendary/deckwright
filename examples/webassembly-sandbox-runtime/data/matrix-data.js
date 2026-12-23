/* Multi-lens cloud sandbox runtime comparison dataset (window.DECK_MATRIX). */
(function () {
  var g = typeof window !== 'undefined' ? window : globalThis;
  g.DECK_MATRIX = {
    col_class_label: 'Boundary',
    col_tool_label: 'Sandbox Runtime',
    col_tool_sub: 'Baseline',
    note_labels: { w: 'Security', k: 'Cold-Start', s: 'Compatibility' },
    classes: [
      { id: 'sfi', name: 'Compiler SFI + Cap ABI', sub: 'Linear memory + WASI handles' },
      { id: 'vm', name: 'Hardware Hypervisor VM', sub: 'KVM EPT + minimal guest kernel' },
      { id: 'os', name: 'Language Heap / OS NS', sub: 'Managed JIT or Linux cgroups' }
    ],
    lenses: {
      t1: {
        short: 'T1 Security & Fault Containment',
        text: 'Isolation Wall & TCB Size',
        foot: 'Grades distinguish hardware MMU walls, compiler SFI proofs, and capability least-privilege.',
        grades: [
          ['w1', 'Memory Wall', 'MMU / SFI'],
          ['w2', 'Least Priv', 'Capabilities'],
          ['k', 'Runtime TCB', 'Auditability'],
          ['s1', 'Per-Req Wipe', 'Zero Residue'],
          ['s2', 'Spectre', 'Side-Channel']
        ]
      },
      t2: {
        short: 'T2 Cold-Start & RAM Density (Higher = Denser)',
        text: 'Instantiation & Per-Instance RAM',
        foot: 'Higher grades indicate faster cold-start latency and more isolated sandboxes per GiB RAM.',
        grades: [
          ['w', 'Cold Spawn', 'Latency'],
          ['k', 'RAM Density', 'Instances/GB'],
          ['s', 'Compute Speed', 'vs Native']
        ]
      },
      t3: {
        short: 'T3 Polyglot Languages & POSIX Reach',
        text: 'Toolchain & Legacy Binary Fit',
        foot: 'Contrasts typed WIT cross-language composition against unmodified Linux ELF compatibility.',
        grades: [
          ['w', 'Polyglot', 'Rust/C/Go/Py'],
          ['k', 'Typed Link', 'Shared-Nothing'],
          ['s', 'Legacy ELF', 'Full POSIX']
        ]
      }
    },
    tools: [
      {
        id: 'wasmtime', cls: 'sfi', core: true, primary: true, badge_impl: 'WASI 0.2 Shipped', name: 'Wasmtime (WASI 0.2 Pool)', when: '2024-2026 - Cranelift AOT + WIT',
        t1: { m: 'VeriISLE AOT + 4 GiB guard pages + WASI cap handles', acc: '18.4 us spawn - 10,400 inst/GiB - 0.88x native SIMD', w1: 'High', w2: 'Highest', k: 'Highest', s1: 'Highest', s2: 'Mid-High', n: { w: 'Deny-by-default capability handles + formally verified ISLE lowering', k: 'Pooling allocator reuses VM slots with zero mmap syscalls', s: 'Portable .cwasm runs across x86_64 and ARM64; no fork/raw sockets' } },
        t2: { m: '18.4 us pooling CoW reset + ~96 KiB dirty footprint', w: 'Highest', k: 'Highest', s: 'High' },
        t3: { m: 'WIT Component composition across Rust/C/Go/JS/Py', w: 'High', k: 'Highest', s: 'Low-Mid' },
        insp: {
          facts: ['Instantiates and tears down a fresh sandbox per HTTP request in ~18 microseconds', 'WIT Canonical ABI links polyglot components without shared pointers or C ABI unsafety'],
          trade: 'Unmatched cold-start density and least-privilege capabilities; intentionally excludes legacy POSIX fork/raw sockets',
          caveat: ['Pair with process/KVM worker pools when running hostile untrusted public code'],
          src: 'Bytecode Alliance Wasmtime 27 & W3C WASI 0.2 Specification'
        }
      },
      {
        id: 'firecracker', cls: 'vm', core: true, name: 'Firecracker MicroVM', when: 'NSDI 2020 - KVM + Minimal VMM',
        t1: { m: 'Hardware Intel EPT / ARM Stage-2 + minimal Rust VMM', acc: '~125 ms boot / ~30 MiB overhead / full Linux kernel', w1: 'Highest', w2: 'Mid-High', k: 'High', s1: 'Mid', s2: 'Highest', n: { w: 'Hardware CPU virtualization wall isolates host kernel and co-tenants', k: '125 ms boot requires warm VM reuse across sequential requests' } },
        t2: { m: '~125 ms guest boot (5-15 ms snapshot restore) + ~30 MiB', w: 'Mid', k: 'Mid', s: 'Highest' },
        t3: { m: 'Runs unmodified Linux x86_64/ARM64 ELF & glibc binaries', w: 'Highest', k: 'Low', s: 'Highest' },
        insp: {
          facts: ['Hardware hypervisor page tables enforce strong multi-tenant isolation across hostile customers', 'Minimal ~50K LoC Rust VMM eliminates QEMU legacy device attack surface'],
          trade: 'Gold standard for arbitrary Linux binaries and untrusted multi-tenancy; ~300x heavier RAM per sandbox than Wasm',
          caveat: ['Warm MicroVM reuse across requests can leak in-guest /tmp or memory residue if misconfigured'],
          src: 'Agache et al., Firecracker: Lightweight Virtualization (NSDI 2020)'
        }
      },
      {
        id: 'v8isolate', cls: 'os', core: true, name: 'V8 JS/Wasm Isolate', when: 'Cloudflare workerd / Deno',
        t1: { m: 'In-process V8 heap sandbox + V8 pointer cage', acc: '~1.8 ms spawn / ~2-3 MiB heap / huge JIT TCB', w1: 'Mid', w2: 'High', k: 'Low-Mid', s1: 'Mid-High', s2: 'Mid', n: { w: '2M+ LoC dynamic TurboFan/Maglev JS JIT expands CVE surface' } },
        t2: { m: '~1.8 ms isolate snapshot + ~2.5 MiB base heap', w: 'High', k: 'High', s: 'Mid-High' },
        t3: { m: 'Native TypeScript/JS WinterCG Web APIs + embedded Wasm', w: 'Mid-High', k: 'Mid', s: 'Low' },
        insp: {
          facts: ['Sub-2ms startup with full npm/WinterCG fetch ecosystem out of the box', 'Historically required process-level sandboxing & timer coarsening to contain V8 JIT CVEs'],
          trade: 'Ideal for JS/TS edge workers; larger memory footprint and dynamic JIT TCB than AOT Wasmtime',
          src: 'Cloudflare workerd Architecture & V8 Sandbox Design Docs'
        }
      },
      {
        id: 'ocirunc', cls: 'os', core: false, name: 'Linux Container (OCI runc)', when: 'cgroups v2 + namespaces + seccomp',
        t1: { m: 'Shared host Linux kernel (~350+ syscalls via seccomp)', acc: '300-800 ms cold start / shared kernel CVE surface', w1: 'Low-Mid', w2: 'Low-Mid', k: 'Low', s1: 'Low', s2: 'Mid' },
        t2: { m: '300+ ms container init + tens of MiB rootfs layers', w: 'Low', k: 'Low-Mid', s: 'Highest' },
        t3: { m: '100% native Linux distribution & daemon compatibility', w: 'Highest', k: 'Lowest', s: 'Highest' },
        insp: {
          facts: ['Zero CPU execution penalty and universal Docker/Kubernetes ecosystem compatibility', 'Shares host Linux kernel syscall surface unless wrapped inside gVisor or Kata/Firecracker'],
          trade: 'Built for long-lived services, unsuitable for per-request untrusted plugin sandboxing',
          src: 'OCI Runtime Specification & Linux seccomp-bpf Documentation'
        }
      },
      {
        id: 'wasi03_target', cls: 'sfi', core: true, goal: true, badge_goal: 'W3C Draft', name: 'WASI 0.3 (+Native Async)', when: 'Roadmap - WIT stream<T> & future<T>',
        t1: { m: 'Compositional async streams without pollable glue', w1: { goal: 'High' }, w2: { goal: 'Highest' }, k: { goal: 'Highest' }, s1: { goal: 'Highest' }, s2: { goal: 'High' } },
        t2: { m: 'Zero-copy async stream backpressure across components', w: { goal: 'Highest' }, k: { goal: 'Highest' }, s: { goal: 'High' } },
        t3: { m: 'Idiomatic async/await across Rust, Go, Python & JS WIT', w: { goal: 'Highest' }, k: { goal: 'Highest' }, s: { goal: 'Mid' } },
        insp: {
          facts: ['Promotes stream<T> and future<T> directly into the Component Model Canonical ABI', 'Eliminates WASI 0.2 wasi:io/poll wrapper boilerplate for concurrent HTTP/gRPC streaming'],
          trade: 'Kept distinct from shipped WASI 0.2 until W3C phase stabilization completes',
          src: 'Bytecode Alliance WASI 0.3 Roadmap & Component Async Proposal'
        }
      }
    ]
  };
})();
