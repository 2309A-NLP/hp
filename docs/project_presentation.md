# Project Presentation

## Positioning

This project is a **demo-ready RAG multi-role dialogue system prototype**. It is suitable for coursework, demos, interviews, and defense presentations. It is not presented as a full production platform.

## One-minute pitch

This system combines FastAPI, SQLite, Redis, and optional Milvus to build a multi-role conversational assistant. Users can switch between roles such as doctor, lawyer, psychologist, financial advisor, English tutor, and virtual friend. The system supports role prompts, multi-turn memory, optional knowledge-base retrieval, a browser demo UI, and streaming responses.

## Architecture

1. Frontend demo page calls FastAPI APIs.
2. FastAPI routes enter the service layer.
3. The service layer loads role configuration and short-term memory.
4. Optional Milvus retrieval provides grounded references.
5. Prompt builder combines role instructions, history, and references.
6. LLM adapter uses real provider settings or mock fallback.
7. Answers and messages are written back to SQLite and memory.

## RAG flow

1. User selects a role.
2. User sends a query.
3. System attempts Milvus retrieval by `kb_id`.
4. If references are found, they are reranked and injected into the prompt.
5. If references are missing:
   - doctor, lawyer, and financial advisor stay conservative
   - friend, psychologist, and English tutor still support normal demo conversation
6. Response returns answer, references, and debug trace.

## Why this is good for defense

- clear backend layering
- clear role boundaries
- safe degradation when Redis or Milvus are offline
- real demo UI
- smoke demo script
- streaming response path

## Limitations

- no full account system
- no RBAC
- no real BM25 hybrid retrieval
- no RAGAS evaluation
- no OCR or multimodal parsing
- no local LLM serving stack

## Future work

- add user login and tenant isolation
- add hybrid retrieval and evaluation
- add OCR and multimodal document parsing
- add production deployment and observability
