# Provider, Hermes, Gemma and capability integration

## Current provider adapters

NEXORA supports provider selection and a shared local tool loop for these hosted APIs:

| Provider | Text adapter | Function calling | Credentials |
|---|---|---|---|
| OpenAI | Responses API | 3 local allow-listed tools | `OPENAI_API_KEY` |
| Anthropic | Messages API | 3 local allow-listed tools | `ANTHROPIC_API_KEY` |
| Google Gemini | GenerateContent API | 3 local allow-listed tools | `GEMINI_API_KEY` |

Model IDs are configurable using `OPENAI_MODEL`, `ANTHROPIC_MODEL` and `GEMINI_MODEL`. Defaults are examples; use a model ID available to the account and supported by the endpoint.

The common tool loop currently exposes only:
- `system_health` — read local service health.
- `memory_search` — search local SQLite memory.
- `memory_save` — save a local user-provided note.

The user can install, disable or uninstall these tools. A disabled or uninstalled tool is rejected by the executor even if a model requests it. The tool loop has a bounded number of rounds and never executes arbitrary code.

## Configure a provider

1. Copy `backend/.env.example` to `backend/.env`.
2. Add the key for the provider you intend to use.
3. Set `NEXORA_PROVIDER=openai`, `anthropic` or `gemini`.
4. Set the matching model ID if the default is unavailable.
5. Restart the backend and use **Providers & skills → Test selected provider**.

Do not commit `.env`, paste credentials into chat, or put keys in frontend settings. Provider status returns only whether a key is configured and the name of the environment variable; it never returns the key.

## Capability registry

The API exposes:
- `GET /api/providers`
- `POST /api/providers/select`
- `POST /api/providers/test`
- `GET /api/capabilities`
- `GET /api/capabilities/tools`
- `POST /api/capabilities/tools/{tool_id}/install`
- `DELETE /api/capabilities/tools/{tool_id}`
- `GET /api/capabilities/skills`
- `POST /api/capabilities/skills/{skill_id}/install`
- `DELETE /api/capabilities/skills/{skill_id}`
- `POST /api/capabilities/skills/{skill_id}/run`

Six built-in skill packs are installed on first database initialization: Research assistant, Software engineer, Knowledge manager, Automation planner, System operator and Multimodal assistant. They are reusable task instructions, not arbitrary executable code.

## Hermes Agent integration boundary

Hermes Agent is an independent agent harness, not a model API. Its upstream toolset includes web search/extraction, browser automation, terminal/process, file read/patch, vision, image generation, TTS, memory, session search, todo, cron, code execution, subagent delegation, messaging, MCP, computer use and video tools. Tool availability depends on the Hermes version, platform, credentials and configured terminal/browser backends.

NEXORA lists the Hermes toolsets and individual tool categories so they can be audited. They are marked **runtime pending** until a local Hermes installation and a reviewed bridge are configured. NEXORA does not silently download or execute third-party skill bundles or plugins. Use the official Hermes installation and skills documentation:
- https://hermes-agent.nousresearch.com/docs
- https://github.com/NousResearch/hermes-agent

A Hermes skill/plugin may run code, use a terminal or access external accounts. Review its source, permissions, license and required credentials before installing it. Keep destructive operations, browser credential use, messaging and remote access behind user approval.

## Gemma and local models

Gemma is a family of open-weight models, not the Gemini cloud API. Model variants have different text, vision and audio capabilities. The Hugging Face model catalog can stage eligible model files, but this NSEE milestone does not yet implement verified Gemma token generation, tokenizer loading, graph import or device kernels. Therefore Gemma and NSEE are shown as local runtime/model entries, not selectable chat providers.

Do not mark a downloaded model as executable. A model becomes available only after its architecture loader, tokenizer, operators, device backend and differential tests pass.

## Not yet integrated

The following are capability targets, not currently executable NEXORA tools:
- OpenAI web/file search, computer use, image generation, audio, realtime sessions and remote MCP.
- Anthropic web search/fetch, computer/browser use, code execution, memory tools and remote MCP.
- Gemini Google Search grounding, URL context, code execution, Live audio/video sessions, embeddings and model-specific multimodal functions.
- Hermes browser, terminal, file, code, messaging, cron, delegation, plugins and MCP runtime calls.
- Gemma local inference, vision/audio adapters and on-device generation.

These features require separate adapters, host runtimes, model/account eligibility, permissions and tests. The capability registry deliberately distinguishes a provider's upstream feature from a feature actually integrated and enabled in NEXORA.

## Gemma 4 catalog

The Hugging Face catalog includes Gemma 4 E2B, E4B, 12B Unified and 26B A4B checkpoints. The official model cards describe:
- E2B/E4B: 128K context; text and image inputs; audio input for ASR/translation; video understanding through frame input; function calling; reasoning and coding.
- 12B Unified: 256K context; multimodal input including audio.
- 26B A4B: sparse MoE with approximately 25.2B total and 3.8B active parameters; image/video-frame input and tool calling.
- Gemma 4 models support multilingual use and have Apache-2.0 model cards.

The model catalog exposes modalities, context and a hardware note. The effective/active parameter count must not be mistaken for full checkpoint size or runtime memory. The 6 GB mobile device profile must not attempt full-precision Gemma 4 E2B/E4B execution. A quantized model still requires a validated tokenizer, graph loader, multimodal operators, memory planner and NSEE backend before use.

Official model cards:
- https://huggingface.co/google/gemma-4-E2B-it
- https://huggingface.co/google/gemma-4-E4B-it
- https://huggingface.co/google/gemma-4-12B-it
- https://huggingface.co/google/gemma-4-26B-A4B-it

## Hermes skill and plugin installation

When Hermes Agent is installed independently, its own manager can discover and install community skills after a security scan:

```text
hermes tools
hermes skills browse
hermes skills search <keyword>
hermes skills install <catalog-source/path>
hermes plugins
```

The exact catalog slug must be copied from Hermes' own browse/search output. Do not guess package names. Inspect the skill/plugin source, declared permissions, license and execution environment before enabling it. Terminal, browser vault, computer use, messaging, cron and remote MCP tools require explicit per-tool enablement and a suitable sandbox/runtime.

NEXORA's current built-in six skills and three local tools are installed automatically in its own SQLite registry. Hermes catalog skills/plugins remain external and are not silently installed into the user's machine by a backend API.
