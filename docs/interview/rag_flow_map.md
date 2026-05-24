# RAG 项目流程图口述版

下面是纯文本流程图，面试时可以边画边讲。

## 用户请求 `/chat` 的完整流程

```text
用户问题
  ↓
POST /chat
  ↓
ChatRequest 参数
session_id / role_id / query / history / top_k / use_rerank
  ↓
app/api/routes/chat.py
  ↓
chat_service.chat()
  ↓
根据 role_id 查角色
  ↓
角色不存在？
  ├─ 是：返回 role_not_found，不检索，不调 LLM
  └─ 否：读取 role_name / role_type / kb_id
        ↓
根据 use_rerank 计算 recall_num
不开 rerank：recall_num = top_k
开 rerank：recall_num = top_k * 3
        ↓
根据 kb_id 确定检索范围
有 kb_id：retrieval_scope = role_kb
无 kb_id：retrieval_scope = global
        ↓
retriever.search()
        ↓
候选 chunk
        ↓
chat_service 过滤明显无关资料
        ↓
use_rerank？
  ├─ 是：reranker.rerank() 保留 top_k
  └─ 否：直接截取 top_k
        ↓
final_cards
        ↓
final_context_count == 0？
  ├─ 是：跳过 LLM，返回 no_relevant_context，references=[]
  └─ 否：prompt_builder.build_prompt()
        ↓
llm_service.call_llm()
        ↓
Redis add_message 写入用户问题和助手回答
        ↓
整理 references
        ↓
返回 answer + references + llm + history_used + prompt_used + debug_trace
```

## 文档入库流程

```text
PDF 文件
  ↓
POST /kb/upload
  ↓
检查文件类型
只允许 .pdf
  ↓
检查文件大小
不超过 5MB
  ↓
保存到 data/uploads
  ↓
kb_service.upload_pdf()
  ↓
pdf_parser.parse_pdf()
按页解析文本，保留 file_name / page_num / text
  ↓
text_cleaner.clean_pages()
清理空行、多余空格、短页眉页脚
  ↓
chunker.chunk_text(method="paragraph")
按段落切 chunk
  ↓
embedder.encode()
把每个 chunk 转成 768 维向量
  ↓
给 chunk 加 kb_id / role_id
  ↓
milvus_store.insert_to_milvus()
写入 rag_chunks collection
  ↓
SQLite Document 表记录 doc_id / kb_id / role_id / file_name / status / chunk_count
  ↓
保存 chunks JSON 到 data/processed 方便调试
```

## 检索召回流程

```text
用户 query
  ↓
retriever.search(query, top_k, kb_id)
  ↓
连接 Milvus
  ↓
检查 collection：rag_chunks
  ↓
collection 不存在？
  ├─ 是：返回 []
  └─ 否：collection.load()
        ↓
计算 recall_limit = max(top_k * 5, 20)
        ↓
关键词兜底检索
根据重要词匹配 chunk 文本
        ↓
向量检索
query -> embedding -> Milvus cosine search
        ↓
合并 keyword_items + vector_items
        ↓
按 text 前 120 字 + page_num 去重
        ↓
按 score 排序
        ↓
返回 top_k 个候选 chunk
```

## Rerank 流程

```text
filtered_candidates
  ↓
use_rerank == true？
  ├─ 否：取前 top_k
  └─ 是：
        ↓
        query -> embedder.encode()
        ↓
        candidate texts -> embedder.encode()
        ↓
        计算 query_vec 和每个 candidate_vec 的余弦相似度
        ↓
        写入 rerank_score
        ↓
        按 rerank_score 降序排序
        ↓
        返回 top_n
```

注意：当前代码里的 rerank 是 embedding 余弦相似度重排，不是独立 reranker 模型。生产级 reranker 需要项目中后续确认。

## `answer` / `references` 返回流程

```text
final_cards
  ↓
prompt_builder.build_prompt()
  ↓
prompt
  ↓
llm_service.call_llm()
  ↓
answer
  ↓
final_cards 整理成 references
每条包含：
file_name / page_num / text 前 300 字 / kb_id / score
  ↓
debug_trace 记录：
decision / role_id / kb_id / recall_num
raw_retrieved_count / filtered_count
final_context_count / references_count
provider / llm_success / error
  ↓
返回：
answer + references + llm + history_used + prompt_used + debug_trace
```

## Redis 不可用时流程

```text
Redis 操作
  ↓
memory_service.get_history()
  ↓
异常？
  ├─ 是：返回空字符串
  └─ 否：返回最近 history

Redis 操作
  ↓
memory_service.add_message()
  ↓
异常？
  ├─ 是：直接 return，不阻断 /chat
  └─ 否：rpush 写入消息，ltrim 限制长度，expire 设置过期
```

当前 `/chat` 需要特别说明：

```text
/chat 当前版本
  ↓
不主动读取 Redis 历史
  ↓
使用请求参数 history
  ↓
回答结束后写入 Redis
```

## Milvus 不可用时流程

代码已经确认的情况：

```text
retriever.search()
  ↓
连接 Milvus 成功
  ↓
utility.has_collection("rag_chunks")
  ↓
collection 不存在
  ↓
返回 []
  ↓
chat_service raw_retrieved_count = 0
  ↓
final_context_count = 0
  ↓
跳过 LLM
  ↓
返回 no_relevant_context + references=[]
```

项目中需要确认的情况：

```text
retriever.search()
  ↓
Milvus 服务连接失败
  ↓
当前 retriever.py 没有完整 try/except 包住 _connect()
  ↓
可能抛出异常
  ↓
FastAPI 统一中间件可能返回 500
```

面试可以这样说：

Milvus collection 不存在的空召回分支代码里有处理；Milvus 服务级连接失败的生产级降级还需要补强，不能硬说已经完全优雅降级。

## `/health` 和 `debug_trace` 排查流程

```text
想确认服务是否启动
  ↓
GET /health
  ↓
返回 {"status": "ok"}
  ↓
说明 FastAPI 基础服务活着
```

```text
想排查一次 /chat 为什么没答好
  ↓
看 /chat response.data.debug_trace
  ↓
先看 decision
  ↓
role_not_found？
  ├─ 是：检查 role_id 和数据库角色
  └─ 否：继续
        ↓
看 kb_id / retrieval_scope
        ↓
raw_retrieved_count == 0？
  ├─ 是：检查 Milvus、kb_id、文档入库、collection
  └─ 否：继续
        ↓
filtered_count == 0？
  ├─ 是：问题和资料可能不相关，或关键词过滤过严
  └─ 否：继续
        ↓
final_context_count == 0？
  ├─ 是：检查 rerank / top_k / 候选结果
  └─ 否：继续
        ↓
references_count 是否符合预期
        ↓
provider / llm_success / error
        ↓
定位 LLM 调用状态
```
