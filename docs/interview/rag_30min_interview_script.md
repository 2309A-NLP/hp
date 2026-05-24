# RAG 项目 30 分钟面试话术

这份材料只围绕当前仓库里的 RAG 项目讲，不展开和本项目 RAG 主线无关的内容。面试时可以把它当成主线稿：先讲项目，再讲 `/chat`，再讲 Redis、Milvus、Embedding、Chunk、Rerank、Prompt 和排查。

## 30 秒项目介绍

面试可以这样说：

我这个项目是一个基于 FastAPI 的多角色 RAG 对话系统。用户请求 `/chat` 时，系统会先根据 `role_id` 查角色，再按角色绑定的 `kb_id` 去 Milvus 里检索相关知识片段，经过相关性过滤和可选 rerank 后，把片段交给 `prompt_builder` 组装成 prompt，再由 `llm_service` 调用大模型生成回答。接口会同时返回 `answer`、`references` 和 `debug_trace`，所以不仅能回答，还能看到回答依据和链路排查信息。

## 1 分钟项目介绍

面试可以这样说：

这个项目的定位不是训练模型，而是一个在线 RAG 应用服务。后端用 FastAPI 做接口，角色、文档记录等结构化信息放在 SQLite，短期会话记忆用 Redis，知识库向量检索用 Milvus。

主链路是 `/chat`。它接收 `session_id`、`role_id`、`query`、`top_k`、`use_rerank` 等参数。进入服务层后，先查角色；如果角色绑定了 `kb_id`，就只查这个角色对应的知识库；如果没有绑定，则走全局检索。检索结果会先过滤明显不相关的资料，再按需 rerank。最终进入 prompt 的资料会被整理成 `references` 返回给前端，同时 `debug_trace` 会记录召回数量、过滤数量、最终上下文数量、LLM provider、错误信息等，方便定位问题。

## 3 分钟项目介绍

面试可以这样说：

我这个项目可以按三层讲。第一层是接口层，`app/main.py` 注册 FastAPI 应用和路由，核心接口是 `/chat`，另外还有 `/kb/upload` 做 PDF 入库，`/search` 做检索测试，`/health` 做基础健康检查。

第二层是服务编排层，主要在 `app/services/chat_service.py`。`/chat` 请求进来以后，先通过 `role_service` 查角色，拿到角色名称、类型和 `kb_id`。如果角色不存在，直接返回 `role_not_found`，不检索也不调大模型。角色存在时，会根据 `use_rerank` 决定召回数量：不开 rerank 时召回 `top_k`，开 rerank 时先召回 `top_k * 3`，再精排到 `top_k`。

第三层是 RAG 层。检索入口在 `app/rag/retriever.py`，当前实现不是单纯向量检索，而是先做关键词兜底，再做 Milvus 向量检索，合并后去重、按分数排序，返回候选 chunk。候选结果回到 `chat_service` 后，还会根据问题关键词过滤明显无关资料，避免比如法律角色误答医学问题。如果过滤后没有可用资料，系统会主动跳过 LLM，返回“知识库没有检索到相关资料”的保守回答，并在 `debug_trace` 里标记 `no_relevant_context`。

如果有可用资料，系统会把角色设定、历史、知识库资料和用户问题交给 `prompt_builder` 组装 prompt，再由 `llm_service` 调大模型。当前 `llm_service` 支持 mock provider，也支持 OpenAI-compatible 接口，比如配置了对应环境变量后调用外部模型。回答结束后，系统会把用户问题和助手回答写入 Redis 会话历史，并把最终使用的资料整理成 `references` 返回。

## `/chat` 主链路口述版

面试可以这样说：

`/chat` 不是直接把用户问题发给大模型，它中间有一条 RAG 编排链路：

1. `app/api/routes/chat.py` 接收请求，参数包括 `session_id`、`role_id`、`query`、`history`、`top_k`、`use_rerank`。
2. 路由调用 `chat_service.chat()`。
3. `chat_service` 先通过 `role_id` 查角色。
4. 角色不存在时，直接返回 `role_not_found`。
5. 角色存在时，读取角色类型、角色名称和 `kb_id`。
6. 根据 `top_k` 和 `use_rerank` 计算召回数量。
7. 如果角色有 `kb_id`，只查角色知识库；没有 `kb_id` 才走 global 检索。
8. `retriever.search()` 从 Milvus 召回 chunk，当前包含关键词兜底和向量检索。
9. `chat_service` 对召回结果做相关性过滤。
10. 如果开启 rerank，就对过滤后的候选重新排序，最后保留 `top_k` 条。
11. 如果最终没有上下文，跳过 LLM，返回无相关资料的保守回答。
12. 如果有上下文，`prompt_builder` 把角色设定、历史、知识库资料、用户问题拼成 prompt。
13. `llm_service` 调用 mock 或 OpenAI-compatible 大模型。
14. 系统把用户和助手消息写入 Redis。
15. 最终返回 `answer`、`references`、`llm`、`history_used`、`prompt_used` 和 `debug_trace`。

