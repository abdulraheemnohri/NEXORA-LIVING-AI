import httpx
from .config import settings
SYSTEM_PROMPT="You are NEXORA LIVING AI, a helpful personal assistant. Be honest about capabilities. You are software, not a biologically conscious being. Never claim an action happened unless a connected tool confirms it."
async def generate(messages):
    if not settings.llm_base_url:
        return ("The local model is not configured yet. Your message is saved. Start a local OpenAI-compatible inference server (such as llama.cpp server), then set LLM_BASE_URL and LLM_MODEL in backend/.env.", "none", "setup")
    base=settings.llm_base_url.rstrip("/")
    if not base.endswith("/v1"): base+="/v1"
    payload={"model":settings.llm_model or "local-model","messages":[{"role":"system","content":SYSTEM_PROMPT},*messages],"temperature":0.7}
    async with httpx.AsyncClient(timeout=settings.llm_timeout) as client:
        response=await client.post(f"{base}/chat/completions",json=payload)
        response.raise_for_status()
        data=response.json()
    return data["choices"][0]["message"]["content"],settings.llm_model or "local-model","local"
