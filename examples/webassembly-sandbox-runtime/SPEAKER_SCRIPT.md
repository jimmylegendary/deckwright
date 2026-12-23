# WebAssembly Component Model & WASI Sandboxing -- Production Speaker Script & Interactive Demo Cues (8 Slides)

- **Launch Presenter View**: Press `S` on the deck to open the 4-card Presenter Window (or press `N` to toggle the bottom notes drawer).
- **Two-Way Remote Widget Control**: Clicking any green action chip (`Click: ...`) in Presenter View simultaneously switches the active widget state (tabs, matrix rows, counterfactual toggles, sequence steps, Pareto views, and chapter FAQs) on both the audience projector window and the presenter preview.

---

## Slide 01 - Cover
> **Slide Headline**: WebAssembly Component Model & WASI Sandboxing

- **Step 1** - `[Gaze: One-line subtitle under main title]`
  Welcome everyone. Cloud infrastructure spent the last decade forced to pick between 125-millisecond hardware MicroVMs and multi-megabyte language runtimes. Today we explore how **WebAssembly 2.0 and the WASI 0.2 Component Model** spin up fresh, memory-isolated sandboxes per HTTP request in eighteen microseconds.

- **Step 2** - `[Gesture: Five-stage sandbox pipeline 01 to 05]`
  Follow the five stages across the blueprint diagram. Bytecode passes structured control-flow verification at deploy time, compiles ahead-of-time via Cranelift into native machine code, and executes inside **4 GiB virtual guard-page arenas** with zero ambient filesystem or socket authority.

- **Q&A Defense**: **Defense Memo (Cover)** -- "Does Wasm replace Linux containers everywhere?" -> No. Existing stateful databases and unmodified glibc binaries belong in containers or MicroVMs; Wasm targets stateless request handlers, user UDF plugins, and edge proxies where microsecond cold-start and deny-by-default security matter.

---

## Slide 02 - Sandbox Evaluation Grid
> **Slide Headline**: 3 Axes x 3 Lenses -- Balancing Fault Walls, Cold-Start & POSIX Reach

- **Step 1** - `[Gaze: Left 3x3 sandbox evaluation grid (Panel A)]`
  Start with our three orthogonal evaluation lenses on the left: T1 isolation strength, T2 cold-start and memory density, and T3 polyglot ABI reach. A fair comparison never claims software fault isolation makes hardware hypervisors obsolete; instead, we measure **trusted computing base size alongside instantiation cost**.

- **Step 2** - `[Gaze: Right isolation spectrum 01 to 04 (Panel B)]`
  Compare the four runtimes on the right. Firecracker KVM MicroVMs give you full unmodified Linux kernels behind Intel EPT page tables, yet 125 milliseconds and 30 megabytes per VM force providers to reuse warm instances across requests. **Wasmtime resets a fresh instance in 18 microseconds** so zero state lingers between calls.

- **Q&A Defense**: **Defense Memo (Framing)** -- "How does Wasm prevent an infinite `while(true)` loop from starving host threads?" -> Cranelift injects lightweight epoch-counter checks at loop back-edges and function prologues, trapping runaway guests deterministically on timer tick without OS thread kill hazards.

---

## Slide 03 - 3-Lens Sandbox Runtime Matrix
> **Slide Headline**: Cloud & Plugin Sandbox Runtime Comparison Matrix

- **Step 1** - `[Click: T1 Security & Isolation]` (`lens:t1`) `[Click: Wasmtime WASI 0.2]` (`tool:wasmtime`)
  Click through the matrix rows to inspect where each sandbox wins and where it compromises. Under T1 Security, **Wasmtime WASI 0.2** earns Highest on capability least-privilege and formally verified VeriISLE lowering, while Firecracker holds Highest on hardware MMU hypervisor separation.

- **Step 2** - `[Click: Firecracker Row]` (`tool:firecracker`) `[Click: T2 Cold-Start & Density]` (`lens:t2`)
  Select Firecracker and switch to T2 Cold-Start and Density. Booting a minimal guest Linux kernel in 125 milliseconds is fast for a VM, yet Wasmtime spawns 10,000 isolated instances per gigabyte in microseconds.

