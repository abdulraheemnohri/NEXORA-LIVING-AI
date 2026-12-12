# NSEE Native Engine

This directory defines the C ABI boundary for NEXORA Native Silicon Execution Engine.

- `include/nsee_backend.h`: versioned backend ABI.
- `backends/`: vendor/architecture adapters (to be added per verified SDK).
- `kernels/`: portable reference kernels and optimized kernels.
- `tests/`: differential, bounds, alignment and device tests.

No backend is considered implemented merely because the ABI exists. Each backend must provide a real probe, allocator, transfer/synchronization path and executable self-test on named hardware.

Qualcomm Hexagon v81 design: `../docs/HEXAGON_V81_QWEN4_KERNEL_PLAN.md`.

The ABI is intentionally vendor-neutral. Vendor-specific APIs belong inside their backend adapter, not in the FastAPI service or React UI.

## V3 native C core

See [V3 README](v3/README.md) for the standalone C11 runtime, 8 MiB MoE tile planner, DeltaNet reference kernel, storage-to-device DMA contract and tests.
