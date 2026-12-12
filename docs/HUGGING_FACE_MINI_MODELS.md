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
| Sparse MoE kernel research | facebook/MobileMoE-S-SFT | 1.3B total / 272M active | Fair non-commercial research; download disabled pending license review |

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

## MoE-specific Hugging Face reference

**facebook/MobileMoE-S-SFT** is added as a research architecture reference, not as an enabled production download. Its model card describes 20 layers, 60 routed experts, top-4 expert activation, 272M active parameters and 1.3B total parameters. Its stated license is fair non-commercial research, so the catalog blocks downloading until the project explicitly reviews and accepts the license. This restriction must not be bypassed by selecting the ExecuTorch package.

- Model card: https://huggingface.co/facebook/MobileMoE-S-SFT
- NSEE target: native C model/config parser, router, expert weight reader, tiled expert MLP, weighted reduction and deterministic routing tests.
- Use this model to validate sparse-MoE graph semantics and expert-tile scheduling; do not claim its weights run on the NPU until a real device backend passes.
- The model is not a Gated DeltaNet or Engram model. Keep DeltaNet and Engram as separate architecture/kernel workstreams. Do not pretend the dense Qwen/SmolLM mini-models contain those components.
- The 8 MiB on-chip budget applies to a proven execution tile, not all model weights. Account for expert weights, activations, accumulators, scales, alignment, shared expert scratch and double buffers before accepting a fused tile.

## Download behavior

- Uses `huggingface_hub.snapshot_download` with an allow-listed catalog ID, never an arbitrary repository path.
- Downloads model weights and tokenizer/config metadata to the local NEXORA model directory.
- Does not download Python custom model code.
- Public repositories need no token; gated repositories remain blocked unless their access requirements are met.
- A model download is not model execution. Every catalog entry currently reports `not-supported-yet` until its architecture importer, tokenizer, operator coverage and native kernels pass NSEE tests.
- No model is automatically activated after download.

## NSEE integration order

1. Qwen2 architecture loader and tokenizer, for Qwen2.5 chat and coder.
2. MobileMoE sparse-MoE graph importer and native C expert/router kernels (after license clearance), with synthetic tiny MoE fixtures first.\n3. Qwen3 architecture loader and its exact chat template.
4. Gemma3 text loader only after gated access/license handling and operator coverage.
5. BERT embedding runtime for MiniLM/BGE.
6. Whisper audio frontend and decoder.
7. Idefics3 multimodal graph and image preprocessing.
8. LFM2 architecture adapter only after license and architecture audit.

The existing portable C runtime is a reference-operator foundation, not yet a transformer inference engine. Do not advertise any downloaded model as runnable until NSEE can load it and pass golden-token tests on a real target.
