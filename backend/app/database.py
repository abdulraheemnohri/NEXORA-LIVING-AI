import sqlite3
from pathlib import Path
from .config import settings
def connect():
    path=Path(settings.database_path)
    if not path.is_absolute(): path=(Path(__file__).resolve().parents[2]/path).resolve()
    path.parent.mkdir(parents=True,exist_ok=True)
    db=sqlite3.connect(path); db.row_factory=sqlite3.Row; return db
def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS messages(id INTEGER PRIMARY KEY AUTOINCREMENT,conversation_id TEXT NOT NULL,role TEXT NOT NULL CHECK(role IN ('user','assistant')),content TEXT NOT NULL,created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id,id)")
        db.execute("""CREATE TABLE IF NOT EXISTS memories(id INTEGER PRIMARY KEY AUTOINCREMENT,kind TEXT NOT NULL,content TEXT NOT NULL,tags TEXT NOT NULL DEFAULT '[]',created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS agents(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,instructions TEXT NOT NULL,enabled INTEGER NOT NULL DEFAULT 1,created_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS agent_tasks(id INTEGER PRIMARY KEY AUTOINCREMENT,agent_id INTEGER NOT NULL,prompt TEXT NOT NULL,status TEXT NOT NULL,result TEXT,model TEXT,created_at TEXT NOT NULL,FOREIGN KEY(agent_id) REFERENCES agents(id))""")
        db.execute("""CREATE TABLE IF NOT EXISTS workflows(id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,description TEXT NOT NULL,steps TEXT NOT NULL,enabled INTEGER NOT NULL DEFAULT 1,created_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS workflow_runs(id INTEGER PRIMARY KEY AUTOINCREMENT,workflow_id INTEGER NOT NULL,status TEXT NOT NULL,result TEXT NOT NULL,created_at TEXT NOT NULL,FOREIGN KEY(workflow_id) REFERENCES workflows(id))""")
        db.execute("""CREATE TABLE IF NOT EXISTS approvals(id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,details TEXT NOT NULL,status TEXT NOT NULL,created_at TEXT NOT NULL,decided_at TEXT)""")

        db.execute("""CREATE TABLE IF NOT EXISTS living_config(key TEXT PRIMARY KEY,value TEXT NOT NULL,updated_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS living_tasks(
            id INTEGER PRIMARY KEY AUTOINCREMENT,title TEXT NOT NULL,instruction TEXT NOT NULL,
            action TEXT NOT NULL,parameters TEXT NOT NULL,status TEXT NOT NULL,
            result TEXT,error TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL,
            started_at TEXT,finished_at TEXT)""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_living_tasks_status ON living_tasks(status,id)")
        db.execute("""CREATE TABLE IF NOT EXISTS living_runtime(
            id INTEGER PRIMARY KEY CHECK(id=1),last_heartbeat TEXT NOT NULL,state TEXT NOT NULL,updated_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS living_audit(
            id INTEGER PRIMARY KEY AUTOINCREMENT,event TEXT NOT NULL,task_id INTEGER,detail TEXT NOT NULL,created_at TEXT NOT NULL)""")

        db.execute("""CREATE TABLE IF NOT EXISTS living_skills(
            id INTEGER PRIMARY KEY AUTOINCREMENT,name TEXT NOT NULL,description TEXT NOT NULL,
            definition TEXT NOT NULL,status TEXT NOT NULL DEFAULT 'draft',version INTEGER NOT NULL DEFAULT 1,
            test_report TEXT,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)""")
        db.execute("CREATE INDEX IF NOT EXISTS idx_living_skills_status ON living_skills(status,id)")

        db.execute("""CREATE TABLE IF NOT EXISTS living_maintenance(
            id INTEGER PRIMARY KEY AUTOINCREMENT,maintenance_day TEXT NOT NULL UNIQUE,
            status TEXT NOT NULL,details TEXT NOT NULL,started_at TEXT NOT NULL,finished_at TEXT NOT NULL)""")

        db.execute("""CREATE TABLE IF NOT EXISTS provider_settings(
            key TEXT PRIMARY KEY,value TEXT NOT NULL,updated_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS installed_tools(
            tool_id TEXT PRIMARY KEY,enabled INTEGER NOT NULL DEFAULT 1,installed_at TEXT NOT NULL)""")
        db.execute("""CREATE TABLE IF NOT EXISTS installed_skills(
            skill_id TEXT PRIMARY KEY,enabled INTEGER NOT NULL DEFAULT 1,installed_at TEXT NOT NULL)""")

        now = __import__("datetime").datetime.now(__import__("datetime").timezone.utc).isoformat()
        builtin_tools = ("system.health", "memory.search", "memory.save", "agents.list",
                         "workflows.list", "tasks.list", "approvals.list", "models.list",
                         "skills.list", "system.metrics")
        for tool_id in builtin_tools:
            db.execute("INSERT OR IGNORE INTO installed_tools(tool_id,enabled,installed_at) VALUES(?,1,?)", (tool_id, now))

        builtin_skills = ("research-assistant", "software-engineer", "knowledge-manager",
                          "automation-planner", "system-operator", "multimodal-assistant",
                          "project-manager", "qa-engineer", "security-reviewer", "documentation-writer",
                          "data-analyst", "content-creator", "business-planner", "product-researcher",
                          "devops-planner", "personal-assistant")
        for skill_id in builtin_skills:
            db.execute("INSERT OR IGNORE INTO installed_skills(skill_id,enabled,installed_at) VALUES(?,1,?)", (skill_id, now))
