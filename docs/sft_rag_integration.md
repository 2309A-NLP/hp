# SFT and RAG Integration

This project should treat SFT and RAG as two different layers.

## Core rule

The RAG pipeline does not change just because a model was fine-tuned.

Current `/chat` flow:

`user question -> Redis history -> Milvus retrieval -> prompt_builder builds prompt -> call LLM -> return answer/references`

After integrating a fine-tuned model:

`user question -> Redis history -> Milvus retrieval -> prompt_builder builds prompt -> call fine-tuned model -> return answer/references`

## What stays unchanged

These parts stay conceptually the same:

- `/chat` interface
- Redis-based history usage
- Milvus retrieval
- prompt construction
- `answer` and `references` response shape
- `debug_trace` diagnostics

## What changes

Only the model behind the LLM calling layer changes.

In this repository, the serving boundary is the LLM calling service. The current implementation is in:

- [app/services/llm_service.py](C:/Users/huangping/Desktop/rag-roleplay-system/app/services/llm_service.py)

That means an SFT adapter or merged model should be connected there, while the rest of the RAG system keeps doing retrieval and prompt assembly.

## Why references still belong to RAG

`references` are produced from retrieved knowledge chunks, not from the fine-tuned model itself.

This distinction matters:

- SFT improves response style, formatting discipline, domain phrasing, and role consistency
- RAG provides fresh knowledge, private document grounding, time-sensitive content handling, and citation sources

If a model answers fluently but retrieval is wrong or empty, the references remain limited by retrieval quality.

## Practical serving strategy

Recommended integration strategy:

1. Keep the current `/chat` route and service flow unchanged
2. Keep Redis and Milvus logic separate from any training scripts
3. Fine-tune a base model offline with LoRA or QLoRA
4. Export an adapter or merged checkpoint
5. Point the LLM serving backend to the fine-tuned model
6. Re-run the existing `/chat`, `/health`, and regression checks

This keeps the project architecture clean and makes training experiments reversible.
