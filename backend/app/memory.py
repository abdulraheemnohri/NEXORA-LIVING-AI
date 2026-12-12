from .database import connect
def add_message(conversation_id,role,content):
    with connect() as db: db.execute("INSERT INTO messages(conversation_id,role,content) VALUES(?,?,?)",(conversation_id,role,content))
def recent_messages(conversation_id,limit=16):
    with connect() as db: rows=db.execute("SELECT role,content FROM messages WHERE conversation_id=? ORDER BY id DESC LIMIT ?",(conversation_id,limit)).fetchall()
    return [dict(r) for r in reversed(rows)]
def list_conversations():
    with connect() as db: return [dict(r) for r in db.execute("SELECT conversation_id,MAX(created_at) updated_at,COUNT(*) message_count FROM messages GROUP BY conversation_id ORDER BY updated_at DESC").fetchall()]
