# Project Status — NEXORA LIVING AI

## Current branch

`feature/hexagon-native-c-engine`

## Latest work

Added the NHNE (NEXORA Hexagon Native Engine) architecture specification.

### Completed in this branch
- Reworked README to define the Qualcomm inference direction as a model-specific native C engine.
- Explicitly excluded llama.cpp and Qualcomm QNN from the NHNE execution path.
- Added native engine architecture and module boundaries.
- Added kernel implementation plan for portable C reference kernels, MoE scheduling, Gated DeltaNet and Engram storage streaming.
- Added device compatibility and evidence-based release status matrix.
- Documented security, bounded-memory I/O, capability detection and validation requirements.

### Not implemented / not verified
- No Hexagon v81 native kernel source has been compiled or executed.
- No vendor toolchain or device-specific low-level interface was available during this documentation update.
- No MoE fusion, HMX kernel, direct UFS DMA path or 20B Engram implementation is claimed complete.
- No benchmark result is claimed.
- Existing FastAPI/React/Android product foundation has not been modified by this change.

## Next engineering milestones

1. Inventory existing backend model adapter and isolate it behind a stable engine interface.
2. Add `engine/` portable C reference implementation and CMake host build.
3. Add model-manifest inspection and architecture compatibility reporting.
4. Implement bounded storage streaming and Engram artifact verifier.
5. Implement CPU reference MoE and Gated DeltaNet operators.
6. Obtain and verify the exact Qualcomm target device, firmware, compiler/toolchain and permitted device interface.
7. Bring up a minimal Hexagon kernel before implementing optimized model-specific kernels.
8. Run numerical parity, memory high-water, storage I/O, thermal and sustained-load tests.
9. Integrate engine status and profiling into FastAPI and React dashboard.
10. Add physical-device CI/benchmark receipts when target hardware is available.

## Validation status

Documentation changes were fetched back from the target branch and verified to exist. No source build or automated test suite was run because this branch update changes documentation only.
