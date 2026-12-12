import { useCallback, useEffect, useState } from "react";
import { Activity, Bot, Check, ChevronRight, Cpu, Database, Download, GitBranch, Headphones, Laptop, Mic, Play, Plus, RefreshCw, ShieldCheck, Trash2, Volume2, X, HeartPulse, Puzzle, Plug, KeyRound } from "lucide-react";
import { api, type Agent, type AgentTask, type Approval, type MemoryItem, type Metrics, type ModelStatus, type Workflow } from "./api";

type Tab = "providers" | "living" | "agents" | "workflows" | "approvals" | "memory" | "models" | "pc" | "voice" | "monitor";
const tabs: { id: Tab; label: string; icon: typeof Bot }[] = [
  { id: "providers", label: "Providers & skills", icon: Puzzle },
  { id: "living", label: "Living system", icon: HeartPulse },
  { id: "agents", label: "AI Agents", icon: Bot }, { id: "workflows", label: "Workflows", icon: GitBranch },
  { id: "approvals", label: "Approvals", icon: ShieldCheck }, { id: "memory", label: "Knowledge memory", icon: Database }, { id: "models", label: "Native silicon", icon: Cpu }, { id: "pc", label: "PC control", icon: Laptop },
  { id: "voice", label: "Voice", icon: Headphones }, { id: "monitor", label: "Live monitor", icon: Activity },
];
export default function ControlCenter() {
  const [tab,setTab]=useState<Tab>("providers");
  return <section className="content-page">
    <div className="page-intro"><div className="section-icon"><GitBranch size={22}/></div><div><h2>AI operations center</h2><p>Agents, workflows, human approvals, voice and runtime monitoring.</p></div></div>
    <div className="control-tabs">{tabs.map(t=>{const Icon=t.icon;return <button key={t.id} className={tab===t.id?"control-tab active":"control-tab"} onClick={()=>setTab(t.id)}><Icon size={15}/>{t.label}</button>})}</div>
    {tab==="providers"&&<ProvidersTools/>}{tab==="living"&&<LivingSystem/>}{tab==="agents"&&<Agents/>}{tab==="workflows"&&<Workflows/>}{tab==="approvals"&&<Approvals/>}{tab==="memory"&&<KnowledgeMemory/>}{tab==="models"&&<Models/>}{tab==="pc"&&<PcControl/>}{tab==="voice"&&<Voice/>}{tab==="monitor"&&<Monitor/>}
  </section>;
}



