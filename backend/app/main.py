from fastapi import FastAPI, HTTPException
from contextlib import asynccontextmanager
import asyncio
import httpx
from fastapi.middleware.cors import CORSMiddleware
from .config import settings
from .database import init_db
from .schemas import ChatRequest, ChatResponse
from .memory import add_message, recent_messages, list_conversations
from .brain import generate, SYSTEM_PROMPT
from .control import router as control_router
from .living import router as living_router, worker_loop, recover_interrupted_tasks

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    recover_interrupted_tasks()
    app.state.living_worker = asyncio.create_task(worker_loop())
    try:
        yield
    finally:
        worker = getattr(app.state, "living_worker", None)
        if worker:
            worker.cancel()
            try:
                await worker
            except asyncio.CancelledError:
                pass


app = FastAPI(title=settings.app_name, version="0.3.0", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5173", "http://localhost:5173"],
    allow_credentials=False,
    allow_methods=["GET", "POST", "PUT", "PATCH", "DELETE"],
    allow_headers=["Content-Type"],
)
app.include_router(control_router)
app.include_router(living_router)


@app.get("/api/health")
def health():
    return {"status": "ok", "service": settings.app_name, "version": "0.3.0"}


@app.get("/api/conversations")
def conversations():
    return {"items": list_conversations()}


@app.get("/api/conversations/{conversation_id}")
def conversation(conversation_id: str):
    return {
        "conversation_id": conversation_id,
        "messages": recent_messages(conversation_id, 100),
    }


@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    content = request.message.strip()
    if not content:
        raise HTTPException(status_code=422, detail="Message cannot be empty")
    add_message(request.conversation_id, "user", content)
    try:
        answer, model, mode = await generate([{"role": "system", "content": SYSTEM_PROMPT}, *recent_messages(request.conversation_id)])
    except (httpx.HTTPError, KeyError, ValueError) as exc:
        raise HTTPException(status_code=502, detail=f"Selected provider request failed: {str(exc)[:500]}") from exc
    add_message(request.conversation_id, "assistant", answer)
    return ChatResponse(
        conversation_id=request.conversation_id,
        response=answer,
        model=model,
        mode=mode,
    )
