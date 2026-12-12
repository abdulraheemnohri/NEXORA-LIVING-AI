# NSEE V3 — Bare-Metal C Core

NSEE V3 is an isolated, dependency-free C11 engine core. It does not link llama.cpp,
Qualcomm QNN, Python, C++ or a vendor inference runtime. The host operating system
and signed device loader still govern hardware loading on commercial devices.

## Implemented foundation

- Deterministic MoE on-chip workspace planner with an 8 MiB target budget. It plans
  a tile working set rather than claiming all experts' weights fit simultaneously.
- Stable top-k expert routing with normalized selected-expert weights.
- Portable C reference for a Gated DeltaNet-style recurrent state update.
- Storage-to-device DMA contract that passes storage offsets and device handles
  directly to a platform callback and allocates no host staging buffer in this C core.
- Runtime capability checks and strict DMA alignment validation.

## Build and test

Standalone: cmake -S native/v3 -B build-v3 -DCMAKE_BUILD_TYPE=Release
Then: cmake --build build-v3 --parallel
Then: ctest --test-dir build-v3 --output-on-failure

## Not yet implemented or verified

This foundation does not yet contain full expert-weight execution, a complete
transformer, tokenizer, Qwen/Gemma graph importer, or model generation. DeltaNet
is a portable mathematical reference, not a verified Hexagon matrix-engine kernel.
The DMA callback is an ABI contract, not a working UFS driver. No target device has
verified an 8 MiB VTCM allocation, matrix engine, or storage-to-NPU path. A device
backend must use its documented C SDK and pass differential, alignment, coherency,
power and thermal tests.

V3 is C11 source and has no third-party inference dependency.