## RAG 为什么要用

短版：

RAG 是为了让回答尽量基于外部知识库，而不是只靠模型记忆。

展开版：

面试可以这样说：

大模型本身可能不知道我们上传的 PDF、公司制度、法律条文或项目知识库内容。RAG 的做法是先检索相关资料，再把资料作为上下文交给大模型。这样有三个好处：第一，知识可以通过上传文档更新，不需要改模型；第二，回答有 `references`，可以看到依据；第三，当检索不到资料时，系统可以保守地说“没有足够依据”，减少乱答。

## Redis 在项目中的作用

短版：

Redis 在这个项目里是短期会话记忆，不是知识库。

展开版：

面试可以这样说：

当前 `memory_service.py` 里有 `get_history`、`add_message` 和 `clear_history`。Redis 的 key 类似 `chat:history:{session_id}`，用 list 保存用户和助手消息，并设置过期时间。需要注意的是，当前 `/chat` 代码为了避免测试里的 `default_session` 污染，没有主动从 Redis 读历史，而是使用请求里传入的 `history`；但回答结束后会调用 `add_message` 把本轮对话写入 Redis。Redis 不可用时，`memory_service` 会吞掉异常，不影响主流程。

## Milvus 在项目中的作用

短版：

Milvus 存的是知识库 chunk 的向量和来源信息，用来按语义相似度检索资料。

展开版：

面试可以这样说：

Milvus 是这个项目的向量数据库。PDF 入库后会被解析、清洗、分块、转 embedding，然后写入 Milvus 的 `rag_chunks` collection。每条记录包含 chunk 文本、文件名、页码、`kb_id`、`doc_id` 和向量。`/chat` 检索时，会把用户问题转成向量，再到 Milvus 里找相似 chunk。如果角色绑定了 `kb_id`，检索表达式会限制只查这个知识库。

## Redis 和 Milvus 的区别

短版：

Redis 管短期对话历史，Milvus 管长期知识库检索。

展开版：

面试可以这样说：

Redis 存的是“这次会话刚聊过什么”，它是按 `session_id` 保存的短期消息列表。Milvus 存的是“知识库里有哪些资料”，它保存文档 chunk 的向量和来源元数据。Redis 不是知识库，Milvus 也不是短期聊天记忆。一个解决多轮上下文问题，一个解决外部资料检索问题。

## Embedding 是什么

短版：

Embedding 就是把文本转成向量，让系统可以计算文本相似度。

展开版：

面试可以这样说：

在 RAG 里，用户问题和文档 chunk 都要变成向量，系统才能用相似度去找相关资料。当前项目的 `app/rag/embedder.py` 是一个本地免网络 embedding，占位实现会生成 768 维向量，方便项目在没有外部 embedding 服务时也能跑通链路。严格说，它更适合演示和测试，真实语义效果需要后续换成正式 embedding 模型，这一点面试时不要夸大。

## Chunk 是什么

短版：

Chunk 是文档切分后的一小段资料，也是 RAG 检索和引用的基本单位。

展开版：

面试可以这样说：

PDF 不能整本直接塞给大模型，所以入库时会先按页解析文本，再清洗，再切成 chunk。当前项目 `chunker.py` 支持固定长度分块和段落分块，`kb_service.upload_pdf()` 里实际用的是段落分块。每个 chunk 会带上 `text`、`file_name`、`page_num`，入库时再补充 `kb_id` 和 `role_id`。后面返回的 `references` 本质上就是最终命中的 chunk 摘要。

## Rerank 是什么

短版：

Rerank 是对第一轮召回结果再排序，不是重新建库，也不是重新检索全库。

展开版：

面试可以这样说：

当前项目里，如果 `use_rerank=true`，`chat_service` 会先召回 `top_k * 3` 条候选，然后调用 `app/rag/reranker.py` 计算 query 和候选文本 embedding 的余弦相似度，按 `rerank_score` 排序，最后保留 `top_k` 条。这里的 rerank 是轻量版，不是独立的 cross-encoder reranker 模型；配置文件里虽然有 `RERANK_MODEL` 字段，但当前代码没有真正加载这个模型，这点需要如实说明。

