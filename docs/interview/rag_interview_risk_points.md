# RAG 面试高风险说错点

## 01. 不要说 RAG 完全解决幻觉

错误说法：

用了 RAG 之后模型就不会幻觉。

正确说法：

面试可以这样说：RAG 只能降低幻觉概率，并让回答更可追溯。检索错、chunk 质量差、embedding 效果不好、模型没有遵守资料，都可能导致错误。

## 02. 不要说 references 是大模型生成的

错误说法：

模型回答后自动生成 references。

正确说法：

面试可以这样说：`references` 来自检索、过滤、可选 rerank 后的 `final_cards`，是系统从知识库 chunk 里整理出来的来源，不是大模型自己编的。

## 03. 不要混淆 Redis 和 Milvus

错误说法：

Redis 和 Milvus 都是存知识的。

正确说法：

面试可以这样说：Redis 存短期会话消息，Milvus 存知识库 chunk 的向量和来源信息。一个是会话记忆，一个是向量检索。

## 04. 不要说 Redis 是知识库

错误说法：

项目知识库放在 Redis。

正确说法：

面试可以这样说：知识库 chunk 和向量在 Milvus，Redis 只是按 `session_id` 记录短期聊天历史。

## 05. 不要说 Milvus 管短期记忆

错误说法：

聊天历史存在 Milvus。

正确说法：

面试可以这样说：Milvus 负责文档资料检索，不负责短期对话历史。短期历史由 Redis 的 `chat:history:{session_id}` 管。

## 06. 不要说 fallback 是生产级记忆方案

错误说法：

Redis 挂了也有完整记忆方案。

正确说法：

面试可以这样说：Redis 不可用时，代码会返回空历史或跳过写入，保证主流程不被阻断。但这只是降级，不是完整的生产级记忆替代方案。

## 07. 不要说 rerank 是重新检索

错误说法：

rerank 会重新去 Milvus 检索一遍。

正确说法：

面试可以这样说：rerank 是对已经召回的候选 chunk 再排序。当前实现会计算 query 和候选文本 embedding 的余弦相似度，然后保留 top_n。

## 08. 不要把微调和 RAG 混为一谈

错误说法：

这个 RAG 项目就是通过微调训练出来的。

正确说法：

面试可以这样说：当前项目主链路是在线 RAG 服务，不是训练项目。它通过检索知识库资料增强回答，模型调用在 `llm_service` 层。

## 09. 不要说微调的是 RAG 项目

错误说法：

我们微调了 FastAPI、Redis、Milvus 这套 RAG 系统。

正确说法：

面试可以这样说：RAG 应用代码不是被微调的对象。即使后续替换模型，也是在 LLM 调用层接入不同模型，RAG 检索和服务链路仍然是应用系统。

## 10. 不要把 `prompt_builder` 说成 LLM 调用层

错误说法：

`prompt_builder` 调大模型。

正确说法：

面试可以这样说：`prompt_builder` 只负责组装 prompt，真正调用模型的是 `llm_service.call_llm()`。

## 11. 不要说当前 `/chat` 会主动读取 Redis 历史

错误说法：

每次 `/chat` 都先从 Redis 读取历史。

正确说法：

面试可以这样说：`memory_service` 提供了 `get_history`，但当前 `chat_service` 为了避免测试会话污染，没有主动读 Redis，而是使用请求里的 `history`，回答结束后写入 Redis。

## 12. 不要说 Milvus 全部故障都已优雅降级

错误说法：

Milvus 挂了也一定正常返回空 references。

正确说法：

面试可以这样说：代码确认的是 collection 不存在会返回空列表；但 Milvus 服务连接失败时，`retriever.py` 没有完整 try/except 包住连接异常，这块需要后续确认和补强。

## 13. 不要把当前 embedding 夸成生产级语义模型

错误说法：

项目已经用了很强的 embedding 模型。

正确说法：

面试可以这样说：当前 `embedder.py` 是本地免网络占位实现，输出 768 维向量，用于跑通链路；真实语义检索效果需要后续替换正式 embedding 模型。

## 14. 不要说当前 rerank 使用了专门 reranker 模型

错误说法：

项目已经接入 BGE reranker。

正确说法：

面试可以这样说：配置里有 `RERANK_MODEL` 字段，但当前 `reranker.py` 实际是用 embedding 余弦相似度重排，没有加载独立 reranker 模型。

## 15. 不要说 references 为空就一定是错误

错误说法：

references 为空说明系统坏了。

正确说法：

面试可以这样说：references 为空可能是正常保守分支，比如角色不存在、知识库没有命中、过滤后无相关资料，或问题和知识库不相关。要看 `debug_trace.decision` 和各项 count。

## 16. 不要说 `/health` 是全链路健康检查

错误说法：

`/health` 成功说明 Redis、Milvus、LLM 都正常。

正确说法：

面试可以这样说：当前 `/health` 只返回 `status: ok`，说明 FastAPI 基础服务活着。具体 RAG 链路要看 `/chat` 的 `debug_trace` 或运行对应测试。

## 17. 不要说无资料时会让模型自由发挥

错误说法：

检索不到资料时就让模型自己答。

正确说法：

面试可以这样说：当前 `chat_service` 在 `final_context_count == 0` 时会跳过 LLM，返回知识库无相关资料，`provider` 是 `skipped`。

## 18. 不要说项目支持所有文档格式

错误说法：

知识库可以上传任意文件。

正确说法：

面试可以这样说：当前 `/kb/upload` 明确只支持 PDF，并限制 5MB。其他格式属于后续扩展方向。

## 19. 不要说项目已经有完整 BM25 混合检索

错误说法：

项目用了 BM25 加向量混合检索。

正确说法：

面试可以这样说：当前是关键词兜底加向量检索，不是完整 BM25。后续可以扩展成更标准的 hybrid search。

## 20. 不要说 `answer` 就等于资料原文

错误说法：

answer 是直接从文档复制出来的。

正确说法：

面试可以这样说：`answer` 是 LLM 根据 prompt 生成的自然语言回答，`references` 才是检索出来的资料片段。两者有关联，但不是同一个字段。
