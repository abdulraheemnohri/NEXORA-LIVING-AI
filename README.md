# NEXORA LIVING AI

Local-first personal AI platform: FastAPI control plane, React control center, native Android companion, and a hardware-specific native inference engine.

## Current application foundation

- Backend: FastAPI, SQLite conversation memory, local model adapter.
- Frontend: React + TypeScript + Vite.
- Android: Kotlin + Jetpack Compose companion.
- Host agent: authenticated Windows/Linux agent with scoped telemetry and allow-listed app launch.
- Browser extension: user-triggered Chrome/Edge companion.
- AI Operations Center: specialist agent profiles, allow-listed workflows, knowledge notes, approval ledger, model diagnostics and browser-native voice.

## Native inference direction

NEXORA's Qualcomm target is **NEXORA Hexagon Native Engine (NHNE)**: a purpose-built, model-specific C inference engine targeting verified Qualcomm Hexagon hardware.

**NHNE target-runtime exclusions:**
- No llama.cpp.
- No Qualcomm QNN.
- No general-purpose LLM runtime dependency in the Hexagon execution path.

The engine is designed around:
- Portable C reference kernels for correctness and non-Qualcomm fallback.
- A separately compiled Hexagon v81 backend, enabled only when the exact SoC, firmware, compiler/toolchain and device-access interface are verified.
- Model-specific MoE routing/fusion and tiled execution.
- A dedicated Gated DeltaNet operator for model variants that actually contain it.
- Bounded UFS-backed Engram/table streaming with checksums, caching and measured memory/I/O behavior.
- Runtime capability detection, profiling and numerical parity tests.

This is an architecture and implementation plan, not a claim that the Hexagon backend or the referenced Qwen4 kernels are already implemented. The reported 8 MB on-chip-memory fusion and 11.5 GB Engram streaming behavior must be reproduced and validated on the exact target device before being advertised as supported.

### NHNE documentation

- [Native engine architecture](docs/HEXAGON_NATIVE_ENGINE.md)
- [Kernel and memory implementation plan](docs/HEXAGON_KERNEL_PLAN.md)
- [Hardware compatibility and validation matrix](docs/HEXAGON_HARDWARE_COMPATIBILITY.md)

Qualcomm's public Hexagon overview describes its heterogeneous scalar, vector and tensor/matrix architecture: https://www.qualcomm.com/processors/hexagon. Exact v81 programming interfaces and device permissions must be verified independently for each target.

## Installation (Linux development foundation)

Requirements: Linux, Python 3.11+, Node.js 20+, npm, git.

```bash
git clone https://github.com/abdulraheemnohri/NEXORA-LIVING-AI.git
cd NEXORA-LIVING-AI
git checkout feature/hexagon-native-c-engine
chmod +x install.sh start.sh stop.sh
./install.sh
./start.sh
```

React: http://127.0.0.1:5173 · API: http://127.0.0.1:8000/docs

The API works in setup mode without a model. The existing generic OpenAI-compatible adapter is retained only as a temporary integration boundary and is not the NHNE runtime. The long-term Qualcomm inference path is the native C engine described above.

## AI Operations Center

The React dashboard includes:
- Specialist agents with instruction profiles and model-backed task runs.
- A workflow builder with a strict allow-list: `system.health`, `memory.search`, `chat.respond`.
- Explicit knowledge notes with search and delete.
- Human approval queue (decisions are recorded, not automatically executed).
- Local model endpoint diagnostics.
- Browser-native voice input/output when supported.
- Host telemetry for supported platform metrics.

See [AI Operations Center documentation](docs/AI_OPERATIONS_CENTER.md).

## Verification

```bash
cd backend && pytest -q
cd ../frontend && npm install && npm test && npm run build
```

## Capability boundaries

The current application foundation does not yet include a verified Hexagon v81 backend, model downloader, GPU/NPU telemetry, always-on wake word, offline neural STT/TTS, vision inference, semantic vector memory, remote authentication, unrestricted tool execution or 3D avatar rendering. The project must report unavailable capabilities rather than simulate them.

The portable C reference backend and Hexagon device backend are separate targets. A non-Qualcomm device can run the application and CPU reference engine but cannot use the Qualcomm Hexagon v81 backend.

Keep the API on localhost unless authentication, TLS and firewall rules are configured.

## Device control architecture

See [Universal device and OS control architecture](docs/UNIVERSAL_CONTROL_ARCHITECTURE.md), [PC agent setup](agents/pc-agent/README.md), and [AI Operations Center](docs/AI_OPERATIONS_CENTER.md).
