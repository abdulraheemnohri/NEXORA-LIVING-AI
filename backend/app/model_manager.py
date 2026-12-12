"""Explicit, allow-listed Hugging Face snapshot downloader.

Downloaded files are staged for future NSEE adapters. They are not executable
until an architecture-specific native loader is implemented and validated.
"""
import os
import threading
from pathlib import Path
from huggingface_hub import snapshot_download
from .model_catalog import MODELS, list_models

_lock = threading.Lock()
_jobs: dict[str, dict] = {}
_ROOT = Path(os.getenv("NSEE_MODEL_DIR", "data/models")).resolve()
_ALLOW_PATTERNS = [
    "*.safetensors", "*.json", "*.txt", "*.model", "*.jinja", "*.tiktoken",
    "tokenizer.*", "vocab.*", "merges.*", "special_tokens_map.*",
]
_IGNORE_PATTERNS = ["*.bin", "*.pt", "*.pth", "*.ckpt", "*.gguf", "*.onnx", "*.py"]


def catalog():
    with _lock:
        jobs = {key: dict(value) for key, value in _jobs.items()}
    for key in MODELS:
        if key not in jobs:
            target = (_ROOT / key).resolve()
            if _ROOT in target.parents and target.is_dir() and any(target.rglob("*.safetensors")):
                jobs[key] = {"status": "downloaded-not-executable", "path": str(target),
                             "note": "Local weights found. NSEE architecture loader is not available."}
    return {"items": list_models(jobs), "runtime": "NSEE", "execution_ready": False}


def download_status():
    with _lock:
        return {"items": {key: dict(value) for key, value in _jobs.items()}}



def queue_download(model_key: str):
    with _lock:
        current = _jobs.get(model_key, {})
        if current.get("status") in {"queued", "downloading", "downloaded-not-executable"}:
            return dict(current)
        _jobs[model_key] = {"status": "queued", "repo_id": MODELS[model_key]["repo_id"]}
        return dict(_jobs[model_key])

def download_model(model_key: str):
    model = MODELS[model_key]
    target = (_ROOT / model_key).resolve()
    if _ROOT not in target.parents:
        raise ValueError("Invalid model cache path")
    with _lock:
        _jobs[model_key] = {"status": "downloading", "repo_id": model["repo_id"], "path": str(target)}
    try:
        target.mkdir(parents=True, exist_ok=True)
        local_path = snapshot_download(
            repo_id=model["repo_id"],
            local_dir=str(target),
            token=os.getenv("HF_TOKEN") or None,
            allow_patterns=_ALLOW_PATTERNS,
            ignore_patterns=_IGNORE_PATTERNS,
        )
        with _lock:
            _jobs[model_key] = {
                "status": "downloaded-not-executable",
                "repo_id": model["repo_id"],
                "path": str(local_path),
                "note": "Weights downloaded. NSEE architecture loader and device kernels are not yet available.",
            }
    except Exception as exc:
        with _lock:
            _jobs[model_key] = {
                "status": "failed",
                "repo_id": model["repo_id"],
                "error": str(exc)[:500],
            }
