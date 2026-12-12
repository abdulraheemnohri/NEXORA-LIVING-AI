# Hexagon v81 and Qwen4 Native Kernel Plan

## Target

First hardware-specific accelerator backend: Qualcomm Hexagon v81 HTP/NPU on a verified supported device.

Implementation language for DSP-side kernels: C, with the Hexagon LLVM/Clang toolchain and only documented SDK/platform interfaces. The host-side loader, transport and graph scheduler may use C/C++.

This project explicitly excludes llama.cpp and QNN as inference runtimes.

## Important platform boundary

"Bare metal" here means NEXORA-owned low-level DSP kernel code and operator scheduling, not bypassing the phone/PC operating system, secure boot, vendor firmware, memory protection or signed DSP loader. On commercial Snapdragon devices, the OS and vendor firmware normally control DSP/NPU availability. NEXORA must use the supported platform mechanism to load and communicate with custom code. If a device does not expose the required interface, mark it unsupported.

Do not assume HMX instructions, undocumented registers, private firmware calls or direct UFS-to-NPU DMA are available. The public Hexagon SDK/toolchain and the target's documented interfaces define what can be built and shipped.

## v81 execution resources

The target profile should probe and record:
- Hexagon architecture revision;
- HTP/NPU availability;
- HVX vector width and feature flags;
- HMX/matrix-engine availability through documented compiler/runtime support;
- VTCM/TCM capacity and allocation rules;
- DMA capabilities and alignment;
- supported precision modes;
- host-to-DSP transport;
- firmware and driver compatibility.

An 8 MiB VTCM figure appears in third-party reverse-engineering material for particular v81 hardware. It is not a universal guarantee for every Hexagon v81 SKU, so it must be runtime-probed or obtained from the target SDK/device documentation before kernel planning.

## Kernel roadmap

### K0 — bring-up
- Compile a minimal Hexagon C DSP image with the supported toolchain.
- Load it through the documented target platform interface.
- Execute a scalar add and memory round-trip.
- Validate alignment, cache coherency, DMA fences and error recovery.
- Record exact SoC, board, firmware, driver, SDK and compiler versions.

### K1 — vector primitives
- quantized dot product;
- RMSNorm;
- SiLU and sigmoid;
- elementwise gated multiply;
- rotary/position transforms when needed;
- vector reductions.

### K2 — matrix primitives
- tiled GEMM;
- quantized weight dequantization fused with tile load;
- accumulation and conversion;
- fused projection kernels.
Use HMX only where the compiler and public hardware interface support it. Keep a verified HVX/CPU reference path.

### K3 — Gated DeltaNet
Implement the exact model variant's:
- q/k/v projections;
- short convolution;
- gate and decay calculations;
- delta-rule recurrent state update;
- gated normalization;
- state persistence and sequence boundaries.

The kernel must be mathematically matched to the model config and reference implementation. Do not assume every model named Qwen4 has identical dimensions or operator ordering. Validate outputs against a trusted reference on a fixed corpus.

### K4 — MoE
- router logits;
- top-k expert selection;
- expert weight fetch;
- fused expert MLP tiles;
- weighted expert reduction;
- shared expert path;
- deterministic routing and overflow handling.

The 8 MiB scratch/TCM target is a tile budget, not a claim that all experts or a complete arbitrary MoE layer fit at once. The planner must include weights, activations, accumulators, alignment, scratch and double buffers in its fit calculation.

### K5 — Engram / n-gram table
- hash/token lookup;
- table index generation;
- page/chunk resolver;
- bounded cache;
- prefetch queue;
- gated projection and short convolution integration.

A 20B-parameter table is model-specific. Report its actual artifact size, quantization, shard format and checksum. Do not hardcode 11.5 GB as universal.

## Storage streaming

UFS is not automatically addressable by the NPU. Implement a bounded streaming pipeline:
1. Read model shards from UFS using the platform storage API.
2. Use direct I/O or memory mapping only when the OS and filesystem support it.
3. Maintain a bounded host staging/page cache.
4. Transfer aligned tiles through the documented DMA/shared-memory mechanism.
5. Double-buffer only when memory budget and fences allow.
6. Evict pages deterministically.
7. Apply backpressure on storage stalls.

The goal is to avoid loading the entire Engram table into RAM. Do not claim zero RAM use: OS page cache, driver buffers, metadata, staging pages and DMA mappings may still consume system memory. Measure peak resident memory and report it.

## Model-specific facts and caveats

The Qwen4 35B-A3B architecture described in current technical coverage includes sparse MoE routing and Gated DeltaNet blocks, plus a 20B-parameter n-gram/Engram-style table. One Q4 distribution reports an Engram shard around 11.5 GB. These are model/artifact-specific values, not universal constants. Confirm against the exact model card, config, tokenizer and shard manifest before implementation.

## Acceptance tests

- DSP image builds reproducibly.
- Load/unload succeeds on a named supported device.
- Kernel outputs match reference within per-op tolerances.
- No out-of-bounds DMA or tensor access.
- VTCM allocation and release are leak-free.
- Thermal throttling and cancellation are handled.
- MoE expert selection matches reference.
- DeltaNet recurrent state matches reference across chunk boundaries.
- Engram streaming peak RAM stays under configured budget.
- Cold-cache and warm-cache latency are measured.
- Power, temperature and throughput are reported.
- Unsupported devices fail closed with a clear capability report.

## Status

Initial state: architecture specified; kernels not yet hardware-verified. No performance or model-support claim may be made until the named device tests pass.
