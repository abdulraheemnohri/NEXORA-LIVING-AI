# NHNE Kernel and Memory Implementation Plan

## Repository implementation layout

```text
engine/
  CMakeLists.txt
  include/nhne/
    nhne.h
    nhne_status.h
    nhne_model.h
    nhne_tensor.h
    nhne_backend.h
    nhne_memory.h
    nhne_stream.h
  src/
    runtime/
    model/
    graph/
    memory/
    stream/
    engram/
    moe/
    delta/
    profile/
    verify/
    backend/
      cpu_ref/
      hexagon_v81/
  tests/
    unit/
    parity/
    model_fixtures/
    storage/
    device/
  tools/
    model_inspect/
    benchmark/
    artifact_verify/
```

## C ABI

Keep the public ABI small and versioned. The UI/backend talks to Python or Rust wrappers; the engine itself owns tensor memory and backend dispatch.

Required API concepts:
- create/destroy runtime
- enumerate backend capabilities
- load/validate model manifest
- create/destroy inference session
- tokenize/decode adapter boundary
- submit prompt or token
- stream generated token events
- cancel active inference
- query memory and performance counters
- unload model safely

No API may expose raw privileged device handles to the React frontend.

## Kernel milestones

### K0 — Portable reference
- Implement tensor descriptors with checked dimensions/strides.
- Implement reference matmul, normalization, activation, softmax, routing and gather/scatter in C.
- Add deterministic fixtures and sanitizer-enabled host builds.
- Define numeric tolerances per operator.

### K1 — Model inspection
- Parse model metadata without loading all weights.
- Validate tensor names, shapes, dtypes, quantization and offsets.
- Produce a machine-readable compatibility report.
- Reject unsupported operators explicitly.

### K2 — Storage streaming
- Implement positional reads, bounded aligned buffers and cancellation.
- Add table index and page format.
- Add hot-cache and prefetch policy.
- Measure random-read p50/p95/p99 latency.
- Verify no full-table allocation using process memory high-water tests.

### K3 — MoE operator
- Implement routing and expert selection in reference C.
- Define expert tile schedule and fusion boundaries.
- Add backend-specific tile kernel only after target memory/compute interfaces are confirmed.
- Compare outputs against reference implementation.

### K4 — Gated DeltaNet
- Implement recurrent-state reference operator.
- Test sequence chunk boundaries and state persistence.
- Add optimized matrix/vector kernel after target ISA and matrix-engine interface are verified.

### K5 — Hexagon v81 bring-up
- Record exact SoC, board/device, firmware and OS build.
- Verify supported compiler and linker.
- Verify legal device access path and memory allocation APIs.
- Implement one trivial kernel and device telemetry.
- Add per-kernel profiling and error recovery.
- Do not mark backend available until device smoke tests pass.

### K6 — Integrated model
- Load a fully specified supported model.
- Run tokenizer, prefill, decode, recurrent state and Engram lookup.
- Test long context, cancellation, out-of-storage and thermal throttling.
- Publish benchmark receipts with reproducible configuration.

## Engram streaming contract

The storage reader must expose:
- artifact ID and SHA-256
- table format version
- logical key -> shard/page mapping
- bounded read request
- cancellation token
- optional prefetch hint
- cache policy
- I/O metrics

The runtime may use OS-mediated reads unless a supported platform-specific direct-I/O/DMA mechanism is verified. "Direct from UFS without RAM" is not a portable Android application guarantee. The implementation must measure and report actual resident memory and page-cache behavior.

## Build policy

- Default desktop CI builds only portable C reference backend.
- Hexagon backend is an opt-in target requiring the verified vendor toolchain.
- CI must never silently substitute a fake Hexagon implementation.
- Device tests run on registered physical hardware.
- All target-only code is guarded by an explicit build option and compile-time capability checks.
- No llama.cpp or QNN dependency is permitted in the NHNE target runtime.

## CI gates

1. C formatting and static analysis.
2. Host CMake configure/build.
3. Unit tests.
4. ASan/UBSan host tests where supported.
5. Model-manifest validation tests.
6. Streaming reader tests with injected short reads and I/O failures.
7. CPU-reference numerical tests.
8. Target compile test on licensed Hexagon toolchain.
9. Physical device kernel smoke test.
10. Benchmark artifact and regression comparison.
