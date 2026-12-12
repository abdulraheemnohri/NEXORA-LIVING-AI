import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Activity, Brain, Check, ChevronRight, CircleHelp, Cpu, Database, Heart, GitBranch,
  MessageSquare, Plus, RefreshCw, Send, Settings, ShieldCheck, Sparkles,
  Wifi, WifiOff, X, Menu, Server, Clock3, HardDrive, LockKeyhole, ExternalLink
} from "lucide-react";
import { api, getApiBase, setApiBase, type Conversation, type Message } from "./api";
import ControlCenter from "./ControlCenter";

type Page = "chat" | "intelligence" | "memory" | "health" | "permissions" | "settings" | "operations";
const nav: { id: Page; label: string; icon: typeof MessageSquare }[] = [
  { id: "chat", label: "Conversation", icon: MessageSquare },
  { id: "intelligence", label: "Intelligence", icon: Brain },
  { id: "memory", label: "Memory", icon: Heart },
  { id: "health", label: "System health", icon: Activity },
  { id: "permissions", label: "Permissions", icon: ShieldCheck },
  { id: "operations", label: "AI operations", icon: GitBranch },
  { id: "settings", label: "Settings", icon: Settings },
];
const newId = () => `chat-${Date.now().toString(36)}`;

export default function App() {
  const [page, setPage] = useState<Page>("chat");
  const [mobileNav, setMobileNav] = useState(false);
  const [apiBase, setApiBaseState] = useState(getApiBase());
  const [health, setHealth] = useState<"checking" | "online" | "offline">("checking");
  const [service, setService] = useState("Living AI Core");
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [conversationId, setConversationId] = useState("default");
  const [messages, setMessages] = useState<Message[]>([]);
  const [draft, setDraft] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState("");
  const [model, setModel] = useState("Not configured");
  const [mode, setMode] = useState("Setup mode");
  const [saving, setSaving] = useState(false);

  const refresh = useCallback(async () => {
    setHealth("checking");
    try {
      const status = await api.health();
      setService(status.service);
      setHealth("online");
      const result = await api.conversations();
      setConversations(result.items);
    } catch {
      setHealth("offline");
    }
  }, []);

  const loadConversation = useCallback(async (id: string) => {
    setConversationId(id);
    setPage("chat");
    setNotice("");
    try {
      const result = await api.conversation(id);
      setMessages(result.messages);
    } catch (error) {
      setMessages([]);
      setNotice(error instanceof Error ? error.message : "Could not load conversation.");
    }
  }, []);

  useEffect(() => { void refresh(); }, [refresh]);
  useEffect(() => {
    if (page === "chat" && conversationId === "default" && messages.length === 0) {
      void loadConversation("default");
    }
  }, [page, conversationId, messages.length, loadConversation]);

  const activeTitle = useMemo(() => nav.find(item => item.id === page)?.label ?? "Workspace", [page]);

  async function sendMessage() {
    const content = draft.trim();
    if (!content || busy) return;
    const id = conversationId;
    setDraft("");
    setMessages(current => [...current, { role: "user", content }]);
    setBusy(true);
    setNotice("");
    try {
      const result = await api.chat(content, id);
      setMessages(current => [...current, { role: "assistant", content: result.response }]);
      setModel(result.model);
      setMode(result.mode);
      const refreshed = await api.conversations();
      setConversations(refreshed.items);
    } catch (error) {
      setMessages(current => [...current, {
        role: "assistant",
        content: `I couldn't complete that request. ${error instanceof Error ? error.message : "Check the backend connection."}`,
      }]);
    } finally {
      setBusy(false);
    }
  }

  function startNewChat() {
    const id = newId();
    setConversationId(id);
    setMessages([]);
    setDraft("");
    setNotice("");
    setPage("chat");
    setMobileNav(false);
  }

  async function saveSettings() {
    setSaving(true);
    setApiBase(apiBase);
    await refresh();
    setSaving(false);
    setNotice(health === "online" ? "Backend connection refreshed." : "Settings saved. Backend is still unreachable.");
  }

  return (
    <div className="app-shell">
      <aside className={mobileNav ? "sidebar open" : "sidebar"}>
        <div className="brand"><div className="brand-mark"><Brain size={22}/></div><div><strong>NEXORA</strong><span>LIVING AI</span></div><button className="mobile-close" onClick={() => setMobileNav(false)} aria-label="Close navigation"><X size={18}/></button></div>
        <button className="new-chat" onClick={startNewChat}><Plus size={17}/> New conversation</button>
        <div className="nav-caption">WORKSPACE</div>
        <nav>{nav.map(item => { const Icon = item.icon; return <button key={item.id} className={page === item.id ? "nav-item active" : "nav-item"} onClick={() => { setPage(item.id); setMobileNav(false); }}><Icon size={18}/><span>{item.label}</span>{page === item.id && <ChevronRight size={15} className="nav-arrow"/>}</button>; })}</nav>
        <div className="sidebar-bottom"><div className="connection"><span className={health === "online" ? "status-dot good" : "status-dot bad"}/><span>{health === "online" ? "Core connected" : health === "checking" ? "Checking core…" : "Core offline"}</span></div><small>LOCAL-FIRST AI WORKSPACE</small></div>
      </aside>
      {mobileNav && <button className="scrim" onClick={() => setMobileNav(false)} aria-label="Close menu"/>}
      <main className="main-panel">
        <header className="topbar"><div className="topbar-title"><button className="menu-toggle" onClick={() => setMobileNav(true)} aria-label="Open navigation"><Menu size={20}/></button><div><span className="eyebrow">PERSONAL INTELLIGENCE</span><h1>{activeTitle}</h1></div></div><div className="top-actions"><span className={health === "online" ? "connection-pill online" : "connection-pill"}>{health === "online" ? <Wifi size={14}/> : <WifiOff size={14}/>} {health === "online" ? "Connected" : "Disconnected"}</span><button className="icon-button" onClick={() => void refresh()} title="Refresh status"><RefreshCw size={17}/></button></div></header>

        {notice && <div className="notice"><CircleHelp size={16}/><span>{notice}</span><button onClick={() => setNotice("")} aria-label="Dismiss"><X size={15}/></button></div>}

        {page === "chat" && <section className="chat-page">
          <div className="chat-context"><div><span className="context-label">ACTIVE SESSION</span><strong>{conversationId === "default" ? "Personal conversation" : "New conversation"}</strong></div><span className="local-tag"><LockKeyhole size={13}/> Local session</span></div>
          <div className="chat-scroll">
            {messages.length === 0 && <div className="welcome"><div className="welcome-orb"><Sparkles size={31}/></div><span className="eyebrow">YOUR PERSONAL AI</span><h2>Think freely. Build anything.</h2><p>Your private assistant workspace, running on infrastructure you control.</p><div className="suggestions"><button onClick={() => setDraft("What can you do in the current setup?")}>What can you do right now?</button><button onClick={() => setDraft("Help me plan my next project.")}>Help me plan a project</button><button onClick={() => setDraft("Explain how local AI models connect to this system.")}>Explain local AI setup</button></div></div>}
            {messages.map((message, index) => <article className={message.role === "user" ? "message user-message" : "message assistant-message"} key={index}><div className="avatar">{message.role === "user" ? "YOU" : <Brain size={16}/>}</div><div className="message-body"><div className="message-author">{message.role === "user" ? "You" : "NEXORA"}</div><p>{message.content}</p></div></article>)}
            {busy && <article className="message assistant-message"><div className="avatar"><Brain size={16}/></div><div className="message-body"><div className="message-author">NEXORA</div><p className="thinking"><span/><span/><span/> Thinking</p></div></article>}
          </div>
          <div className="composer-wrap"><div className="composer"><textarea value={draft} onChange={event => setDraft(event.target.value)} onKeyDown={event => { if (event.key === "Enter" && !event.shiftKey) { event.preventDefault(); void sendMessage(); } }} placeholder="Message your Living AI…" rows={1} maxLength={12000}/><button onClick={() => void sendMessage()} disabled={busy || !draft.trim()} aria-label="Send message"><Send size={18}/></button></div><div className="composer-hint"><span>Enter to send · Shift + Enter for new line</span><span>{draft.length}/12,000</span></div></div>
        </section>}

        {page === "intelligence" && <section className="content-page"><div className="page-intro"><div className="section-icon"><Brain size={22}/></div><div><h2>Native intelligence engine</h2><p>NEXORA-owned native C execution architecture and Hugging Face model lifecycle.</p></div></div><div className="metric-grid"><Metric icon={<Cpu/>} label="Runtime" value="NSEE native C"/><Metric icon={<Sparkles/>} label="Inference" value="Not integrated"/><Metric icon={<Server/>} label="Execution path" value="Fail-closed"/></div><div className="panel"><div className="panel-heading"><div><h3>Native Silicon Execution Engine</h3><p>Model graph, tensor memory, operator registry, scheduler and hardware backends are owned by NEXORA.</p></div><span className="tag warning">Development</span></div><Capability name="Portable C reference operators" state="Available"/><Capability name="Safetensors metadata and bounded reads" state="Available"/><Capability name="INT8 reference quantization and matmul" state="Available"/><Capability name="Hugging Face mini-model catalog" state="Available"/><Capability name="Transformer graph and tokenizer" state="Not implemented"/><Capability name="Verified NPU / DSP kernels" state="Not implemented"/><p className="callout"><ShieldCheck size={16}/> No llama.cpp or Qualcomm QNN inference runtime is used. Downloaded model weights are not executable until their native architecture adapters pass tests.</p></div><div className="panel"><div className="panel-heading"><div><h3>Model management</h3><p>Open AI operations → Native silicon to inspect the Hugging Face catalog, download approved models and review hardware detection.</p></div></div><button className="secondary-button" onClick={()=>setPage("operations")}><Cpu size={15}/> Open model manager</button></div></section>}
        {page === "memory" && <section className="content-page"><div className="page-intro"><div className="section-icon"><Heart size={22}/></div><div><h2>Conversation memory</h2><p>Browse conversations currently stored in the local SQLite database.</p></div></div><div className="panel"><div className="panel-heading"><div><h3>Stored conversations</h3><p>{conversations.length} conversation{conversations.length === 1 ? "" : "s"} indexed</p></div><button className="secondary-button" onClick={() => void refresh()}><RefreshCw size={15}/> Refresh</button></div>{conversations.length === 0 ? <Empty title="No saved conversations" detail="Start a conversation and it will appear here."/> : <div className="conversation-list">{conversations.map(item => <button className="conversation-row" key={item.conversation_id} onClick={() => void loadConversation(item.conversation_id)}><div className="conversation-icon"><MessageSquare size={17}/></div><div className="conversation-info"><b>{item.conversation_id === "default" ? "Personal conversation" : item.conversation_id}</b><span>{item.message_count} messages · Updated {formatDate(item.updated_at)}</span></div><ChevronRight size={17}/></button>)}</div>}</div><p className="callout"><Database size={16}/> This is conversation history, not yet semantic or autobiographical long-term memory. Vector search and memory controls are not implemented.</p></section>}

        {page === "health" && <section className="content-page"><div className="page-intro"><div className="section-icon"><Activity size={22}/></div><div><h2>System health</h2><p>Live checks from the React client to your local API.</p></div><button className="secondary-button intro-action" onClick={() => void refresh()}><RefreshCw size={15}/> Run checks</button></div><div className="health-card"><div className={health === "online" ? "health-symbol good" : "health-symbol bad"}>{health === "online" ? <Check size={25}/> : <Activity size={25}/>}</div><div><b>{health === "online" ? "Backend reachable" : health === "checking" ? "Checking backend" : "Backend unavailable"}</b><p>{health === "online" ? "The API health endpoint responded successfully." : "Check that the Linux service is running and the API URL is correct."}</p></div><span className={health === "online" ? "tag success" : "tag warning"}>{health}</span></div><div className="metric-grid"><Metric icon={<Server/>} label="Service" value={service}/><Metric icon={<Wifi/>} label="API base URL" value={getApiBase()}/><Metric icon={<HardDrive/>} label="Storage" value="SQLite (backend)"/></div><div className="panel"><h3>Available API routes</h3><Route method="GET" path="/api/health" desc="Backend health check"/><Route method="GET" path="/api/conversations" desc="List saved conversations"/><Route method="GET" path="/api/conversations/{id}" desc="Read conversation messages"/><Route method="POST" path="/api/chat" desc="Send a message and receive a response"/></div></section>}

        {page === "permissions" && <section className="content-page"><div className="page-intro"><div className="section-icon"><ShieldCheck size={22}/></div><div><h2>Privacy & permissions</h2><p>Understand what the current implementation can access.</p></div></div><div className="privacy-banner"><LockKeyhole size={22}/><div><b>Local-first by default</b><p>The backend is configured to bind to localhost. Keep it private until authentication and transport security are implemented.</p></div></div><div className="panel"><h3>Current access policy</h3><Capability name="Read and write chat history in local SQLite" state="Available"/><Capability name="Send prompts to configured model endpoint" state="Available"/><Capability name="Execute arbitrary operating-system commands" state="Blocked"/><Capability name="Access contacts, SMS or device files" state="Not connected"/><Capability name="Remote user accounts and roles" state="Not implemented"/><Capability name="Approval workflow for agent actions" state="Not implemented"/></div><div className="panel"><h3>Security recommendations</h3><ul className="plain-list"><li>Do not expose port 8000 to the public internet.</li><li>Use a trusted local network when connecting an Android device.</li><li>Do not put provider API keys in React environment variables or browser code.</li><li>Add backend authentication, audit logging and explicit approval gates before enabling remote agents.</li></ul></div></section>}

        {page === "operations" && <ControlCenter/>}
        {page === "settings" && <section className="content-page"><div className="page-intro"><div className="section-icon"><Settings size={22}/></div><div><h2>Workspace settings</h2><p>Configure how this browser connects to your Living AI backend.</p></div></div><div className="panel settings-panel"><label htmlFor="api-url">Backend API URL</label><input id="api-url" value={apiBase} onChange={event => setApiBaseState(event.target.value)} placeholder="http://127.0.0.1:8000"/><small>Default for a browser running on the same Linux machine. For Android or another device, use a reachable LAN address and configure backend CORS and binding securely.</small><button className="primary-button" onClick={() => void saveSettings()} disabled={saving || !apiBase.trim()}>{saving ? "Checking…" : "Save & test connection"}</button></div><div className="panel"><h3>About this workspace</h3><Capability name="Frontend" state="React + TypeScript + Vite"/><Capability name="Backend" state="FastAPI + Python"/><Capability name="Conversation storage" state="SQLite"/><Capability name="Authentication" state="Not implemented"/><a className="docs-link" href={`${getApiBase()}/docs`} target="_blank" rel="noreferrer">Open API documentation <ExternalLink size={14}/></a></div></section>}
        <footer className="app-footer"><span><ShieldCheck size={14}/> Private by design · Local-first</span><span> NEXORA LIVING AI</span></footer>
      </main>
    </div>
  );
}

function Metric({ icon, label, value }: { icon: React.ReactNode; label: string; value: string }) {
  return <div className="metric-card"><div className="metric-icon">{icon}</div><span>{label}</span><strong title={value}>{value}</strong></div>;
}
function Capability({ name, state }: { name: string; state: string }) {
  const ready = state === "Available";
  return <div className="capability"><span>{name}</span><span className={ready ? "tag success" : "tag neutral"}>{state}</span></div>;
}
function Empty({ title, detail }: { title: string; detail: string }) {
  return <div className="empty-state"><Database size={25}/><b>{title}</b><p>{detail}</p></div>;
}
function Route({ method, path, desc }: { method: string; path: string; desc: string }) {
  return <div className="route-row"><code className={method === "POST" ? "method post" : "method"}>{method}</code><code className="route-path">{path}</code><span>{desc}</span></div>;
}
function formatDate(value: string) {
  const date = new Date(value);
  return Number.isNaN(date.getTime()) ? value : date.toLocaleString();
}
