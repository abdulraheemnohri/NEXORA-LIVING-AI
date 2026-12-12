# Native model setup

NEXORA does not use llama.cpp, QNN, or an OpenAI-compatible local inference server.

Local inference is provided by the NEXORA Native Silicon Execution Engine (NSEE). The engine owns its graph representation, operator registry, memory planner, scheduler, backend ABI and device-specific kernels.

## Current status

The application foundation runs in setup mode. The NSEE C ABI and hardware architecture are documented, but a complete model executor and device-verified accelerator backend are not yet delivered. Do not set a backend path or claim inference is available until the selected backend passes its device test suite.

## Qualcomm Hexagon v81 development

1. Identify the exact Snapdragon SoC, board, OS build, Hexagon revision, driver and firmware.
2. Install the compatible Qualcomm Hexagon SDK and Hexagon LLVM/Clang toolchain.
3. Confirm the target exposes a supported DSP image loading and host communication mechanism.
4. Build the NEXORA DSP-side C kernel package for that exact target.
5. Run scalar, memory, DMA, vector and matrix bring-up tests.
6. Validate numerical output against portable reference kernels.
7. Record power, thermal, memory and latency measurements.
8. Only then register the backend as verified for that device.

Commercial mobile and PC platforms retain OS, secure boot, driver and vendor firmware controls. Custom DSP C kernels do not imply unrestricted bare-metal access.

## Other chips

Use the [chip support matrix](CHIP_SUPPORT_MATRIX.md). Each vendor backend has its own SDK and capability contract. Hardware detection alone does not mean custom kernels are programmable.

## Configuration

The backend environment example contains:
- NSEE_BACKEND_LIBRARY: optional path to a built NSEE backend library.
- NSEE_MODEL_PATH: optional local model artifact path.

These values are not a claim that the current build can execute inference. The current backend intentionally reports setup/unavailable until the runtime ABI and hardware backend are integrated and verified.

## Memory and storage

Use bounded page caches, explicit memory domains, aligned staging buffers and measured DMA paths. UFS/NVMe is not automatically directly addressable by an NPU. Report host page-cache and staging memory in peak RAM measurements.
