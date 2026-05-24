# RAG 面试问答卡片

## 01. 这个项目一句话是什么？

面试官问题：你这个项目是做什么的？

标准回答：

面试可以这样说：这是一个基于 FastAPI 的多角色 RAG 对话系统。用户通过 `/chat` 提问后，系统会按角色绑定的知识库从 Milvus 检索资料，把资料和角色设定一起交给大模型生成回答，并返回 `answer`、`references` 和 `debug_trace`。

简短版回答：

这是一个带角色、知识库检索、引用来源和调试链路的 RAG 对话服务。

容易说错的点：

不要说这是模型训练项目；它是在线 RAG 应用服务。

## 02. RAG 在项目里解决什么问题？

面试官问题：为什么要加 RAG？

标准回答：

面试可以这样说：RAG 让模型回答时可以参考项目知识库，而不是只靠模型自己的记忆。比如上传 PDF 后，系统把文档切成 chunk 存到 Milvus，用户提问时先检索相关 chunk，再把这些资料放进 prompt。这样回答更有依据，也能返回 `references`。

简短版回答：

RAG 是为了让回答基于可检索资料，并能追溯来源。

容易说错的点：

不要说 RAG 可以完全保证答案正确。

## 03. `/chat` 的入口在哪里？

面试官问题：`/chat` 接口在哪一层处理？

标准回答：

面试可以这样说：入口在 `app/api/routes/chat.py`，它定义了 `ChatRequest`，接收 `session_id`、`role_id`、`query`、`history`、`top_k` 和 `use_rerank`。路由本身不做复杂逻辑，而是把参数交给 `app/services/chat_service.py` 里的 `chat()`。

简短版回答：

路由在 `chat.py`，核心编排在 `chat_service.py`。

容易说错的点：

不要把路由层说成检索层。

## 04. `/chat` 主流程怎么讲？

面试官问题：用户提问后系统做了什么？

标准回答：

面试可以这样说：先根据 `role_id` 查角色；角色存在后，按 `kb_id` 检索知识库；检索结果会过滤明显无关资料；如果开启 rerank，就先多召回再重排；有上下文时，`prompt_builder` 拼 prompt，`llm_service` 调模型；最后写 Redis，并返回回答、引用和 debug_trace。

简短版回答：

查角色、检索、过滤、可选 rerank、拼 prompt、调 LLM、写 Redis、返回结果。

容易说错的点：

不要说用户问题直接发给大模型。

## 05. 角色不存在怎么办？

面试官问题：`role_id` 不存在会怎样？

标准回答：

面试可以这样说：`chat_service` 查不到角色时会直接返回 `角色不存在`，`debug_trace.decision` 是 `role_not_found`。这个分支不会检索 Milvus，也不会调用 LLM。

简短版回答：

直接返回 `role_not_found`，不检索、不调模型。

容易说错的点：

不要说角色不存在时会走默认角色。

## 06. `kb_id` 有什么用？

面试官问题：为什么角色里要有 `kb_id`？

标准回答：

面试可以这样说：`kb_id` 用来把角色和知识库绑定。角色有 `kb_id` 时，检索会带上过滤条件，只查这个角色对应的知识库。这样法律顾问不会随便查到其他领域资料。

简短版回答：

`kb_id` 是角色知识库范围控制。

容易说错的点：

不要说所有角色都一定查 global；当前有 `kb_id` 的角色查自己的知识库。

## 07. 当前有没有 global fallback？

面试官问题：角色知识库没命中会不会 fallback 到全局知识库？

标准回答：

面试可以这样说：当前 `/chat` 里有 `kb_id` 的角色不会自动 fallback 到 global。代码里 `used_global_fallback` 正常是 `False`，`route_warning` 正常是 `None`。没有 `kb_id` 的通用角色才走 global 检索。

简短版回答：

有 `kb_id` 的角色只查自己的库，不随便 fallback。

容易说错的点：

