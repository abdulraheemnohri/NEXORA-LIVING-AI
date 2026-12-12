# NEXORA Universal Device & OS Control Architecture

## Product goal
One AI command center coordinates user-approved operations across PC, Android, browsers, operating systems and connected services. Each environment runs a dedicated connector/agent. The model proposes plans; deterministic policy checks permissions; a human approval gate handles consequential actions; an execution adapter performs only supported operations; an audit ledger records the outcome.

## Architecture layers
1. **Control plane:** React command center, FastAPI API, identity/pairing, device registry, policy engine, approvals, audit history.
2. **AI plane:** local/remote model router, agent planner, memory retrieval, task decomposition. Models cannot directly invoke OS APIs.
3. **Execution plane:** Windows/Linux PC agent, Android companion, browser extension, service connectors.
4. **Security plane:** per-device identity, short-lived pairing, scoped capabilities, user consent, signed action receipts, revocation and audit.

## Device targets
| Target | Intended integration | Safety boundary |
|---|---|---|
| Windows 10/11 | Local PC agent; system/process telemetry; allow-listed app launch; later UI automation adapter | No unrestricted PowerShell, registry or admin execution |
| Linux | Local PC agent; system/process telemetry; allow-listed app launch; later desktop automation adapter | No unrestricted shell or sudo |
| Android | Companion app; chat, notifications and user-mediated intents; optional explicitly enabled accessibility/notification services | Android sandbox remains authoritative; no silent permission escalation |
| Chrome/Edge | Browser extension with explicit active-tab permissions and per-site allow-list | No password capture, hidden browsing or unattended transactions |
| Other OS | Adapter interface; capability detection first | Unsupported operations are reported unavailable |
| Connected services | OAuth/API connectors with narrow scopes | Never ask for passwords/OTP/cookies; secrets stay server-side |

## Command lifecycle
1. User asks for an action.
2. Planner creates a typed action proposal with target device, capability, parameters and expected impact.
3. Policy engine checks device pairing, capability scope, risk and user consent.
4. Read-only operations may execute within configured scopes.
5. Write, destructive, financial, account, security and administrative actions require explicit approval.
6. Adapter validates parameters again and executes only its allow-list.
7. Agent returns structured result and audit receipt.
8. User can revoke a device or connector at any time.

## Capability groups
- Observe: device status, disk/memory/CPU, process list, app inventory.
- Navigate: open a user-selected URL or allow-listed application.
- Organize: user-selected file operations with preview and confirmation.
- Automate: browser form filling and UI workflows with per-site scope and final confirmation.
- Maintain: updates, service restarts and configuration changes only through signed, reviewed, reversible tasks.
- Communicate: draft messages; sending requires explicit approval.
- Developer: GitHub/Figma/build/test workflows through scoped connectors.

## Current implementation in this milestone
- A separate authenticated PC agent for Windows/Linux.
- Host system metrics and process inventory.
- Allow-listed app launch using a configured absolute executable path.
- No shell execution, admin commands, registry changes or destructive file operations.
- React AI operations dashboard has model diagnostics, approval ledger, workflow allow-list, browser-native voice and memory notes.

## Not yet implemented
- Device pairing registry and remote command relay.
- React UI to connect/configure PC agent and manage device identities.
- Browser extension package and tab-control relay.
- Android notification listener/accessibility adapters.
- Native Windows UI automation and Linux desktop automation.
- Signed audit receipts, RBAC, OAuth connector vault and remote TLS gateway.
- GPU/NPU telemetry, offline wake-word and neural STT/TTS.
These must be built and tested as independent adapters; they must not be represented as available before verified.

## Network deployment
The PC agent defaults to 127.0.0.1 and requires a bearer token. The existing FastAPI backend also defaults to localhost. For multi-device use, add a dedicated authenticated TLS gateway, explicit device pairing and per-device tokens before opening any port to a LAN. Never forward the unauthenticated development API to the public internet.
