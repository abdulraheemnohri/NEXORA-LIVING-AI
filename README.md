# NEXORA LIVING AI

Local-first personal AI platform with a React control center, FastAPI orchestration backend, native Android companion, PC agent and a hardware-native inference architecture.

## Native inference direction

NEXORA uses the **Native Silicon Execution Engine (NSEE)**. The project does not use llama.cpp or Qualcomm QNN as its inference runtime. NSEE owns the model graph, operator registry, scheduler, memory planner, backend ABI and kernel validation.

The first specialized accelerator target is Qualcomm Hexagon v81 using custom DSP-side C kernels and the supported Hexagon toolchain/platform loading interfaces. This is not unrestricted bare-metal access: commercial Snapdragon devices remain governed by OS, driver, firmware, secure-boot and vendor interface boundaries.

NSEE is designed for heterogeneous CPU, GPU, NPU, DSP, matrix-engine and storage execution across mobile and PC silicon. A hardware backend is only marked verified after a named device/driver/firmware build passes real kernel tests.

## AI provider and skills integration\n\n- [Provider capability matrix, Hermes integration and Gemma boundaries](docs/PROVIDER_CAPABILITY_MATRIX.md)\n- [Provider environment template](backend/.env.example)\n\n## NSEE V3 — Bare-Metal C

- [V3 native C runtime, MoE tile planner, DeltaNet reference and storage-DMA ABI](native/v3/README.md)

## Project status and roadmap

- [Current implementation status and remaining roadmap](PROJECT_STATUS.md)

## Architecture documentation

- [Native Silicon Execution Engine](docs/NATIVE_SILICON_ENGINE.md)
- [Hugging Face mini-model catalog and download manager](docs/HUGGING_FACE_MINI_MODELS.md)
- [NSEE runtime implementation status](docs/NSEE_RUNTIME_STATUS.md)
- [Mobile and PC Chip Support Matrix](docs/CHIP_SUPPORT_MATRIX.md)
- [Hexagon v81 and Qwen4 Kernel Plan](docs/HEXAGON_V81_QWEN4_KERNEL_PLAN.md)
- [Native backend C ABI](native/include/nsee_backend.h)
- [Native engine directory](native/README.md)
- [Universal device control architecture](docs/UNIVERSAL_CONTROL_ARCHITECTURE.md)

## Qualcomm Hexagon v81

Planned native kernels:
- HVX vector primitives and quantized dot products.
- Tiled matrix operations using HMX only where documented toolchain/device support is verified.
- Qwen4 Gated DeltaNet recurrent-state kernels.
- MoE routing and fused expert tiles.
- Engram/n-gram lookup, bounded page cache and storage streaming.

Memory design uses on-chip SRAM/TCM as a bounded tile/scratch budget, not as storage for an entire arbitrary MoE layer. UFS-to-accelerator transfer is platform-specific and may require driver-managed host staging or shared memory. The system aims to avoid loading the complete Engram table into RAM; it does not claim zero RAM use.

## Current application components

- `backend/`: FastAPI service, SQLite conversation memory and model orchestration baseline.
- `frontend/`: React + TypeScript + Vite control center.
- `android/`: Kotlin + Jetpack Compose companion.
- `agents/pc-agent/`: authenticated Windows/Linux host agent with scoped telemetry and allow-listed app launch.
- `browser-extension/`: user-triggered Chrome/Edge companion.
- `native/`: NSEE C ABI and native backend/kernel workspace.
- `docs/`: architecture and implementation plans.

## Setup

The repository supports Linux shell setup and a Windows Task Scheduler supervisor. Hardware-specific SDK build chains remain separate implementation work.

Requirements for the current Linux app foundation: Python 3.11+, Node.js 20+, npm and git.

```bash
git clone https://github.com/abdulraheemnohri/NEXORA-LIVING-AI.git
cd NEXORA-LIVING-AI
chmod +x install.sh start.sh stop.sh
./install.sh
./start.sh
```

React: `http://127.0.0.1:5173` · API: `http://127.0.0.1:8000/docs`

The base application can run in setup mode without a model. Native model execution is not yet claimed as available until a backend and model pass device validation.

## Security and capability boundaries

- Keep APIs on localhost unless authentication, TLS and firewall rules are configured.
- Arbitrary shell execution is intentionally disabled.
- Hardware is reported as detected, programmable, or verified separately.
- Never fabricate NPU support, DMA access, model compatibility, benchmark results or accelerator memory capacity.
- Model/kernel packages require integrity verification and controlled activation.
- Sensitive external actions require explicit approval.

## Verification

```bash
cd backend && pytest -q
cd ../frontend && npm install && npm test && npm run build
```

Hardware verification must additionally record exact SoC, board, OS, driver, firmware, SDK/compiler versions, kernel tests, numerical tolerances, memory use, thermal state and benchmark methodology.

## Living operations loop

NEXORA includes a persistent user-command task queue, SQLite-backed task state, heartbeat monitoring, a configurable operating schedule and an audit trail. Default operation is 22 active hours per day with a 2-hour maintenance window at 02:00 Asia/Karachi; configure 24 hours if desired. The built-in worker currently executes only `system.health`, `memory.search` and `memory.save`. Other actions are rejected or remain proposals until their tools and permissions are implemented.

- [Living operations loop and API](docs/AI_OPERATIONS_CENTER.md)
- [Windows continuous local operation](docs/WINDOWS_CONTINUOUS_OPERATION.md)

### Windows setup

On Windows 10/11 with Python 3.11+ and Node.js 20+:
```powershell
Set-ExecutionPolicy -Scope Process Bypass
.\scripts\windows\Install-Nexora.ps1
```
This registers a current-user Task Scheduler startup task and restarts failed local processes. It requires the user session to be logged in and keeps the API bound to localhost.