## `prompt_builder` 是什么

短版：

`prompt_builder` 负责组装发给大模型的 prompt，不负责调用大模型。

展开版：

面试可以这样说：

`app/services/prompt_builder.py` 会根据角色类型加载对应的 prompt 模板，比如 friend、doctor、lawyer、psychologist，然后把角色名称、角色描述、回答规则、历史对话、知识库资料和用户问题放到一个完整 prompt 里。真正调用模型的是 `llm_service.call_llm()`，所以不要把 `prompt_builder` 说成 LLM 调用层。

## References 从哪里来

短版：

`references` 来自最终命中的知识库 chunk，不是大模型生成的。

展开版：

面试可以这样说：

在 `/chat` 链路里，先从 Milvus 召回候选 chunk，再过滤、可选 rerank，得到 `final_cards`。这些 `final_cards` 一方面会进入 prompt，另一方面会被整理成 `references` 返回。每条 reference 包括 `file_name`、`page_num`、`text`、`kb_id` 和 `score`。所以 `references` 是检索链路产生的证据，不是模型自己编出来的来源。

## `answer` 和 `references` 的区别

短版：

`answer` 是模型回答，`references` 是回答时使用的检索资料。

展开版：

面试可以这样说：

`answer` 来自 `llm_service`，是大模型根据 prompt 生成的自然语言结果；`references` 来自 RAG 检索，是系统认为和问题相关、并实际送入 prompt 的资料片段。两者要分开看：回答是否流畅看 `answer`，回答是否有依据看 `references` 和 `debug_trace`。

## `references` 为空怎么排查

面试可以这样说：

我会先看 `debug_trace`，因为它记录了链路关键数字。

1. 看 `decision`：如果是 `role_not_found`，说明角色没查到。
2. 看 `kb_id` 和 `retrieval_scope`：确认角色是否绑定了正确知识库。
3. 看 `raw_retrieved_count`：如果是 0，可能 Milvus 没数据、`kb_id` 不匹配、collection 不存在，或 embedding/检索有问题。
4. 看 `filtered_count`：如果召回有数据但过滤后是 0，说明资料和问题关键词明显不相关。
5. 看 `final_context_count`：如果 rerank 后没有保留资料，要检查 rerank 或 top_k。
6. 看 `evidence_warning`：如果是 `no_references`，说明最终没有引用证据。
7. 再检查 `/kb/upload` 是否真的完成、文档记录里的 `chunk_count` 是否大于 0、Milvus collection `rag_chunks` 是否存在。

## `/health` 和 `debug_trace` 的区别

短版：

`/health` 看服务是否活着，`debug_trace` 看某次 `/chat` 为什么这样回答。

展开版：

面试可以这样说：

当前 `/health` 在 `app/main.py` 里只返回 `{"status": "ok"}`，它是很基础的存活检查，不代表 Redis、Milvus、大模型都正常。`debug_trace` 是 `/chat` 返回体里的诊断信息，会记录角色、`kb_id`、召回数量、过滤数量、最终上下文数量、引用数量、LLM provider、错误等。排查具体 RAG 问题时，看 `debug_trace` 比只看 `/health` 更有用。

## fallback 降级怎么讲

面试可以这样说：

这个项目里的 fallback 要分清楚讲，不能夸大。

第一，Redis 不可用时，`memory_service` 读写都会捕获异常，返回空历史或直接跳过写入，所以不会影响主对话流程。

第二，LLM provider 如果是 `mock`，会走本地 mock 回答；如果配置了 OpenAI-compatible provider，就调外部接口；如果 provider 未知，会回到 `mock_fallback`。如果外部模型调用异常，`llm_service` 会返回 `success=false` 和错误信息。

第三，RAG 没有检索到相关上下文时，当前 `/chat` 会主动跳过 LLM，返回“当前知识库没有检索到相关资料”的回答，避免没有依据还继续编。

第四，Milvus 方面，代码确认的是：如果 collection 不存在，`retriever.search()` 返回空列表。但如果 Milvus 服务本身连接失败，`retriever.py` 里没有完整 try/except 包住连接异常，这个生产级降级需要后续确认或补强，面试时不要说已经完全兜住。

## 项目亮点怎么讲

面试可以这样说：

我会讲五个亮点。