不要把旧文档里的“optional fallback”当成当前主链路已经启用。

## 08. Milvus 存什么？

面试官问题：Milvus 在项目中存了哪些信息？

标准回答：

面试可以这样说：Milvus 的 collection 是 `rag_chunks`，存的是文档 chunk 的文本、文件名、页码、`kb_id`、`doc_id` 和向量字段。检索时用 query embedding 去找相似 chunk，并把来源元数据带回来。

简短版回答：

Milvus 存 chunk 向量和来源元数据。

容易说错的点：

不要说 Milvus 存聊天历史。

## 09. Redis 存什么？

面试官问题：Redis 在项目中存什么？

标准回答：

面试可以这样说：Redis 用来存短期会话历史。key 是 `chat:history:{session_id}`，value 是用户和助手消息的列表。当前 `/chat` 代码会写 Redis，但不会主动读 Redis 历史，历史主要用请求里的 `history`。

简短版回答：

Redis 是短期会话记忆，当前主链路主要写入。

容易说错的点：

不要说 Redis 是知识库。

## 10. Redis 不可用会怎样？

面试官问题：Redis 挂了接口还能用吗？

标准回答：

面试可以这样说：`memory_service` 里 Redis 读写都有异常兜底。读失败返回空字符串，写失败直接跳过，所以 Redis 不可用不会阻断 `/chat` 主流程，但短期记忆能力会下降。

简短版回答：

能继续对话，但记忆能力降级。

容易说错的点：

不要说 Redis fallback 是生产级记忆方案，它只是避免主链路被 Redis 阻断。

## 11. Milvus 不可用会怎样？

面试官问题：Milvus 挂了会怎样？

标准回答：

面试可以这样说：代码确认的是，如果 Milvus collection `rag_chunks` 不存在，`retriever.search()` 会返回空列表，后续可能走无上下文分支。但如果 Milvus 服务连接失败，当前 `retriever.py` 没有完整 try/except 包住连接异常，这块生产级降级需要后续确认。

简短版回答：

collection 不存在会空召回；连接失败的完整兜底需要确认。

容易说错的点：

不要说 Milvus 任意故障都已经优雅降级。

## 12. Embedding 是什么？

面试官问题：Embedding 在这里做什么？

标准回答：

面试可以这样说：Embedding 是把文本转成向量。入库时把 chunk 转向量，查询时把用户问题转向量，然后用向量相似度检索相关 chunk。

简短版回答：

Embedding 是文本向量化，用来做相似度检索。

容易说错的点：

不要说 embedding 会直接生成答案。

## 13. 当前 embedding 是正式模型吗？

面试官问题：你们用的是什么 embedding 模型？

标准回答：

面试可以这样说：当前 `embedder.py` 是本地免网络占位实现，输出 768 维向量，用来保证项目链路能跑通。它不等于生产级语义 embedding，真实效果需要后续替换成正式模型。

简短版回答：

当前是本地演示版 embedding，正式模型需要后续替换。

容易说错的点：

不要把当前 hash 向量说成高质量语义模型。

## 14. Chunk 是什么？

面试官问题：什么是 chunk？

标准回答：

面试可以这样说：Chunk 是把文档切分后的资料片段。项目里 PDF 会按页解析、清洗，再用段落方式切分成 chunk。每个 chunk 带文本、文件名和页码，后续检索和 references 都以 chunk 为基本单位。

简短版回答：

Chunk 是文档片段，是检索和引用的基本单位。

容易说错的点：

不要说整本 PDF 一次性塞进 prompt。

## 15. PDF 入库流程是什么？

面试官问题：知识库文档怎么入库？

标准回答：

面试可以这样说：`/kb/upload` 接收 PDF，限制文件类型和 5MB 大小。`kb_service.upload_pdf()` 会解析 PDF、清洗文本、段落分块、生成 embedding、给 chunk 加 `kb_id`，然后写入 Milvus，同时在 SQLite 的 Document 表记录文件名、状态和 chunk 数。

