# NEXORA Hexagon Native Engine (NHNE)

## Decision

NEXORA's Qualcomm inference target is a purpose-built C engine. The target execution path must not depend on llama.cpp or Qualcomm QNN. It is model-specific and hardware-specific, with a portable C reference implementation used for correctness tests and non-Qualcomm devices.

This document is an engineering specification, not a claim that Hexagon v81 support is already implemented.

## Goals

- Native C inference engine with explicit model/operator scheduling.
- Direct use of documented and legally accessible Hexagon v81 programming interfaces and device toolchains.
- Model-specific kernels for supported Qwen-family architectures.
- Fused Mixture-of-Experts (MoE) execution where the actual hardware memory budget and instruction interfaces permit it.
- A custom Gated DeltaNet recurrent/matrix kernel when the selected model actually contains that architecture.
- Bounded-memory Engram/embedding-table lookup from UFS-backed storage.
- Deterministic CPU reference kernels for correctness and unsupported hardware.
- No llama.cpp runtime and no QNN runtime in the NHNE execution path.

## Important terminology and feasibility boundary

"Hexagon v81 C" identifies a hardware/ISA target, not a universally available public bare-metal programming API. A normal Android application cannot assume unrestricted access to NPU instruction execution, VTCM, matrix-engine controls, DMA channels, firmware, or physical UFS DMA. The implementation must first establish the target SoC, firmware interface, compiler/toolchain, memory mapping rules, privilege boundary, and vendor permissions.

Use "native/direct Hexagon backend" as the implementation name unless the project has verified privileged bare-metal access on a specific development platform. Do not claim bare-metal access merely because kernels are written in C.

Qualcomm publicly describes Hexagon as a heterogeneous accelerator combining scalar, vector and tensor/matrix processing with shared memory. Public product material does not by itself establish the exact v81 programming interface, VTCM size, HMX access, or DMA contract for a particular handset. See the Qualcomm Hexagon overview: https://www.qualcomm.com/processors/hexagon.

## Architecture

```text
React / Android UI
        |
FastAPI control plane
        |
Native Engine API (stable C ABI)
        |
Model Graph + Operator Planner
        |
+------------------------------+
| Backend selector             |
|  - Hexagon v81 native backend|
|  - Portable C CPU backend   |
+------------------------------+
        |
Memory / I-O subsystem
  - weight paging
  - bounded staging buffers
  - UFS-backed table reader
  - KV/recurrent-state manager
        |
Telemetry + profiler + validation
```

The API and orchestration layers must not depend on the selected compute backend. Backend availability is discovered at runtime and reported truthfully.

## Native C module boundaries

- `nhne_runtime`: lifecycle, sessions, cancellation, status.
- `nhne_model`: model manifest, tensor metadata, graph validation.
- `nhne_graph`: operator graph and dependency scheduler.
- `nhne_kernel_api`: stable operator ABI and capability flags.
- `nhne_hexagon_v81`: device-specific kernel dispatch; compiled only with a verified target toolchain.
- `nhne_cpu_ref`: portable C reference kernels for correctness and fallback.
- `nhne_memory`: arenas, tensor lifetimes, alignment and memory budgets.
- `nhne_stream`: storage-backed chunk reads and bounded staging.
- `nhne_engram`: table format, key lookup, cache and prefetch policy.
- `nhne_moe`: expert routing, dispatch, fusion planner.
- `nhne_delta`: recurrent state and Gated DeltaNet operator.
- `nhne_profile`: timing, bytes moved, cache misses and memory high-water marks.
- `nhne_verify`: numerical comparison and model compatibility checks.

## Model-specific execution

The model loader must read an explicit manifest describing architecture, tensor shapes, quantization, tokenizer, expert count, routing rules, recurrent layers, Engram format and required operators. Reject unsupported or mismatched model files before allocating accelerator resources.

Do not infer Qwen4 architecture support from a model name alone. Add a versioned architecture adapter only after the official model config and tensor layout are inspected.

### MoE fusion

The planner may fuse expert routing, expert weight tiles, matrix operations and combine operations when the complete working set fits the actual on-chip memory budget. The reported 8 MB on-chip-memory design is a target hypothesis to validate on the exact SoC, not a universal Hexagon v81 guarantee.

- Query usable local-memory capacity at runtime where the platform exposes it.
- Reserve space for runtime metadata, DMA descriptors and scratch buffers.
- Tile experts and activations to avoid overflow.
- Define fallback tiling when a full layer cannot fit.
- Validate numerical equivalence against CPU reference kernels.

### Gated DeltaNet

Implement a dedicated operator only for model configurations that use Gated DeltaNet. The operator contract must define tensor layout, gate computation, recurrent-state layout, precision, sequence chunking and state persistence. Build scalar/reference tests first, then optimize matrix/vector execution for the actual hardware.

### Engram / large lookup table

Treat Engram as a separately versioned, read-only data artifact. Keep it out of ordinary model RAM allocations.

- Use indexed, locality-aware reads.
- Use bounded, aligned staging buffers.
- Support asynchronous prefetch only when the platform I/O path supports it.
- Add a configurable small hot-entry cache.
- Track bytes read, page faults, cache hit rate and tail latency.
- Validate table checksums and format version.
- Never claim "never touches RAM" unless physical I/O and kernel tracing proves that claim. Normal file I/O may use the OS page cache and DMA staging memory.

A table reported as 11.5 GB requires storage capacity, sustained random-read throughput, thermal and latency tests. Storage streaming does not make the data footprint disappear; it trades RAM capacity for I/O latency and power.

## Memory policy

Every allocation must be tagged as one of: model weights, activations, recurrent state, KV cache, scratch, lookup cache, I/O staging, metadata. The runtime must expose a per-category budget and high-water mark.

- Never allocate an Engram-sized RAM buffer.
- Prefer bounded streaming windows and explicit cache limits.
- Avoid unbounded mmap assumptions.
- Handle short reads, I/O errors, cancellation and device removal.
- Keep CPU fallback allocations within the configured device budget.

## Backend capability states

- `available`: exact device and required interface verified.
- `experimental`: compiled and smoke-tested, not yet production validated.
- `unsupported_device`: hardware generation or interface mismatch.
- `toolchain_missing`: required compiler/headers unavailable.
- `permission_denied`: device interface is not accessible to the application.
- `model_unsupported`: model manifest contains unsupported operators/layouts.
- `cpu_reference_only`: portable C backend available, accelerator unavailable.

## Security

- Do not root the user's phone or patch secure firmware as an installation requirement.
- Do not ship undocumented firmware blobs or bypass platform security boundaries.
- Validate model and Engram artifact hashes before loading.
- Treat model files and tokenizer data as untrusted input.
- Bounds-check all tensor shapes, offsets and storage indices.
- Keep device-specific privileged code isolated from the UI and network-facing API.
- Provide cancellation, watchdog timeouts and a safe CPU-only mode.

## Acceptance criteria

NHNE is not complete until the exact target device passes:
1. Toolchain and device-interface detection.
2. Kernel smoke tests.
3. CPU-reference numerical parity tests.
4. Model manifest and tensor-layout validation.
5. MoE tile/fusion correctness and on-chip memory high-water tests.
6. Gated DeltaNet recurrent-state correctness tests.
7. Engram random-read integrity and bounded-RAM tests.
8. Thermal sustained-load tests.
9. Battery/power measurements.
10. Long-context and cancellation/recovery tests.

Performance figures must include device/SoC, firmware, model artifact hash, quantization, context length, warm/cold state, power mode, temperature and measurement methodology.
