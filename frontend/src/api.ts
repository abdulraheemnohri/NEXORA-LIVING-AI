export type Health = { status: string; service: string; version?: string };
export type Message = { role: "user" | "assistant"; content: string };
export type Conversation = { conversation_id: string; updated_at: string; message_count: number };
export type ChatResult = { conversation_id: string; response: string; model: string; mode: string };
export type MemoryItem = { id: number; kind: string; content: string; tags: string; created_at: string; updated_at: string };
export type Agent = { id: number; name: string; instructions: string; enabled: number };
export type AgentTask = { id: number; agent_id: number; agent_name: string; prompt: string; status: string; result?: string; model?: string };
export type Workflow = { id: number; name: string; description: string; steps: { action: string; query?: string; prompt?: string }[] };
export type Approval = { id: number; title: string; details: string; status: string; created_at: string };
export type ModelCatalogEntry = { id: string; repo_id: string; name: string; task: string; parameters: string; architecture: string; license: string; gated: boolean; languages: string[]; modalities?: string[]; context?: string; hardware_note?: string; description: string; download_allowed: boolean; download: { status: string; path?: string; error?: string; note?: string }; execution: string };
export type ModelStatus = { configured: boolean; model: string; base_url: string | null; runtime: string; download_manager: string; note: string; inference_status: string; catalog: ModelCatalogEntry[]; downloads: Record<string, {status:string;path?:string;error?:string}> };
export type Metrics = { platform: string; python: string; uptime_seconds: number; disk: { total_gb: number; used_gb: number; free_gb: number }; memory: { total_mb: number; available_mb: number } | null; gpu: string };


export type LivingConfig = { enabled: boolean; active_hours_per_day: number; maintenance_start: string; timezone: string; poll_interval_seconds: number };
export type LivingTask = { id: number; title: string; instruction: string; action: string; parameters: Record<string, unknown>; status: string; result?: unknown; error?: string; created_at: string };
export type LivingStatus = { system: string; operating: { state: string; local_time: string; timezone: string; active_hours_per_day: number; maintenance_start: string; maintenance_minutes: number }; worker: { enabled: boolean; last_heartbeat: string | null }; queue: Record<string, number>; safe_actions: string[]; inference: string; last_maintenance?: {maintenance_day: string; status: string; finished_at: string} | null };


export type LivingSkill = { id: number; version: number; name: string; description: string; definition: {action: string; parameters: Record<string, unknown>}[]; status: string; test_report?: {passed: boolean; executed: boolean; errors: string[]} };

