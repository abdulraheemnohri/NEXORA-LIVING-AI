# Local model setup

The backend uses an OpenAI-compatible chat completions endpoint. It does not download or execute models itself.

1. Install/build llama.cpp for your Linux distribution using its official instructions.
2. Start its server with a GGUF instruct model you are legally permitted to use. Example shape (adjust paths and flags to your llama.cpp version):
   ```bash
   ./llama-server -m /path/to/model.gguf --host 127.0.0.1 --port 8080
   ```
3. Edit `backend/.env`:
   ```env
   LLM_BASE_URL=http://127.0.0.1:8080/v1
   LLM_MODEL=local-model
   LLM_TIMEOUT=120
   ```
4. Restart NEXORA with `./stop.sh && ./start.sh`.

Keep both servers bound to loopback. Model memory requirements depend on parameter count, quantization, context length, and runtime settings. Start with a small quantized model on low-memory devices. This adapter currently supports text chat only; voice, vision, autonomous tools and model lifecycle management are future modules, not yet implemented.
