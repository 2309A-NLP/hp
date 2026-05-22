# Demo Requests

## Health

```http
GET /health
```

## Roles

```http
GET /roles
```

## Chat

```http
POST /chat
Content-Type: application/json
```

```json
{
  "session_id": "demo_session",
  "user_id": "demo_user",
  "role_id": 1,
  "query": "Hello",
  "history": "",
  "top_k": 5,
  "use_rerank": true
}
```

## Stream Chat

```http
POST /chat/stream
Content-Type: application/json
```

The response is SSE with `message`, `metadata`, and `done` events.

## Conversations

```http
GET /conversations?user_id=demo_user
GET /conversations/{conversation_id}
```

## Memories

```http
GET /memories?user_id=demo_user
DELETE /memories/{memory_id}
```

In the current prototype, long-term memory degrades gracefully when Milvus is unavailable.

## KB Upload

```http
POST /kb/upload
Content-Type: multipart/form-data
```

Form fields:

- `file`: PDF file
- `kb_id`
- `role_id`

## KB List

```http
GET /kb/list
GET /kb/documents
GET /kb/documents/{doc_id}
DELETE /kb/documents/{doc_id}
```
