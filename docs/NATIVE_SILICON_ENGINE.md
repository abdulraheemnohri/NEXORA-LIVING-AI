# NEXORA Native Silicon Execution Engine (NSEE)

## Decision

NEXORA's primary local inference architecture is a hardware-native execution engine. The project does not use llama.cpp or Qualcomm QNN as its inference runtime. It owns its graph representation, operator registry, memory planner, scheduler, backend ABI, model adapters and kernel test suite.

This is a multi-backend architecture, not one universal kernel. Each vendor backend is independently compiled, capability-probed and tested. Unsupported devices use an explicitly selected native CPU backend or report that a capability is unavailable.

## Layers

1. Model front end: tokenizer, model metadata, tensor layout, graph import and architecture-specific model parser.
2. NSEE graph IR: typed operations, layouts, quantization, dependency graph and shape constraints.
3. Compiler: graph partitioning, operator fusion, tile planning, quantization lowering and backend code generation.
4. Runtime: asynchronous command queues, resource arbitration, memory pools, event/fence handling and cancellation.
5. Native backend ABI: CPU, GPU, NPU, DSP, matrix accelerator and storage I/O adapters.
6. Kernel libraries: vendor/architecture-specific C, C++, shader or assembly kernels.
7. Validation: reference implementations, numerical tolerances, differential tests, performance counters and thermal/power measurements.

## Required execution contract

Every backend reports:
- vendor, device, architecture and driver/runtime version;
- supported data types, layouts, operations and maximum dimensions;
- memory domains and alignment requirements;
- command submission and synchronization behavior;
- power/thermal constraints where exposed;
- supported storage and DMA paths;
- limitations and unsupported operations.

The scheduler must never infer support from a marketing name alone. It probes actual hardware, driver, SDK, firmware and kernel availability.

## No llama.cpp / no QNN

- Do not add llama.cpp as a dependency, subprocess, server or fallback.
- Do not add QNN/QNN EP as a runtime dependency or execution path.
- Do not silently route to either runtime.
- Qualcomm development may use the public Hexagon SDK toolchain and documented platform interfaces needed to build/load custom DSP code. This is not QNN inference.
- If a supported Qualcomm platform requires a vendor-signed loader, DSP service, FastRPC transport or firmware interface, use that platform interface as a transport/loader only. Do not claim unrestricted bare-metal control where the OS/firmware owns the device.

## Execution placement

- CPU: tokenization, control flow, unsupported operators, small reductions, scheduling and reference kernels.
- GPU: large parallel matrix/tensor work, image/video and rendering workloads.
- NPU: supported low-power tensor operators and fused subgraphs.
- DSP/vector: audio, signal processing, quantized vector operations and eligible custom kernels.
- Matrix engines: tiled GEMM, attention projections and architecture-specific fused kernels.
- Storage: model weight paging and bounded streaming buffers.

NSEE uses heterogeneous scheduling. It does not assume that every operator belongs on the NPU or that moving data between accelerators is free.

## Memory hierarchy

Use explicit memory domains:
- accelerator on-chip SRAM/TCM;
- accelerator-local scratch;
- shared system memory;
- pageable system RAM;
- pinned/registered DMA buffers where supported;
- GPU VRAM/unified memory;
- local SSD/UFS/NVMe storage.

On-chip memory is a working set, not a place to hold every model parameter. Use tiling, expert streaming, prefetch and double buffering. Storage-to-accelerator DMA is platform-specific; most systems still require driver-managed staging or shared memory. Never promise that storage-backed weights "never touch RAM" unless a measured, documented platform path proves it.

## MoE execution

- Router computes selected experts and records top-k indices/weights.
- Expert weights are loaded in tiles into the fastest supported memory domain.
- Fuse operations only when tensor lifetime, scratch requirements and numerical validation permit.
- Reuse buffers and overlap DMA with compute where supported.
- Preserve expert ordering and deterministic routing semantics.
- Handle expert cache misses and storage stalls without unbounded RAM growth.

An 8 MiB on-chip memory budget cannot hold arbitrary full MoE layers. The compiler must prove each fused tile fits after accounting for activations, weights, accumulators, alignment, double buffers and runtime scratch.

## Model support

Model architecture support is independent of accelerator support. A model is enabled only when:
1. parser and tokenizer are verified;
2. all required operators have tested implementations;
3. precision and quantization formats are understood;
4. memory planner proves the model fits the selected execution plan;
5. differential accuracy tests pass;
6. long-context, cancellation and recovery tests pass.

## Security

- Verify signed model manifests and artifact hashes.
- Treat model files and tokenizer metadata as untrusted input.
- Bounds-check every tensor, shape and DMA descriptor.
- Keep DSP kernels memory-safe within the available C/toolchain constraints.
- Do not expose arbitrary kernel loading to agents.
- Kernel packages must be signed, versioned and rollback-capable.
- Keep System 1 policy enforcement outside the replaceable model runtime.

## Status labels

Use only: planned, scaffolded, building, hardware-unverified, verified-on-device, unsupported.

Never label an architecture as verified without device, OS, driver, SDK, firmware, benchmark and test evidence.