const DEFAULT_API = "http://127.0.0.1:8000";
export function getApiBase(): string {
  const saved = localStorage.getItem("nexora.apiBase");
  return (saved || DEFAULT_API).trim().replace(/\/+$/, "");
}
export function setApiBase(value: string): void {
  localStorage.setItem("nexora.apiBase", value.trim().replace(/\/+$/, ""));
}
async function request<T>(path: string, init?: RequestInit): Promise<T> {
  const response = await fetch(`${getApiBase()}${path}`, {
    ...init,
    headers: { "Content-Type": "application/json", ...init?.headers },
  });
  const payload = await response.json().catch(() => ({}));
  if (!response.ok) {
    const detail = typeof payload.detail === "string" ? payload.detail : `Request failed (${response.status})`;
    throw new Error(detail);
  }
  return payload as T;
}
const post = (path: string, body?: unknown) => request<never>(path, { method: "POST", body: JSON.stringify(body ?? {}) });
const put = (path: string, body: unknown) => request<never>(path, { method: "PUT", body: JSON.stringify(body) });
export const api = {
  health: () => request<Health>("/api/health"),
  providers: () => request<{selected_provider: string; items: ProviderItem[]; security: string}>("/api/providers"),
  selectProvider: (provider: string) => post("/api/providers/select", {provider}),
  testProvider: () => post("/api/providers/test"),
  capabilityTools: () => request<{items: CapabilityTool[]}>("/api/capabilities/tools"),
  installTool: (id: string, enabled = true) => post(`/api/capabilities/tools/${encodeURIComponent(id)}/install`, {enabled}),
  uninstallTool: (id: string) => request<{id: string; uninstalled: boolean}>(`/api/capabilities/tools/${encodeURIComponent(id)}`, {method: "DELETE"}),
  capabilitySkills: () => request<{items: CapabilitySkill[]}>("/api/capabilities/skills"),
  installSkill: (id: string, enabled = true) => post(`/api/capabilities/skills/${encodeURIComponent(id)}/install`, {enabled}),
  uninstallSkill: (id: string) => request<{id: string; uninstalled: boolean}>(`/api/capabilities/skills/${encodeURIComponent(id)}`, {method: "DELETE"}),
  runCapabilitySkill: (id: string, prompt: string) => post(`/api/capabilities/skills/${encodeURIComponent(id)}/run`, {prompt}),

  conversations: () => request<{ items: Conversation[] }>("/api/conversations"),
  conversation: (id: string) => request<{ conversation_id: string; messages: Message[] }>(`/api/conversations/${encodeURIComponent(id)}`),
  chat: (message: string, conversationId: string) =>
    request<ChatResult>("/api/chat", { method: "POST", body: JSON.stringify({ message, conversation_id: conversationId }) }),
  memories: (q = "") => request<{ items: MemoryItem[] }>(`/api/memory?q=${encodeURIComponent(q)}`),
  addMemory: (content: string, kind = "note") => post("/api/memory", { content, kind }),
  deleteMemory: (id: number) => request<{ deleted: boolean }>(`/api/memory/${id}`, { method: "DELETE" }),
  agents: () => request<{ items: Agent[] }>("/api/agents"),
  addAgent: (name: string, instructions: string) => post("/api/agents", { name, instructions, enabled: true }),
  tasks: () => request<{ items: AgentTask[] }>("/api/agent-tasks"),
  runAgent: (agent_id: number, prompt: string) => post("/api/agent-tasks", { agent_id, prompt }),
  workflows: () => request<{ items: Workflow[] }>("/api/workflows"),
  addWorkflow: (name: string, description: string, steps: Workflow["steps"]) => post("/api/workflows", { name, description, steps }),
  runWorkflow: (id: number) => post(`/api/workflows/${id}/run`),
  deleteWorkflow: (id: number) => request<{ deleted: boolean }>(`/api/workflows/${id}`, { method: "DELETE" }),
  approvals: () => request<{ items: Approval[] }>("/api/approvals"),
  addApproval: (title: string, details: string) => post("/api/approvals", { title, details }),
  decideApproval: (id: number, decision: "approved" | "rejected") => post(`/api/approvals/${id}/decision?decision=${decision}`),
  model: () => request<ModelStatus>("/api/models"),
  downloadModel: (id: string) => post(`/api/models/${encodeURIComponent(id)}/download`),
  hardware: () => request<HardwareInventory>("/api/hardware"),
  testModel: () => post("/api/models/test"),
  metrics: () => request<Metrics>("/api/system/metrics"),
  livingStatus: () => request<LivingStatus>("/api/living/status"),
  livingConfig: () => request<LivingConfig>("/api/living/config"),
  updateLivingConfig: (config: LivingConfig) => put("/api/living/config", config),
  livingTasks: () => request<{ items: LivingTask[] }>("/api/living/tasks"),
  enqueueLivingTask: (task: { title: string; instruction: string; action: string; parameters: Record<string, unknown>; requires_approval: boolean }) => request<LivingTask>("/api/living/tasks", { method: "POST", body: JSON.stringify(task) }),
  decideLivingTask: (id: number, decision: "approved" | "rejected") => post(`/api/living/tasks/${id}/decision?decision=${decision}`),
  cancelLivingTask: (id: number) => post(`/api/living/tasks/${id}/cancel`),
  retryLivingTask: (id: number) => post(`/api/living/tasks/${id}/retry`),
  livingSkills: () => request<{ items: LivingSkill[] }>("/api/living/skills"),
  createLivingSkill: (skill: {name: string; description: string; steps: LivingSkill["definition"]}) => request<LivingSkill>("/api/living/skills", {method: "POST", body: JSON.stringify(skill)}),
  testLivingSkill: (id: number) => post(`/api/living/skills/${id}/test`),
  decideLivingSkill: (id: number, decision: "approved" | "rejected") => post(`/api/living/skills/${id}/decision?decision=${decision}`),
  activateLivingSkill: (id: number) => post(`/api/living/skills/${id}/activate`),
  runLivingSkill: (id: number) => post(`/api/living/skills/${id}/run`),
};

export type HardwareInventory = {
  host: { os: string; system: string; machine: string; processor: string };
  cpu: { logical_cores: number; features: string[] };
  accelerators: { name: string; state: string; programmable: boolean; verified: boolean; note: string }[];
  execution: { runtime: string; portable_cpu_reference: string; native_model_inference: string; llama_cpp: string; qualcomm_qnn: string };
  honesty: string;
};

export type ProviderItem = { id: string; name: string; api: string; state: string; selected: boolean; model: string; capabilities: string[]; integrated_capabilities: string[]; pending_capabilities: string[]; note: string; credential_env?: string };
export type CapabilityTool = { id: string; name: string; description: string; risk: string; implemented: boolean; installable: boolean; installed: boolean; enabled: boolean; source: string };
export type CapabilitySkill = { id: string; name: string; description: string; tools: string[]; status: string; installed: boolean; enabled: boolean };