简短版回答：

PDF 上传后解析、清洗、分块、向量化、写 Milvus、写文档记录。

容易说错的点：

不要说当前支持任意格式文件；上传接口明确只支持 PDF。

## 16. 检索流程是什么？

面试官问题：retriever 做了什么？

标准回答：

面试可以这样说：`retriever.search()` 会连接 Milvus，确认 `rag_chunks` collection 存在，然后先做关键词兜底检索，再做向量检索，把结果合并、去重、按 score 排序，最后返回 top_k。

简短版回答：

关键词兜底加向量检索，合并去重排序。

容易说错的点：

不要说只有纯向量检索；当前代码还有关键词兜底。

## 17. 为什么还要关键词兜底？

面试官问题：有向量检索为什么还要关键词？

标准回答：

面试可以这样说：短问题和定义类问题有时向量检索不稳，比如“什么是个人信息”。关键词兜底能直接命中法条里的关键表述，和向量检索互补。

简短版回答：

关键词兜底提高短问题和精确概念的命中率。

容易说错的点：

不要把关键词兜底说成 BM25；当前不是完整 BM25。

## 18. Rerank 是什么？

面试官问题：rerank 做什么？

标准回答：

面试可以这样说：rerank 是在第一轮候选结果上重新排序。当前代码会对 query 和候选文本重新编码，算余弦相似度，按 `rerank_score` 排序，最后保留 top_n。

简短版回答：

Rerank 是候选结果重排，不是重新检索全库。

容易说错的点：

不要说当前已经用了专门的 reranker 模型；代码里是 embedding 相似度重排。

## 19. `use_rerank=true` 时 top_k 怎么变化？

面试官问题：开启 rerank 后召回多少条？

标准回答：

面试可以这样说：不开 rerank 时召回 `top_k` 条；开启 rerank 时先召回 `top_k * 3` 条，给精排留候选空间，然后 rerank 到 `top_k` 条。

简短版回答：

先多召回三倍，再重排保留 top_k。

容易说错的点：

不要说 rerank 会增加最终 references 数量；最终仍受 top_k 控制。

## 20. `prompt_builder` 做什么？

面试官问题：`prompt_builder` 的职责是什么？

标准回答：

面试可以这样说：它负责组装 prompt，包括角色名称、角色类型、角色描述、角色模板、回答规则、历史对话、知识库资料和用户问题。它不负责调用模型。

简短版回答：

`prompt_builder` 拼 prompt，`llm_service` 调模型。

容易说错的点：

不要把 `prompt_builder` 和 `llm_service` 混在一起。

## 21. `llm_service` 做什么？

面试官问题：大模型调用在哪里？

标准回答：

面试可以这样说：大模型调用在 `app/services/llm_service.py`。它根据 `LLM_PROVIDER` 决定走 mock 还是 OpenAI-compatible 接口。调用成功返回 `success=true`、provider 和 answer；异常时返回 `success=false` 和错误信息。

简短版回答：

`llm_service` 是统一模型调用适配层。

容易说错的点：

不要说 Milvus 或 prompt_builder 负责生成答案。

## 22. `references` 从哪里来？

面试官问题：返回的 references 是模型生成的吗？

标准回答：

面试可以这样说：不是。`references` 来自最终进入 prompt 的 `final_cards`，也就是检索、过滤、可选 rerank 后留下的 chunk。系统从这些 chunk 里取 `file_name`、`page_num`、`text`、`kb_id` 和 `score` 返回。

简短版回答：

`references` 是检索结果整理出来的，不是 LLM 编的。

容易说错的点：

不要说 references 是大模型自己生成的引用。

## 23. `answer` 和 `references` 有什么区别？

面试官问题：answer 和 references 分别代表什么？

标准回答：

面试可以这样说：`answer` 是 LLM 生成的自然语言回答；`references` 是本次回答使用的知识库片段来源。一个是回答结果，一个是依据。

