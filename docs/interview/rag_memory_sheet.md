# RAG 面试背诵压缩版

一句话解释 RAG：RAG 就是先从知识库检索相关资料，再把资料交给大模型回答，让答案更有依据。

一句话解释项目：这是一个 FastAPI 多角色 RAG 对话系统，按角色知识库检索资料，返回回答、引用和调试链路。

一句话解释 `/chat`：`/chat` 会查角色、查 Milvus、过滤和可选 rerank、拼 prompt、调 LLM、写 Redis，并返回 `answer/references/debug_trace`。

一句话解释 Redis：Redis 在项目里是短期会话记忆，当前 `/chat` 主要写入，不是知识库。

一句话解释 Milvus：Milvus 存文档 chunk 的向量和来源信息，用来做知识库检索。

一句话解释 references：`references` 来自最终命中的 chunk，不是大模型生成的引用。

一句话解释 rerank：rerank 是对第一轮候选 chunk 重新排序，当前代码用 embedding 余弦相似度。

一句话解释 health/debug_trace：`/health` 看服务是否活着，`debug_trace` 看某次 `/chat` 的 RAG 链路细节。

最终背诵稿 1：

面试可以这样说：我这个项目是一个基于 FastAPI 的多角色 RAG 对话系统。用户请求 `/chat` 后，系统先根据 `role_id` 查角色，再根据角色绑定的 `kb_id` 去 Milvus 检索知识库 chunk，经过相关性过滤和可选 rerank 后，把最终资料交给 `prompt_builder` 拼成 prompt，最后由 `llm_service` 调模型生成回答。

最终背诵稿 2：

面试可以这样说：这个项目里 Redis 和 Milvus 分工很清楚。Redis 保存短期会话历史，当前主链路主要在回答后写入；Milvus 保存知识库 chunk 的向量、文件名、页码、`kb_id` 等信息，用来做语义检索。`references` 是最终进入 prompt 的 chunk 整理出来的，所以它代表回答依据，不是模型自己编的来源。

最终背诵稿 3：

面试可以这样说：我排查 RAG 问题主要看 `debug_trace`。先看 `decision`，再看 `kb_id`、`retrieval_scope`、`raw_retrieved_count`、`filtered_count`、`final_context_count` 和 `references_count`。如果没有上下文，当前系统会跳过 LLM，保守返回无相关资料。这个项目的亮点是链路清楚、引用可追溯、调试信息完整；不足是 embedding 和 rerank 还是演示级实现，Milvus 连接级降级也需要后续补强。