- **Step 3** - `[Click: T3 Polyglot & POSIX]` (`lens:t3`) `[Click: Full View]` (`view:full`) `[Click: Core Sandboxes]` (`view:core`)
  Flip to T3 Polyglot Fit, expand Full View to see standard OCI containers, and return to Core Sandboxes. Notice our transparency on compatibility: **WASI 0.2 intentionally omits fork() and raw sockets**, while native async streams remain tracked on the WASI 0.3 target row.

- **Q&A Defense**: **Defense Memo (Matrix)** -- "Why is V8 Isolate rated lower on T1 TCB Security than Wasmtime?" -> V8 includes multi-tier dynamic JS JIT compilers and shared garbage-collected heaps (~2M+ LoC), whereas Wasmtime uses offline Cranelift AOT with formally verified ISLE lowering rules.

---

## Slide 04 - Wasmtime Runtime Map
> **Slide Headline**: Wasmtime Component Host -- Cranelift AOT to WASI Capability Table

- **Step 1** - `[Click: Cranelift AOT]` (`select:cranelift`) `[Click: pooling-allocator]` (`select:pooling`) `[Click: virtual-guard-arena]` (`select:guardmem`)
  Click each runtime block to inspect its boundary. At the top, **Cranelift AOT** emits immutable read-exec machine code with strict write-xor-execute enforcement. Below it, **pooling-allocator and virtual-guard-arena** recycle 6 GiB virtual address slots without calling kernel mmap.

- **Step 2** - `[Click: wit-canonical-abi]` (`select:witabi`) `[Click: wasi-0.3-async]` (`select:wasi03`) `[Click: wasi-resource-table]` (`select:captable`)
  When a Rust auth component calls a Python policy component, **wit-canonical-abi** lifts and lowers typed records across separate linear memories so neither module can corrupt the other. Down at the base, **wasi-0.2-resource-table** enforces unforgeable capability handles while WASI 0.3 async streams remain gated.

- **Q&A Defense**: **Defense Memo (Architecture Map)** -- "Doesn't reserving 6 GiB per pooled instance exhaust RAM after 20 instances?" -> No! Virtual address space on 64-bit Linux spans 128 TiB; unmapped PROT_NONE guard pages allocate zero physical RAM frames until committed inside the active Wasm heap limit.

---

## Slide 05 - Counterfactual Sandbox Ablation
> **Slide Headline**: Counterfactual Ablation -- Guard Pages, Pooling & Capability Handles

- **Step 1** - `[Click: virtual-guard-pages OFF]` (`cf:guard`) `[Click: pooling-slot-alloc OFF]` (`cf:pool`)
  Use the three switches to verify why all three layers are essential. Flip **virtual-guard-pages OFF** first: Cranelift must emit explicit compare-and-branch bounds checks before every memory access, adding up to 34% CPU overhead. Flip **pooling-slot-alloc OFF** next: calling kernel mmap and munmap per request triggers multicore TLB shootdowns and slows startup 38x.

- **Step 2** - `[Click: wasi-cap-handles OFF]` (`cf:cap`) `[Click: Restore All ON]` (`cf:all`)
  Now turn **wasi-cap-handles OFF**. Even with perfect linear-memory bounds safety, a compromised dependency inherits ambient POSIX authority to read environment secrets and dial internal metadata IPs. Restoring all three switches locks down speed and least-privilege security together.

- **Q&A Defense**: **Defense Memo (Ablation)** -- "When would anyone deliberately run with virtual-guard-pages OFF?" -> Only on constrained 32-bit embedded microcontrollers (Cortex-M / RISC-V32) that lack a 64-bit MMU virtual address space.

---

## Slide 06 - Per-Request Execution Stepper
> **Slide Headline**: Per-Request Sandbox Lifecycle -- Deploy Proof to Zero-Residue Wipe