简短版回答：

answer 是答案，references 是证据来源。

容易说错的点：

不要把 references 当作答案摘要。

## 24. `references` 为空说明什么？

面试官问题：references 为空是不是系统坏了？

标准回答：

面试可以这样说：不一定。可能是角色不存在、知识库没有数据、`kb_id` 不匹配、Milvus 没召回、召回后被相关性过滤掉，或者问题本身和当前知识库无关。要结合 `debug_trace` 看。

简短版回答：

不一定是坏了，要看 debug_trace 的各项计数。

容易说错的点：

不要看到空 references 就直接说 Milvus 挂了。

## 25. 无相关资料时会不会还调 LLM？

面试官问题：没有 context 时系统怎么处理？

标准回答：

面试可以这样说：当前 `/chat` 如果 `final_context_count == 0`，会主动跳过 LLM，返回“知识库没有检索到相关资料”的保守回答，`provider` 是 `skipped`，`error` 是 `no_relevant_context`。

简短版回答：

不会继续调 LLM，会跳过并保守返回。

容易说错的点：

不要说无资料时仍然让模型自由发挥。

## 26. `debug_trace` 有什么用？

面试官问题：为什么要返回 debug_trace？

标准回答：

面试可以这样说：RAG 出问题时不能只看答案，要看链路。`debug_trace` 记录了角色、`kb_id`、召回数量、过滤数量、最终上下文数量、references 数量、证据分数、provider、LLM 是否成功和错误信息，方便排查。

简短版回答：

`debug_trace` 是单次 `/chat` 的链路诊断报告。

容易说错的点：

不要把 debug_trace 说成用户长期日志系统。

## 27. `/health` 有什么用？

面试官问题：`/health` 能证明什么？

标准回答：

面试可以这样说：当前 `/health` 只返回 `status: ok`，证明 FastAPI 服务基本可用。它不等于完整依赖检查，不能证明 Redis、Milvus 和 LLM 都正常。

简短版回答：

`/health` 是基础存活检查，不是全链路检查。

容易说错的点：

不要说 `/health` 能检查所有依赖。

## 28. `/health` 和 `debug_trace` 区别是什么？

面试官问题：这两个怎么区分？

标准回答：

面试可以这样说：`/health` 看服务是否活着，`debug_trace` 看某一次 `/chat` 的 RAG 链路为什么得到这个结果。一个是服务级粗检查，一个是请求级细诊断。

简短版回答：

health 看活性，debug_trace 看链路。

容易说错的点：

不要用 `/health` 代替 RAG 问题排查。

## 29. 测试覆盖了什么？

面试官问题：你怎么保证 `/chat` 主链路稳定？

标准回答：

面试可以这样说：有快速 mock 测试，覆盖法律问题命中 references、无关问题跳过 LLM、角色不存在、top_k 限制、rerank 开启后的稳定性。还有 integration 测试和 Milvus 连接测试，但它们依赖真实环境。

简短版回答：

fast 测试覆盖主链路关键分支，integration 和 milvus 测试覆盖真实依赖。

容易说错的点：

不要说所有测试都不依赖外部服务；只有 fast mock 不依赖。

## 30. `python dev.py fast` 做什么？

面试官问题：标准快速测试怎么跑？

标准回答：

面试可以这样说：`python dev.py fast` 会调用 `scripts/test_all.py fast`，运行标记为 fast 的 mock 测试，不依赖真实 Milvus、真实模型或 Redis 写入。

简短版回答：

跑快速 mock 测试，验证主链路逻辑。

容易说错的点：

不要把 fast 测试说成真实 Milvus 集成测试。

## 31. 项目里 fallback 有哪些？

面试官问题：降级怎么做？

标准回答：

面试可以这样说：Redis 失败时不阻断主流程；LLM provider 可以走 mock 或 mock_fallback；无相关上下文时跳过 LLM；Milvus collection 不存在时返回空召回。但 Milvus 服务连接异常的完整兜底还需要确认。

