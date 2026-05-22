# Project Structure

## `app/api/routes`

- HTTP route entry points
- `/chat`, `/chat/stream`, `/roles`, `/conversations`, `/memories`, `/kb`, `/search`, `/prompt`

## `app/services`

- Business orchestration
- chat flow
- role bootstrap
- LLM adapter
- short-term memory
- long-term memory degradation layer

## `app/rag`

- PDF parsing
- chunking
- local embedding fallback
- reranking
- Milvus storage and retrieval

## `app/db`

- SQLAlchemy base
- SQLite session
- role, document, conversation, and message models

## `app/prompts`

- role prompt templates
- safety boundaries and disclaimers

## `app/static`

- demo UI
- plain HTML, CSS, and JavaScript

## `scripts`

- `demo_smoke.py`
- `test_all.py`
- optional local helper scripts

## `tests`

- fast mock tests
- optional integration placeholders
- optional Milvus placeholder

## `docs`

- demo request reference
- project structure
- security notes
- presentation notes
- resume summary
