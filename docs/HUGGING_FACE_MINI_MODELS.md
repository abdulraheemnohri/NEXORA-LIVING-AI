# Hugging Face mini-model catalog

NEXORA maintains a curated Hugging Face model registry. Public repositories are downloaded only after an explicit user action. No Hugging Face API token is needed for public repositories. Gated models require the user to accept the applicable terms and configure `HF_TOKEN` locally.

## Initial model roles

| Role | Model | Parameters | License / status |
|---|---|---:|---|
| General chat | Qwen/Qwen2.5-0.5B-Instruct | 494M | Apache-2.0 |
| Chat/reasoning candidate | Qwen/Qwen3-0.6B | 752M | Apache-2.0 |
| Low-resource chat | HuggingFaceTB/SmolLM2-360M-Instruct | 362M | Apache-2.0 |
| Coding | Qwen/Qwen2.5-Coder-0.5B-Instruct | 494M | Apache-2.0 |
| Vision | HuggingFaceTB/SmolVLM-500M-Instruct | 508M | Apache-2.0 |
| Speech recognition | openai/whisper-tiny | 38M | Apache-2.0 |
| Embeddings | sentence-transformers/all-MiniLM-L6-v2 | 23M | Apache-2.0 |
| Embeddings | BAAI/bge-small-en-v1.5 | 33M | MIT |
| Tool-call formatting | google/functiongemma-270m-it | 268M | Gated; Gemma terms |
| Multilingual chat candidate | LiquidAI/LFM2.5-230M | 230M | Custom/other; review terms |

Model facts and current repository metadata were checked through Hugging Face Hub. See the model pages linked below:
- https://huggingface.co/Qwen/Qwen2.5-0.5B-Instruct
- https://huggingface.co/Qwen/Qwen3-0.6B
- https://huggingface.co/HuggingFaceTB/SmolLM2-360M-Instruct
- https://huggingface.co/Qwen/Qwen2.5-Coder-0.5B-Instruct
- https://huggingface.co/HuggingFaceTB/SmolVLM-500M-Instruct
- https://huggingface.co/openai/whisper-tiny
- https://huggingface.co/sentence-transformers/all-MiniLM-L6-v2
- https://huggingface.co/BAAI/bge-small-en-v1.5
- https://huggingface.co/google/functiongemma-270m-it
- https://huggingface.co/LiquidAI/LFM2.5-230M

## Download behavior

- Uses `huggingface_hub.snapshot_download` with an allow-listed catalog ID, never an arbitrary repository path.
- Downloads model weights and tokenizer/config metadata to the local NEXORA model directory.
- Does not download Python custom model code.
- Public repositories need no token; gated repositories remain blocked unless their access requirements are met.
- A model download is not model execution. Every catalog entry currently reports `not-supported-yet` until its architecture importer, tokenizer, operator coverage and native kernels pass NSEE tests.
- No model is automatically activated after download.

## NSEE integration order

1. Qwen2 architecture loader and tokenizer, for Qwen2.5 chat and coder.
2. Qwen3 architecture loader and its exact chat template.
3. Gemma3 text loader only after gated access/license handling and operator coverage.
4. BERT embedding runtime for MiniLM/BGE.
5. Whisper audio frontend and decoder.
6. Idefics3 multimodal graph and image preprocessing.
7. LFM2 architecture adapter only after license and architecture audit.

The existing portable C runtime is a reference-operator foundation, not yet a transformer inference engine. Do not advertise any downloaded model as runnable until NSEE can load it and pass golden-token tests on a real target.