第一，链路分层清楚：路由层、服务编排层、RAG 检索层、LLM 调用层分开。

第二，角色和知识库绑定：角色有 `kb_id` 时只查自己的知识库，不随便 fallback 到 global，避免串知识库。

第三，有保守回答机制：最终上下文为空时跳过 LLM，避免无依据回答。

第四，`references` 和 `debug_trace` 做得比较实用：能看到来源，也能排查召回、过滤、rerank、LLM 调用状态。

第五，有快速测试：`tests/test_chat_fast_mock.py` 不依赖真实 Milvus 和外部模型，能验证主链路、空资料、角色不存在、top_k、rerank 等关键行为。

## 项目不足怎么讲

面试可以这样说：

这个项目目前更像 demo-ready 原型，不是生产级 RAG 平台。主要不足有：第一，当前 embedding 是本地免网络占位实现，真实语义效果需要换正式模型；第二，rerank 是 embedding 余弦相似度重排，不是专门的 reranker 模型；第三，`/chat` 当前只写 Redis，不主动读 Redis 历史，历史主要来自请求参数；第四，Milvus 连接失败的完整降级还需要补强；第五，还没有系统化的 RAG 评测，比如召回率、命中率、答案忠实度评估。

## 面试官问：你这个是不是只是 prompt 拼接？

短版：

不是只做 prompt 拼接，但 prompt 拼接确实是 RAG 的最后一步。

展开版：

面试可以这样说：

如果只是 prompt 拼接，那就是把用户问题和固定模板拼起来直接发给模型。我这个项目前面还有知识库入库和检索链路：PDF 会解析、清洗、分 chunk、embedding、写 Milvus；用户提问时会按 `kb_id` 检索 chunk，做相关性过滤和可选 rerank，再把最终资料交给 `prompt_builder`。所以 prompt_builder 是最后的组装环节，RAG 的关键在于前面的“检索到哪些资料、资料是否相关、引用从哪里来”。

## 面试官问：RAG 能不能彻底解决幻觉？

短版：

不能彻底解决，只能降低幻觉概率，并让回答更可追溯。

展开版：

面试可以这样说：

RAG 不是幻觉消除器。它能把外部知识库资料提供给模型，让模型更容易基于资料回答，也能通过 `references` 让用户检查依据。但如果检索错了、chunk 切得不好、embedding 效果差，或者模型没有严格遵守资料，仍然可能出错。所以我在项目里做了无相关上下文时跳过 LLM、返回空 references、debug_trace 标记证据状态这些设计，本质上是降低风险，而不是保证绝对正确。

## 面试官问：为什么不用微调替代 RAG？

短版：

微调和 RAG 解决的问题不同；这个项目需要外部知识更新和来源追踪，所以用 RAG。

展开版：

面试可以这样说：

如果问题是让模型更会用某种语气或格式，微调可能有价值。但这个项目的核心是让模型基于上传文档、法律条文或角色知识库回答，这类知识经常变化，而且需要返回来源。RAG 更适合这种场景，因为更新知识只需要更新知识库，不需要重新训练模型，而且能返回 `references`。所以在这个项目里，RAG 是在线服务主链路，模型只是在最后负责生成回答。

## 面试官问：为什么不用关键词搜索？

短版：

关键词搜索有用，但只靠关键词容易漏掉语义相近的表达，所以项目把关键词兜底和向量检索结合起来。

展开版：

面试可以这样说：

关键词搜索适合精确词命中，比如法条里的“个人信息”。但用户问题可能换一种说法，完全靠关键词会漏召回。向量检索能处理一定程度的语义相似。当前项目的 `retriever.py` 不是二选一，而是先做关键词兜底，再做 Milvus 向量检索，然后合并、去重、排序。这样对短问题和定义类问题更稳一些。

## 最后总结版话术

面试可以这样说：

总结一下，这个项目我会按“接口、检索、生成、诊断”四个词来讲。接口上，FastAPI 提供 `/chat` 和 `/kb/upload`；检索上，PDF 先分 chunk、转 embedding、写 Milvus，聊天时按角色 `kb_id` 召回资料；生成上，`prompt_builder` 把角色设定、历史和知识库资料组装成 prompt，`llm_service` 调模型生成回答；诊断上，接口返回 `references` 和 `debug_trace`，能看清回答依据和链路状态。

这个项目的重点不是把概念堆满，而是把一条 RAG 应用链路跑清楚：资料怎么进来、问题怎么检索、上下文怎么进 prompt、回答依据怎么返回、出问题怎么排查。