- **Step 1** - `[Click: Step 1 CFI & AOT]` (`step:1`) `[Click: Step 2 18 us Pool]` (`step:2`)
  Follow the four steps of a disposable Wasm request. At Step 1, upload-time validation proves control-flow integrity once: return addresses sit on a separate machine stack invisible to Wasm pointers, blocking classic ROP exploits. At Step 2, an incoming request claims a pooled slot in **18.4 microseconds** by resetting only dirtied pages.

- **Step 2** - `[Click: Step 3 MMU Execute]` (`step:3`) `[Click: Step 4 WIT & Wipe]` (`step:4`)
  At Step 3, native x86_64 or ARM64 loads zero-extend 32-bit guest indices directly into a 6 GiB guarded span so out-of-bounds bugs trigger a clean deterministic trap instead of corrupting host memory. Step 4 marshals the typed response through **WIT Canonical ABI** and wipes every capability handle before returning the slot.

- **Q&A Defense**: **Defense Memo (Stepper)** -- "Can a buffer overflow inside a C module compiled to Wasm still corrupt variables inside its OWN linear memory?" -> Yes, intra-sandbox C memory bugs remain possible within that single request's linear heap, which is why wiping the instance after every request prevents cross-request persistence.

---

## Slide 07 - Serverless Density Pareto
> **Slide Headline**: Cold-Start Throughput vs. Memory-Density Pareto Frontier

- **Step 1** - `[Click: Cold-Start Burst]` (`pview:coldburst`)
  Every chart renders from one external data file. Check the four headline KPIs: 18.4-microsecond pooled instantiation, 10,400 sandboxes per GiB of physical RAM, and 0.88x near-native SIMD speed. On Cold-Start Burst, **Wasmtime Pooling opens an order-of-magnitude density lead** over VMs and containers.

- **Step 2** - `[Click: Edge HTTP / JSON]` (`pview:edgejson`) `[Click: CPU Image / SIMD]` (`pview:cpuimg`)
  Switch to Edge HTTP JSON to compare against V8 Isolates, then click CPU Image SIMD where 128-bit Wasm SIMD vectors keep compute throughput within 12% of native ELF binaries inside MicroVMs. Read the amber caveat box carefully: **heavy multi-threaded pthreads workloads still belong in MicroVMs**.

- **Q&A Defense**: **Defense Memo (Pareto)** -- "Why does Wasmtime trail native C inside a warm MicroVM by ~12% on CPU Image SIMD?" -> Register pressure from pinning the linear-memory base pointer plus Cranelift's faster compile-time heuristics versus LLVM -O3 account for the 10-15% compute delta.

---

## Slide 08 - Wasm & WASI Security FAQ
> **Slide Headline**: Four Key Questions -- Guard Pages, WIT Composition, Capabilities & Spectre

- **Step 1** - `[Click: Q1 Guard Pages]` (`select:q1`) `[Click: Q2 WIT Composition]` (`select:q2`)
  We finish with four architectural answers every runtime reviewer tests. First, unmapped PROT_NONE virtual pages allocate zero physical DRAM frames while letting the CPU's own MMU catch out-of-bounds u32 loads at native speed. Second, **shared-nothing WIT Canonical ABI** lets you link a C image codec to a Rust handler without inheriting C memory corruption.

- **Step 2** - `[Click: Q3 WASI Capabilities]` (`select:q3`) `[Click: Q4 Spectre Defense]` (`select:q4`)
  Third, capability handles kill supply-chain credential theft at the root because modules cannot name files or network hosts they were never handed. Fourth, for mutually hostile public tenants, layer **Cranelift Spectre fences inside per-tenant OS processes or MicroVM worker pools**. Floor is open for questions.

- **Q&A Defense**: **Defense Memo (FAQ)** -- "Why still use MicroVMs underneath Wasmtime in Q4 if Wasm already isolates memory?" -> Defense-in-depth: Wasmtime gives 18-microsecond per-request isolation and capability least-privilege inside a worker, while KVM provides a hardware CPU microarchitectural boundary across separate customers.

---
