# Resume Project Summary

## Resume version

Built a demo-ready multi-role RAG dialogue system with FastAPI, SQLite, Redis, and optional Milvus. Implemented role-based prompting, multi-turn memory, PDF upload pipeline, streaming responses, a browser demo UI, and graceful degradation when vector retrieval or external model services were unavailable.

## Interview expansion

### What problem it solves

I wanted a single prototype that could demonstrate role-based dialogue, RAG grounding, short-term memory, safe fallback behavior, and a simple product demo surface.

### Key engineering points

- FastAPI backend with modular routes and services
- SQLite for persistent roles, conversations, and messages
- Redis short-term memory with fallback when Redis is offline
- Optional Milvus retrieval by role-specific knowledge base
- Conservative behavior for high-risk roles when references are missing
- Streaming endpoint with SSE fallback even without native model streaming
- Plain HTML/CSS/JS demo page without frontend build tooling

### Tradeoffs

- prioritized demo reliability over production-scale features
- used mock LLM fallback to keep the system runnable offline
- kept long-term memory as degraded API scaffolding rather than pretending it was fully done