function LivingSystem(){
 const [status,setStatus]=useState<import("./api").LivingStatus|null>(null);
 const [config,setConfig]=useState<import("./api").LivingConfig>({enabled:true,active_hours_per_day:22,maintenance_start:"02:00",timezone:"Asia/Karachi",poll_interval_seconds:5});
 const [tasks,setTasks]=useState<import("./api").LivingTask[]>([]);
 const [skills,setSkills]=useState<import("./api").LivingSkill[]>([]);
 const [skillName,setSkillName]=useState("Remember a project lesson");
 const [skillDescription,setSkillDescription]=useState("Save a user-provided lesson into long-term memory.");
 const [skillAction,setSkillAction]=useState("memory.save");
 const [skillValue,setSkillValue]=useState("A reusable lesson learned by NEXORA.");
 const [title,setTitle]=useState("Save project knowledge"),[instruction,setInstruction]=useState("Save this user-provided knowledge into long-term memory.");
 const [action,setAction]=useState("memory.save"),[value,setValue]=useState("NEXORA LIVING AI is a user-directed self-managing system.");
 const [requiresApproval,setRequiresApproval]=useState(false),[busy,setBusy]=useState(false),[error,setError]=useState(""),[notice,setNotice]=useState("");
 const load=useCallback(async()=>{try{const [s,c,t,k]=await Promise.all([api.livingStatus(),api.livingConfig(),api.livingTasks(),api.livingSkills()]);setStatus(s);setConfig(c);setTasks(t.items);setSkills(k.items);setError("")}catch(e){setError(err(e))}},[]);
 useEffect(()=>{void load();const timer=window.setInterval(()=>void load(),5000);return()=>window.clearInterval(timer)},[load]);
 async function saveConfig(){setBusy(true);setError("");try{await api.updateLivingConfig(config);setNotice("Operating schedule saved.");await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function enqueue(){setBusy(true);setError("");try{const parameters=action==="memory.save"?{content:value,kind:"lesson",tags:["user-command"]}:action==="memory.search"?{query:value,limit:10}:{};await api.enqueueLivingTask({title,instruction,action,parameters,requires_approval:requiresApproval});setNotice("Task added to the persistent queue.");await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function decide(id:number,decision:"approved"|"rejected"){setBusy(true);try{await api.decideLivingTask(id,decision);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function cancel(id:number){setBusy(true);try{await api.cancelLivingTask(id);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}

 async function createSkill(){setBusy(true);setError("");try{const parameters=skillAction==="memory.save"?{content:skillValue,kind:"lesson",tags:["learned-skill"]}:skillAction==="memory.search"?{query:skillValue,limit:10}:{};await api.createLivingSkill({name:skillName,description:skillDescription,steps:[{action:skillAction,parameters}]});setNotice("New skill saved as a draft. Test and approve it before activation.");await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function testSkill(id:number){setBusy(true);try{await api.testLivingSkill(id);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function decideSkill(id:number,decision:"approved"|"rejected"){setBusy(true);try{await api.decideLivingSkill(id,decision);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function activateSkill(id:number){setBusy(true);try{await api.activateLivingSkill(id);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function runSkill(id:number){setBusy(true);try{await api.runLivingSkill(id);setNotice("Skill steps added to the persistent task queue.");await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function retry(id:number){setBusy(true);try{await api.retryLivingTask(id);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 const counts=status?.queue;
 return <><Panel title="Living system runtime" subtitle="Persistent worker, local operating schedule, task queue and audit-backed lifecycle.">
 <div className="metric-grid"><Metric label="Operating state" value={status?.operating.state??"Checking"}/><Metric label="Active hours / day" value={String(status?.operating.active_hours_per_day??22)}/><Metric label="Last heartbeat" value={status?.worker.last_heartbeat?new Date(status.worker.last_heartbeat).toLocaleTimeString():"Not received"}/><Metric label="Last maintenance" value={status?.last_maintenance?`${status.last_maintenance.status} · ${status.last_maintenance.maintenance_day}`:"Not run yet"}/></div>
 <div className="capability"><span>Queued</span><b>{counts?.queued??0}</b></div><div className="capability"><span>Awaiting approval</span><b>{counts?.awaiting_approval??0}</b></div><div className="capability"><span>Completed</span><b>{counts?.completed??0}</b></div><div className="capability"><span>Failed</span><b>{counts?.failed??0}</b></div><div className="capability"><span>Interrupted (manual retry)</span><b>{counts?.interrupted??0}</b></div>
 <p className="muted-note">Worker heartbeat refreshes every five seconds. Queued tasks persist across service restarts. Maintenance pauses task execution but not the API.</p>
 <button className="secondary-button" onClick={()=>void load()}><RefreshCw size={15}/> Refresh runtime</button>
 </Panel>
 <Panel title="Operating schedule" subtitle="Default is 22 active hours and a 2-hour daily maintenance window. Change to 24 for continuous scheduling.">
 <label className="capability"><span>Enable worker</span><input type="checkbox" checked={config.enabled} onChange={e=>setConfig({...config,enabled:e.target.checked})}/></label>
 <Field label="Active hours per day"><input type="number" min="1" max="24" value={config.active_hours_per_day} onChange={e=>setConfig({...config,active_hours_per_day:Math.max(1,Math.min(24,Number(e.target.value)||1))})}/></Field>
 <Field label="Maintenance window start (local time)"><input type="time" value={config.maintenance_start} onChange={e=>setConfig({...config,maintenance_start:e.target.value})}/></Field>
 <Field label="Timezone (IANA)"><input value={config.timezone} onChange={e=>setConfig({...config,timezone:e.target.value})}/></Field>
 <Field label="Worker poll interval (seconds)"><input type="number" min="1" max="60" value={config.poll_interval_seconds} onChange={e=>setConfig({...config,poll_interval_seconds:Math.max(1,Math.min(60,Number(e.target.value)||1))})}/></Field>
 <button className="primary-button" disabled={busy} onClick={()=>void saveConfig()}><Check size={15}/> Save operating schedule</button>
 </Panel>
 <Panel title="Give the system a task" subtitle="The task must be explicitly submitted. Only the currently registered safe local actions can execute.">
 <Field label="Task title"><input value={title} onChange={e=>setTitle(e.target.value)} maxLength={160}/></Field>
 <Field label="Instruction"><textarea rows={2} value={instruction} onChange={e=>setInstruction(e.target.value)} maxLength={12000}/></Field>
 <Field label="Task action"><select value={action} onChange={e=>setAction(e.target.value)}><option value="memory.save">Save knowledge to memory</option><option value="memory.search">Search knowledge memory</option><option value="system.health">Check system health</option></select></Field>
 {action!=="system.health"&&<Field label={action==="memory.save"?"Knowledge to save":"Memory search query"}><textarea rows={3} value={value} onChange={e=>setValue(e.target.value)}/></Field>}
 <label className="capability"><span>Require approval before execution</span><input type="checkbox" checked={requiresApproval} onChange={e=>setRequiresApproval(e.target.checked)}/></label>
 <button className="primary-button" disabled={busy||!title.trim()||!instruction.trim()||(action!=="system.health"&&!value.trim())} onClick={()=>void enqueue()}><Plus size={15}/> Add task to queue</button>
 </Panel>
 <Panel title="Persistent task queue" subtitle="Tasks are retained in SQLite and resumed after restart.">
 {tasks.length?tasks.map(t=><div className="approval-row" key={t.id}><div><b>#{t.id} · {t.title}</b><p>{t.instruction}</p><small>{t.action} · {new Date(t.created_at).toLocaleString()}</small>{t.result!==undefined&&<pre>{JSON.stringify(t.result,null,2)}</pre>}{t.error&&<p className="error-text">{t.error}</p>}</div><span className={t.status==="completed"?"tag success":t.status==="failed"?"tag warning":"tag neutral"}>{t.status}</span>{t.status==="awaiting_approval"&&<div className="inline-actions"><button className="mini-button" disabled={busy} onClick={()=>void decide(t.id,"approved")}><Check size={14}/> Approve</button><button className="mini-button danger" disabled={busy} onClick={()=>void decide(t.id,"rejected")}><X size={14}/> Reject</button></div>}{["queued","awaiting_approval"].includes(t.status)&&<button className="mini-button danger" disabled={busy} onClick={()=>void cancel(t.id)}>Cancel</button>}{["failed","interrupted"].includes(t.status)&&<button className="mini-button" disabled={busy} onClick={()=>void retry(t.id)}><RefreshCw size={14}/> Retry</button>}</div>):<EmptyText>No tasks submitted yet.</EmptyText>}
 </Panel>

 <Panel title="Self-growth: build a reusable skill" subtitle="NEXORA can store new declarative skills, test their steps, and activate them only after your approval. Skills can compose safe built-in actions; they cannot install code or expand System 1 permissions.">
 <Field label="Skill name"><input value={skillName} onChange={e=>setSkillName(e.target.value)} maxLength={100}/></Field>
 <Field label="What should this skill do?"><textarea rows={2} value={skillDescription} onChange={e=>setSkillDescription(e.target.value)} maxLength={1000}/></Field>
 <Field label="Skill step"><select value={skillAction} onChange={e=>setSkillAction(e.target.value)}><option value="memory.save">Save knowledge</option><option value="memory.search">Search knowledge</option><option value="system.health">Check system health</option></select></Field>
 {skillAction!=="system.health"&&<Field label={skillAction==="memory.save"?"Knowledge content":"Search query"}><textarea rows={2} value={skillValue} onChange={e=>setSkillValue(e.target.value)}/></Field>}
 <button className="primary-button" disabled={busy||!skillName.trim()||!skillDescription.trim()||(skillAction!=="system.health"&&!skillValue.trim())} onClick={()=>void createSkill()}><Plus size={15}/> Create skill draft</button>
 {skills.length?skills.map(skill=><div className="approval-row" key={skill.id}><div><b>{skill.name} · v{skill.version}</b><p>{skill.description}</p><small>{skill.definition.length} safe steps · {skill.test_report?.passed?"Static validation passed":"Not tested"}</small>{skill.test_report?.errors?.map((e,i)=><p className="error-text" key={i}>{e}</p>)}</div><span className={skill.status==="active"?"tag success":skill.status==="rejected"?"tag warning":"tag neutral"}>{skill.status}</span><div className="inline-actions">{skill.status==="draft"&&<button className="mini-button" disabled={busy} onClick={()=>void testSkill(skill.id)}>Test</button>}{skill.status==="tested"&&<><button className="mini-button" disabled={busy} onClick={()=>void decideSkill(skill.id,"approved")}>Approve</button><button className="mini-button danger" disabled={busy} onClick={()=>void decideSkill(skill.id,"rejected")}>Reject</button></>}{skill.status==="approved"&&<button className="mini-button" disabled={busy} onClick={()=>void activateSkill(skill.id)}>Activate</button>}{skill.status==="active"&&<button className="mini-button" disabled={busy} onClick={()=>void runSkill(skill.id)}><Play size={14}/> Run skill</button>}</div></div>):<EmptyText>No reusable skills created yet.</EmptyText>}
 </Panel>

 {notice&&<p className="muted-note">{notice}</p>}{error&&<ErrorText>{error}</ErrorText>}
 <p className="muted-note">Current action registry: system.health, memory.search and memory.save. General AI reasoning, arbitrary code, browser automation and hardware-specific model execution are not yet connected to this worker.</p>
 </>;
}


function ProvidersTools(){
 const [providers,setProviders]=useState<import("./api").ProviderItem[]>([]);
 const [selected,setSelected]=useState("none");
 const [tools,setTools]=useState<import("./api").CapabilityTool[]>([]);
 const [skills,setSkills]=useState<import("./api").CapabilitySkill[]>([]);
 const [prompt,setPrompt]=useState("Review my current project and suggest the next useful task.");
 const [result,setResult]=useState("");
 const [error,setError]=useState("");
 const [busy,setBusy]=useState("");
 const load=useCallback(async()=>{try{const [p,t,s]=await Promise.all([api.providers(),api.capabilityTools(),api.capabilitySkills()]);setProviders(p.items);setSelected(p.selected_provider);setTools(t.items);setSkills(s.items);setError("")}catch(e){setError(err(e))}},[]);
 useEffect(()=>{void load()},[load]);
 async function choose(id:string){setBusy("provider");setError("");try{await api.selectProvider(id);await load()}catch(e){setError(err(e))}finally{setBusy("")}}
 async function test(){setBusy("test");setError("");setResult("");try{const r=await api.testProvider() as {provider:string;model:string;response:string};setResult(r.provider+" · "+r.model+"\n"+r.response)}catch(e){setError(err(e))}finally{setBusy("")}}
 async function installTool(id:string,enabled:boolean){setBusy(id);setError("");try{await api.installTool(id,enabled);await load()}catch(e){setError(err(e))}finally{setBusy("")}}
 async function uninstallTool(id:string){setBusy(id);setError("");try{await api.uninstallTool(id);await load()}catch(e){setError(err(e))}finally{setBusy("")}}
 async function installSkill(id:string,enabled:boolean){setBusy(id);setError("");try{await api.installSkill(id,enabled);await load()}catch(e){setError(err(e))}finally{setBusy("")}}
 async function uninstallSkill(id:string){setBusy(id);setError("");try{await api.uninstallSkill(id);await load()}catch(e){setError(err(e))}finally{setBusy("")}}
 async function runSkill(id:string){setBusy(id);setError("");setResult("");try{const r=await api.runCapabilitySkill(id,prompt) as {status:string;model:string;result:string};setResult(r.status+" · "+r.model+"\n"+r.result)}catch(e){setError(err(e))}finally{setBusy("")}}
 const statusClass=(s:string)=>s==="configured"||s==="detected"?"tag success":s==="needs-credentials"?"tag warning":"tag neutral";
 return <>
 <Panel title="AI provider manager" subtitle="Choose the intelligence provider. Credentials remain in backend/.env and never pass through this dashboard.">
 <div className="model-catalog">{providers.map(p=><div className="model-card" key={p.id}>
  <div className="model-card-head"><div><b>{p.name}</b><small>{p.api} · {p.model||"model not configured"}</small></div><span className={statusClass(p.state)}>{p.state}</span></div>
  <p>{p.note}</p>
  <div className="model-meta">{p.capabilities.map(cap=><span key={cap}>{cap}</span>)}</div>
  <div className="model-card-foot"><small>{p.integrated_capabilities.length} integrated · {p.pending_capabilities.length} pending</small>
   <button className={p.selected?"mini-button":"secondary-button"} disabled={busy==="provider"||p.selected||!["openai","anthropic","gemini"].includes(p.id)} onClick={()=>void choose(p.id)}>{p.selected?"Selected":["openai","anthropic","gemini"].includes(p.id)?"Select provider":"Runtime pending"}</button>
  </div>
  {p.credential_env&&<small>Credential variable: <code>{p.credential_env}</code></small>}
 </div>)}</div>
 <div className="inline-actions"><button className="primary-button" disabled={busy==="test"||selected==="none"} onClick={()=>void test()}><Plug size={15}/>{busy==="test"?"Testing…":"Test selected provider"}</button><button className="secondary-button" onClick={()=>void load()}><RefreshCw size={14}/> Refresh</button></div>
 {result&&<pre className="result-output">{result}</pre>}
 <p className="muted-note"><KeyRound size={13}/> Set keys in <code>backend/.env</code>: <code>OPENAI_API_KEY</code>, <code>ANTHROPIC_API_KEY</code> or <code>GEMINI_API_KEY</code>. Set optional model names with <code>OPENAI_MODEL</code>, <code>ANTHROPIC_MODEL</code> or <code>GEMINI_MODEL</code>, then restart the backend. Never paste keys into chat or GitHub.</p>
 </Panel>
 <Panel title="Installable tools" subtitle="Only tested built-in tools can be installed and executed. Other platform tools remain visible but disabled until their runtime adapters exist.">
 {tools.map(t=><div className="approval-row" key={t.id}><div><b>{t.name}</b><p>{t.description}</p><small>{t.id} · {t.risk}</small></div><span className={t.installed&&t.enabled?"tag success":t.installable?"tag neutral":"tag warning"}>{!t.installable?"Runtime pending":t.installed?(t.enabled?"Installed":"Disabled"):"Not installed"}</span><div className="inline-actions">{t.installable&&(!t.installed||!t.enabled)&&<button className="mini-button" disabled={!!busy} onClick={()=>void installTool(t.id,true)}>{t.installed?"Enable":"Install"}</button>}{t.installable&&t.installed&&t.enabled&&<button className="mini-button" disabled={!!busy} onClick={()=>void installTool(t.id,false)}>Disable</button>}{t.installable&&t.installed&&<button className="mini-button danger" disabled={!!busy} onClick={()=>void uninstallTool(t.id)}>Uninstall</button>}</div></div>)}
 </Panel>
 <Panel title="Skills library" subtitle="Install reusable skill packs. Skills can only use the safe tools listed in their manifest.">
 <Field label="Task for the selected skill"><textarea rows={3} value={prompt} onChange={e=>setPrompt(e.target.value)}/></Field>
 {skills.map(s=><div className="approval-row" key={s.id}><div><b>{s.name}</b><p>{s.description}</p><small>{s.tools.join(" · ")}</small></div><span className={s.installed&&s.enabled?"tag success":"tag neutral"}>{s.installed?(s.enabled?"Installed":"Disabled"):"Available"}</span><div className="inline-actions">{!s.installed&&<button className="mini-button" disabled={!!busy} onClick={()=>void installSkill(s.id,true)}>Install</button>}{s.installed&&!s.enabled&&<button className="mini-button" disabled={!!busy} onClick={()=>void installSkill(s.id,true)}>Enable</button>}{s.installed&&s.enabled&&<button className="mini-button" disabled={!!busy||!prompt.trim()} onClick={()=>void runSkill(s.id)}><Play size={14}/> Run</button>}{s.installed&&<button className="mini-button danger" disabled={!!busy} onClick={()=>void uninstallSkill(s.id)}>Uninstall</button>}</div></div>)}
 {result&&<pre className="result-output">{result}</pre>}
 </Panel>
 {error&&<ErrorText>{error}</ErrorText>}
 <p className="muted-note">Hermes is an optional separate agent runtime; its complete browser, terminal, messaging, plugin and subagent toolsets are not automatically installed by NEXORA. Gemma models require a verified local NSEE loader. These capabilities are not falsely marked as active.</p>
 </>;
}

function PcControl(){
 const [base,setBase]=useState("http://127.0.0.1:8765"),[token,setToken]=useState(""),[data,setData]=useState<Record<string,unknown>|null>(null),[processes,setProcesses]=useState<Record<string,unknown>[]>([]),[app,setApp]=useState(""),[error,setError]=useState(""),[busy,setBusy]=useState(false);
 async function call(path:string,init:RequestInit={}){const response=await fetch(base.replace(/\/+$/,"")+path,{...init,headers:{"Content-Type":"application/json","Authorization":`Bearer ${token}`,...init.headers}});const body=await response.json().catch(()=>({}));if(!response.ok)throw new Error(typeof body.detail==="string"?body.detail:`PC agent error ${response.status}`);return body}
 async function refresh(){setBusy(true);setError("");try{const [sys,procs]=await Promise.all([call("/system"),call("/processes?limit=30")]);setData(sys);setProcesses((procs as {items:Record<string,unknown>[]}).items)}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function launch(){setError("");try{await call("/apps/launch",{method:"POST",body:JSON.stringify({app})});setError("Launch request sent to the allow-listed PC agent.")}catch(e){setError(err(e))}}
 const mem=data?.memory as {total:number;available:number;percent:number}|undefined,disk=data?.home_disk as {total:number;free:number}|undefined;
 return <><Panel title="Paired PC agent" subtitle="Connect to the separately installed Windows/Linux companion. Token stays in this page session and is not saved."><Field label="Agent URL"><input value={base} onChange={e=>setBase(e.target.value)}/></Field><Field label="Bearer token"><input type="password" autoComplete="off" value={token} onChange={e=>setToken(e.target.value)} placeholder="Paste local PC agent token"/></Field><button className="primary-button" disabled={busy||!token.trim()} onClick={()=>void refresh()}><RefreshCw size={15}/> {busy?"Connecting…":"Connect and read status"}</button>{data&&<><div className="metric-grid"><Metric label="CPU" value={String(data.cpu_percent)+"%"}/><Metric label="RAM used" value={mem?mem.percent+"%":"N/A"}/><Metric label="Disk free" value={disk?(disk.free/1024**3).toFixed(1)+" GB":"N/A"}/></div><div className="capability"><span>Host</span><b>{String(data.hostname)} · {String(data.platform)}</b></div><div className="capability"><span>CPU cores</span><b>{String(data.cpu_count)}</b></div><Field label="Launch configured application (friendly name)"><input value={app} onChange={e=>setApp(e.target.value)} placeholder="e.g. notepad"/></Field><button className="secondary-button" disabled={!app.trim()} onClick={()=>void launch()}><Play size={14}/> Launch allow-listed app</button><h4>Top processes by memory</h4>{processes.map((p,i)=><div className="capability" key={String(p.pid??i)}><span>{String(p.name)} · PID {String(p.pid)}</span><b>{(Number(p.memory_bytes||0)/1024**2).toFixed(0)} MB</b></div>)}</>}{error&&<ErrorText>{error}</ErrorText>}</Panel><p className="muted-note">The PC agent has no arbitrary shell, PowerShell, registry, admin or destructive file operations. Keep it on localhost. Do not expose it over a network.</p></>;
}

function KnowledgeMemory(){
 const [items,setItems]=useState<MemoryItem[]>([]),[content,setContent]=useState(""),[kind,setKind]=useState("note"),[query,setQuery]=useState(""),[error,setError]=useState("");
 const load=useCallback(async(q=query)=>{try{setItems((await api.memories(q)).items);setError("")}catch(e){setError(err(e))}},[query]);
 useEffect(()=>{void load("")},[]);
 async function save(){try{await api.addMemory(content,kind);setContent("");await load("")}catch(e){setError(err(e))}}
 async function remove(id:number){try{await api.deleteMemory(id);await load("")}catch(e){setError(err(e))}}
 return <Panel title="Persistent knowledge notes" subtitle="Explicitly saved notes in local SQLite. Search and delete are supported; automatic extraction is not enabled."><div className="memory-search"><input value={query} onChange={e=>setQuery(e.target.value)} onKeyDown={e=>{if(e.key==="Enter")void load(query)}} placeholder="Search saved memories…"/><button className="secondary-button" onClick={()=>void load(query)}><RefreshCw size={14}/> Search</button></div><Field label="Memory type"><select value={kind} onChange={e=>setKind(e.target.value)}><option value="note">Note</option><option value="preference">Preference</option><option value="project">Project</option><option value="fact">Fact</option></select></Field><Field label="Memory content"><textarea rows={3} value={content} onChange={e=>setContent(e.target.value)} placeholder="Save a useful fact or project note…"/></Field><button className="primary-button" disabled={!content.trim()} onClick={()=>void save()}><Plus size={15}/> Save memory</button>{items.length?items.map(m=><div className="memory-item" key={m.id}><div><span className="tag neutral">{m.kind}</span><p>{m.content}</p><small>{m.created_at}</small></div><button className="mini-button danger" onClick={()=>void remove(m.id)} aria-label="Delete memory"><Trash2 size={14}/></button></div>):<EmptyText>No saved notes found.</EmptyText>}{error&&<ErrorText>{error}</ErrorText>}</Panel>;
}

function Agents(){
 const [items,setItems]=useState<Agent[]>([]),[tasks,setTasks]=useState<AgentTask[]>([]),[name,setName]=useState("Research assistant"),[instructions,setInstructions]=useState("Research, analyze and summarize. Never claim to perform external actions."),[prompt,setPrompt]=useState("Summarize the current project status."),[selected,setSelected]=useState<number|undefined>(),[busy,setBusy]=useState(false),[error,setError]=useState("");
 const load=useCallback(async()=>{try{const [a,t]=await Promise.all([api.agents(),api.tasks()]);setItems(a.items);setTasks(t.items);if(!selected&&a.items[0])setSelected(a.items[0].id)}catch(e){setError(err(e))}},[selected]);
 useEffect(()=>{void load()},[load]);
 async function create(){setBusy(true);setError("");try{await api.addAgent(name,instructions);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 async function run(){if(!selected)return;setBusy(true);setError("");try{await api.runAgent(selected,prompt);await load()}catch(e){setError(err(e))}finally{setBusy(false)}}
 return <><Panel title="Specialist agents" subtitle="Agents produce model-generated work; no external tools or shell commands are granted."><div className="form-grid"><Field label="Agent name"><input value={name} onChange={e=>setName(e.target.value)}/></Field><Field label="Instructions"><textarea value={instructions} onChange={e=>setInstructions(e.target.value)} rows={3}/></Field><button className="primary-button" disabled={busy||!name.trim()||!instructions.trim()} onClick={()=>void create()}><Plus size={15}/> Create agent</button></div>{items.length===0?<EmptyText>No agents created yet.</EmptyText>:<div className="entity-list">{items.map(a=><button key={a.id} className={selected===a.id?"entity-row selected":"entity-row"} onClick={()=>setSelected(a.id)}><Bot size={17}/><span><b>{a.name}</b><small>{a.instructions}</small></span><ChevronRight size={15}/></button>)}</div>}<Field label="Task prompt"><textarea value={prompt} onChange={e=>setPrompt(e.target.value)} rows={3}/></Field><button className="secondary-button" disabled={busy||!selected||!prompt.trim()} onClick={()=>void run()}><Play size={15}/> Run selected agent</button></Panel><Panel title="Task history" subtitle="Recent agent task executions.">{tasks.length?tasks.map(t=><div className="result-row" key={t.id}><div><b>{t.agent_name} · {t.status}</b><p>{t.prompt}</p>{t.result&&<pre>{t.result}</pre>}</div></div>):<EmptyText>No agent tasks yet.</EmptyText>}</Panel>{error&&<ErrorText>{error}</ErrorText>}</>;
}
function Workflows(){
 const [items,setItems]=useState<Workflow[]>([]),[name,setName]=useState("Daily system check"),[description,setDescription]=useState("Check local system and saved memory."),[busy,setBusy]=useState(false),[result,setResult]=useState("");
 const load=useCallback(async()=>{try{setItems((await api.workflows()).items)}catch(e){setResult(err(e))}},[]);
 useEffect(()=>{void load()},[load]);
 async function create(){setBusy(true);try{await api.addWorkflow(name,description,[{action:"system.health"},{action:"memory.search",query:"project"}]);await load()}catch(e){setResult(err(e))}finally{setBusy(false)}}
 async function run(id:number){setBusy(true);try{setResult(JSON.stringify(await api.runWorkflow(id),null,2))}catch(e){setResult(err(e))}finally{setBusy(false)}}
 async function remove(id:number){try{await api.deleteWorkflow(id);await load()}catch(e){setResult(err(e))}}
 return <><Panel title="Workflow builder" subtitle="Create deterministic workflows from supported safe actions."><Field label="Workflow name"><input value={name} onChange={e=>setName(e.target.value)}/></Field><Field label="Description"><input value={description} onChange={e=>setDescription(e.target.value)}/></Field><div className="workflow-step"><span>01</span><div><b>System health check</b><small>system.health</small></div><span className="tag success">Available</span></div><div className="workflow-step"><span>02</span><div><b>Search saved memory</b><small>memory.search · query: project</small></div><span className="tag success">Available</span></div><p className="muted-note">Model response is another supported action. Arbitrary shell, browser, file and network actions are not enabled.</p><button className="primary-button" disabled={busy||!name.trim()} onClick={()=>void create()}><Plus size={15}/> Save workflow</button></Panel><Panel title="Saved workflows">{items.length?items.map(w=><div className="entity-row" key={w.id}><GitBranch size={17}/><span><b>{w.name}</b><small>{w.description} · {w.steps.length} steps</small></span><button className="mini-button" disabled={busy} onClick={()=>void run(w.id)}><Play size={14}/> Run</button><button className="mini-button danger" onClick={()=>void remove(w.id)} aria-label="Delete workflow"><Trash2 size={14}/></button></div>):<EmptyText>No workflows saved.</EmptyText>}{result&&<pre className="result-output">{result}</pre>}</Panel></>;
}
function Approvals(){
 const [items,setItems]=useState<Approval[]>([]),[title,setTitle]=useState("Review proposed action"),[details,setDetails]=useState("Describe the action, its impact and why it is needed."),[error,setError]=useState("");
 const load=useCallback(async()=>{try{setItems((await api.approvals()).items)}catch(e){setError(err(e))}},[]);
 useEffect(()=>{void load()},[load]);
 async function create(){try{await api.addApproval(title,details);await load()}catch(e){setError(err(e))}}
 async function decide(id:number,decision:"approved"|"rejected"){try{await api.decideApproval(id,decision);await load()}catch(e){setError(err(e))}}
 return <><Panel title="Human approval queue" subtitle="Approval decisions are recorded. They do not execute commands or external actions."><Field label="Request title"><input value={title} onChange={e=>setTitle(e.target.value)}/></Field><Field label="Details"><textarea rows={3} value={details} onChange={e=>setDetails(e.target.value)}/></Field><button className="primary-button" onClick={()=>void create()}><Plus size={15}/> Add approval request</button></Panel><Panel title="Pending and historical decisions">{items.length?items.map(a=><div className="approval-row" key={a.id}><div><b>{a.title}</b><p>{a.details}</p><small>{a.created_at}</small></div><span className={a.status==="approved"?"tag success":a.status==="rejected"?"tag warning":"tag neutral"}>{a.status}</span>{a.status==="pending"&&<div className="inline-actions"><button className="mini-button" onClick={()=>void decide(a.id,"approved")}><Check size={14}/> Approve</button><button className="mini-button danger" onClick={()=>void decide(a.id,"rejected")}><X size={14}/> Reject</button></div>}</div>):<EmptyText>Approval queue is empty.</EmptyText>}</Panel>{error&&<ErrorText>{error}</ErrorText>}</>;
}
function Models(){
 const [model,setModel]=useState<ModelStatus|null>(null),[hardware,setHardware]=useState<Awaited<ReturnType<typeof api.hardware>>|null>(null),[error,setError]=useState(""),[busy,setBusy]=useState<string|null>(null);
 const load=useCallback(async()=>{try{const [m,h]=await Promise.all([api.model(),api.hardware()]);setModel(m);setHardware(h);setError("")}catch(e){setError(err(e))}},[]);
 useEffect(()=>{void load()},[load]);
 async function download(id:string){setBusy(id);setError("");try{await api.downloadModel(id);await load()}catch(e){setError(err(e))}finally{setBusy(null)}}
 return <><Panel title="Hugging Face mini models" subtitle="Curated small models for chat, coding, vision, speech and memory search. Download is explicit; NSEE execution is not yet enabled.">
 {model&&<><div className="capability"><span>Inference runtime</span><b>{model.runtime}</b></div><div className="capability"><span>Execution status</span><span className="tag warning">{model.inference_status||"not-integrated"}</span></div><p className="muted-note">{model.note}</p></>}
 <div className="model-catalog">{model?.catalog?.map(m=><div className="model-card" key={m.id}>
 <div className="model-card-head"><div><b>{m.name}</b><small>{m.repo_id}</small></div><span className="tag neutral">{m.parameters}</span></div>
 <div className="model-meta"><span>{m.task}</span><span>{m.architecture}</span><span>{m.license}</span>{m.context&&<span>{m.context} context</span>}</div>{m.modalities&&<small>Modalities: {m.modalities.join(", ")}</small>}
 <p>{m.description}</p><small>Languages: {m.languages.join(", ")}</small>{m.hardware_note&&<p className="muted-note">{m.hardware_note}</p>}
 <div className="model-card-foot"><span className={m.download.status==="downloaded-not-executable"?"tag success":m.download.status==="failed"?"tag warning":"tag neutral"}>{m.download.status||"not-downloaded"}</span>
 {m.download_allowed?<button className="mini-button" disabled={busy===m.id||m.download.status==="downloading"||m.download.status==="downloaded-not-executable"} onClick={()=>void download(m.id)}><Download size={14}/>{busy===m.id?"Queueing…":m.download.status==="downloaded-not-executable"?"Downloaded":m.download.status==="downloading"?"Downloading":"Download"}</button>:<span className="tag warning">{m.gated?"Gated access":"License review"}</span>}
 </div>
 {m.download.error&&<small className="error-text">{m.download.error}</small>}
 <div className="model-links"><a href={`https://huggingface.co/${m.repo_id}`} target="_blank" rel="noreferrer">Hugging Face model card</a></div>
 </div>)}</div>
 <button className="secondary-button" onClick={()=>void load()}><RefreshCw size={15}/> Refresh model/download status</button>
 </Panel>
 <Panel title="Hardware inventory" subtitle="Host CPU and accelerator discovery. Detection is not proof of programmable access.">
 {hardware?<><div className="capability"><span>Host</span><b>{hardware.host.system} · {hardware.host.machine}</b></div><div className="capability"><span>Processor</span><b>{hardware.host.processor||"Unknown"}</b></div><div className="capability"><span>Logical CPU cores</span><b>{hardware.cpu.logical_cores}</b></div><div className="capability"><span>CPU features</span><b>{hardware.cpu.features.join(", ")||"Not exposed"}</b></div><h4>Accelerator inventory</h4>{hardware.accelerators.map(a=><div className="capability" key={a.name}><span><b>{a.name}</b><small>{a.note}</small></span><span className={a.verified?"tag success":"tag warning"}>{a.verified?"Verified":a.state}</span></div>)}<p className="muted-note">{hardware.honesty}</p></>:<EmptyText>Reading host hardware…</EmptyText>}
 <button className="secondary-button" onClick={()=>void load()}><RefreshCw size={15}/> Refresh hardware inventory</button>
 {error&&<ErrorText>{error}</ErrorText>}
 </Panel><Panel title="NSEE execution readiness"><div className="capability"><span>Portable C reference kernels</span><span className="tag success">Source + CI tests</span></div><div className="capability"><span>Qwen2 / Qwen3 loaders</span><span className="tag warning">Not implemented</span></div><div className="capability"><span>Whisper / BERT / vision loaders</span><span className="tag warning">Not implemented</span></div><div className="capability"><span>Hexagon v81 / HVX / HMX</span><span className="tag warning">Hardware bring-up pending</span></div><p className="muted-note">Downloaded model weights are staged locally but cannot yet generate tokens. No llama.cpp or Qualcomm QNN inference path is enabled.</p></Panel></>;
}
function Voice(){
 const [supported,setSupported]=useState(false),[listening,setListening]=useState(false),[spoken,setSpoken]=useState(""),[transcript,setTranscript]=useState("");
 useEffect(()=>{setSupported("speechSynthesis" in window && ("SpeechRecognition" in window || "webkitSpeechRecognition" in window))},[]);
 function speak(){if(!spoken.trim())return;const utterance=new SpeechSynthesisUtterance(spoken);utterance.lang="en-US";window.speechSynthesis.cancel();window.speechSynthesis.speak(utterance)}
 function listen(){type Recognition={lang:string;interimResults:boolean;onresult:((event:{results:ArrayLike<ArrayLike<{transcript:string}>>})=>void)|null;onend:(()=>void)|null;onerror:(()=>void)|null;start:()=>void;stop:()=>void};type SpeechWindow=Window&{SpeechRecognition?:new()=>Recognition;webkitSpeechRecognition?:new()=>Recognition};const W=window as SpeechWindow;const C=W.SpeechRecognition||W.webkitSpeechRecognition;if(!C)return;const rec=new C();rec.lang="en-US";rec.interimResults=false;rec.onresult=e=>{setTranscript(Array.from(e.results).map(r=>r[0].transcript).join(" "));setListening(false)};rec.onend=()=>setListening(false);rec.onerror=()=>setListening(false);setListening(true);rec.start()}
 return <Panel title="Browser voice interface" subtitle="Uses built-in browser speech recognition and speech synthesis. No audio is uploaded by this UI."><div className="voice-status"><Headphones size={28}/><div><b>{supported?"Browser speech APIs available":"Speech recognition not detected"}</b><small>Availability depends on browser and operating system.</small></div></div><Field label="Text to speak"><textarea rows={4} value={spoken} onChange={e=>setSpoken(e.target.value)} placeholder="Type something for the assistant voice…"/></Field><button className="primary-button" onClick={speak} disabled={!spoken.trim()}><Volume2 size={15}/> Speak text</button><div className="divider-line"/><button className="secondary-button" onClick={listen} disabled={!supported||listening}><Mic size={15}/>{listening?"Listening…":"Start voice input"}</button>{transcript&&<div className="transcript"><b>Recognized text</b><p>{transcript}</p></div>}<p className="muted-note">This is browser-native voice I/O, not always-on wake-word detection or offline STT/TTS model integration.</p></Panel>;
}
function Monitor(){
 const [data,setData]=useState<Metrics|null>(null),[error,setError]=useState("");
 const load=useCallback(async()=>{try{setData(await api.metrics());setError("")}catch(e){setError(err(e))}},[]);
 useEffect(()=>{void load();const timer=window.setInterval(()=>void load(),5000);return()=>window.clearInterval(timer)},[load]);
 return <><div className="panel-heading"><div><h3>Runtime telemetry</h3><p>Refreshes every five seconds from the Linux backend.</p></div><button className="secondary-button" onClick={()=>void load()}><RefreshCw size={14}/> Refresh</button></div>{data?<><div className="metric-grid"><Metric label="Disk free" value={`${data.disk.free_gb} GB`}/><Metric label="Disk used" value={`${data.disk.used_gb} GB`}/><Metric label="GPU" value={data.gpu}/></div><Panel title="Host information"><div className="capability"><span>Platform</span><b>{data.platform}</b></div><div className="capability"><span>Python runtime</span><b>{data.python}</b></div><div className="capability"><span>Memory total</span><b>{data.memory?data.memory.total_mb+" MB":"Not available"}</b></div><div className="capability"><span>Memory available</span><b>{data.memory?data.memory.available_mb+" MB":"Not available"}</b></div><div className="capability"><span>Uptime since process start</span><b>{Math.floor(data.uptime_seconds/3600)}h {Math.floor(data.uptime_seconds%3600/60)}m</b></div></Panel></>:<EmptyText>Waiting for telemetry…</EmptyText>}{error&&<ErrorText>{error}</ErrorText>}<p className="muted-note">GPU/NPU utilization and per-process metrics require platform-specific telemetry agents; they are not fabricated here.</p></>;
}
function Panel({title,subtitle,children}:{title:string;subtitle?:string;children:React.ReactNode}){return <div className="panel"><div className="panel-heading"><div><h3>{title}</h3>{subtitle&&<p>{subtitle}</p>}</div></div>{children}</div>}
function Field({label,children}:{label:string;children:React.ReactNode}){return <label className="field-label">{label}{children}</label>}
function EmptyText({children}:{children:React.ReactNode}){return <p className="muted-note">{children}</p>}
function ErrorText({children}:{children:React.ReactNode}){return <p className="error-text">{children}</p>}
function Metric({label,value}:{label:string;value:string}){return <div className="metric-card"><span>{label}</span><strong>{value}</strong></div>}
function err(e:unknown){return e instanceof Error?e.message:"Unexpected error"}