简短版回答：

Redis、LLM、无上下文有降级；Milvus 连接级降级需确认。

容易说错的点：

不要把“collection 不存在返回空”扩大成“Milvus 全部故障都已兜底”。

## 32. 项目亮点是什么？

面试官问题：你觉得这个项目做得比较好的地方？

标准回答：

面试可以这样说：亮点是链路分层清楚，角色和知识库有边界，返回 references 可追溯，有 debug_trace 方便排查，无上下文时会保守跳过 LLM，还有 fast mock 测试覆盖关键分支。

简短版回答：

分层清楚、来源可追踪、调试友好、保守降级、有测试。

容易说错的点：

不要把 demo 原型包装成完整生产平台。

## 33. 项目不足是什么？

面试官问题：这个项目还有什么不足？

标准回答：

面试可以这样说：当前是 demo-ready 原型。embedding 是本地占位实现，rerank 是轻量余弦重排，`/chat` 当前只写 Redis 不主动读 Redis，Milvus 连接失败降级还要补强，也缺少系统化 RAG 评测。

简短版回答：

模型检索质量、记忆读取、依赖降级和评测体系还要加强。

容易说错的点：

不要说没有任何不足。

## 34. 这是不是只是 prompt 拼接？

面试官问题：你这个是不是把资料拼进 prompt 而已？

标准回答：

面试可以这样说：prompt 拼接是最后一步，但不是全部。前面有 PDF 入库、chunk、embedding、Milvus 检索、按 `kb_id` 控制范围、相关性过滤、可选 rerank、references 和 debug_trace。真正的关键是检索和证据链，而不是只拼模板。

简短版回答：

不是只有 prompt，核心是检索、过滤、引用和诊断链路。

容易说错的点：

不要完全否认 prompt 拼接；RAG 最后确实要把资料放进 prompt。

## 35. RAG 能彻底解决幻觉吗？

面试官问题：用了 RAG 还会不会幻觉？

标准回答：

面试可以这样说：还会。RAG 能降低幻觉概率，因为模型有外部资料可参考，也能通过 references 检查依据。但检索错、chunk 质量差、embedding 不准、模型没遵守资料，都可能导致错误。

简短版回答：

不能彻底解决，只能降低并增强可追溯。

容易说错的点：

不要承诺 RAG 绝对正确。

## 36. 为什么不用微调替代 RAG？

面试官问题：为什么不用微调来记住知识？

标准回答：

面试可以这样说：这个项目的需求是接入可更新的外部知识，并返回来源。RAG 更新知识只需要更新知识库，能保留 references；微调更适合调整模型行为或风格，不适合频繁更新且要求可追溯的资料问答。

简短版回答：

RAG 更适合动态知识和来源追踪。

容易说错的点：

不要把微调和 RAG 主链路混为一谈。

## 37. 为什么不用纯关键词搜索？

面试官问题：关键词搜索不就够了吗？

标准回答：

面试可以这样说：关键词对精确命中有帮助，但用户表达不一定和文档完全一致。向量检索能处理语义相近的问题。当前项目也没有放弃关键词，而是关键词兜底加向量检索。

简短版回答：

关键词和向量互补，当前项目两者结合。

容易说错的点：

不要说关键词完全没用。

## 38. 面试时如何总结这个项目？

面试官问题：最后你怎么概括？

标准回答：

面试可以这样说：这个项目我会概括成一条完整的 RAG 应用链路：PDF 文档入库成 chunk 和向量，用户问题按角色知识库检索，结果过滤和可选 rerank 后进入 prompt，大模型生成回答，同时返回 references 和 debug_trace 方便追溯和排查。

简短版回答：

文档入库、按角色检索、上下文生成、引用追踪、链路诊断。

容易说错的点：

不要总结成“我调了一个大模型接口”。
