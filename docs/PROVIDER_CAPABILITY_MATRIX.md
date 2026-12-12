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
