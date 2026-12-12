# NSEE runtime implementation status

## Implemented in this phase

- Portable C11 tensor validation (rank, dimensions, overflow and element count).
- Bounded native C safetensors JSON-header parser: caller-owned metadata storage, supported dtype/shape/offset extraction, payload-bound checks, tensor byte-count validation, duplicate-name and overlapping-range rejection.
- Safetensors parser regression tests for metadata, F32/F16 tensors, shape/offset mismatches, capacity limits and overlapping payload ranges.
- Safetensors file-prefix reader: validates the 8-byte little-endian header length, file/header bounds and payload base offset.
- Bounded tensor-range reader through a caller-provided random-access callback; payloads can be read in chunks without loading or mapping the complete model file.
- Synthetic in-memory file-reader tests cover valid header/payload reads and out-of-bounds requests.
- Bounded caller-owned arena allocator with power-of-two alignment checks.
- Float32 reference operators: add, multiply, SiLU, RMSNorm and matrix multiplication.
- Symmetric per-tensor signed-int8 quantization and int8-by-int8 reference matrix multiplication with float32 output, scale validation and overflow-safe shape checks.
- CMake build and CTest unit suite.
- Durable SQLite task queue, 22-hour default operating schedule, configurable maintenance window, heartbeat worker, approval gate, audit trail and restart recovery.
- Declarative skill growth lifecycle: draft, static dry-run validation, user approval, activation and explicit user-triggered execution.
- Windows Task Scheduler supervisor scripts and PowerShell syntax validation in CI.\n- Durable SQLite task queue, operating schedule, heartbeat worker, approval gate and task lifecycle audit.\n- Crash recovery marks in-flight tasks as interrupted rather than blindly replaying them; retry requires an explicit user action.
- Backend host inventory endpoint reports CPU ISA flags and conservative accelerator/toolchain hints.
- CI builds and tests the native C runtime on Linux.

## Not implemented / not verified

- Full transformer graph importer and executor.
- General-purpose task planning/execution: the current worker runs only the safe local built-in actions and is not yet connected to a verified inference engine.
- Tokenizer and architecture/config parser.
- Shard manifest discovery/validation, tokenizer/config import, graph construction and inference. The new file reader can fetch bounded tensor ranges through a callback, but no OS-specific file adapter, shard index resolver or model execution path is integrated yet.
- Per-channel/group quantization, packed low-bit formats (int4/int2), calibration tooling and model quantization loaders.
- Hexagon v81 target compiler integration, DSP image loader and device RPC.
- HVX/HMX kernels, VTCM allocator and DMA queues.
- Qwen4 exact config/parser and Gated DeltaNet recurrent kernel.
- MoE router and expert kernel fusion.
- Engram table index format, UFS streaming, DMA and bounded page cache.
- GPU/NPU vendor backends for Apple, Intel, AMD, NVIDIA, MediaTek, Samsung, Google, Huawei and others.
- Android native bridge and Windows device driver/backend adapters.

## Build portable reference runtime

Linux/macOS:
```sh
cd native
./build.sh
```

Windows (Visual Studio Developer PowerShell):
```powershell
cmake -S native -B native/build
cmake --build native/build --config Release
ctest --test-dir native/build -C Release --output-on-failure
```

Portable CPU reference kernels are not a model inference engine. Hardware backend status remains unverified until device-level tests pass.
