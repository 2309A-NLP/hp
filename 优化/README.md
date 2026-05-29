# 优化材料

## 优化背景

RAG 系统常见问题包括：召回不到资料、召回资料不相关、不同角色串知识库、无依据时模型乱答、Redis 或外部模型异常导致主流程中断。本项目当前已经实现了一部分工程化优化，另有一些适合后续展示但尚未落地的优化点。

## 优化点总表

| 优化点 | 问题 | 方案 | 涉及模块 | 验证方式 |
|---|---|---|---|---|
| 角色知识库隔离 | 不同角色可能串用资料 | 角色有 `kb_id` 时只查对应知识库 | `app/services/chat_service.py`, `app/rag/retriever.py` | fast/integration 测试检查 `retrieval_scope=role_kb` |
| 关键词兜底召回 | 短问题、定义类问题向量召回不稳定 | 先做关键词兜底，再做向量检索 | `app/rag/retriever.py` | `/search` 或 `/chat` 观察 `references` |
| 相关性过滤 | 召回结果可能和问题明显无关 | 根据 query 关键词过滤明显无关 chunk | `app/services/chat_service.py` | 无关问题应走 `no_relevant_context` |
| RAG 检索质量门控 | 无上下文仍调用 LLM 容易乱答 | `final_context_count == 0` 时跳过 LLM | `app/services/chat_service.py` | fast 测试 `test_fast_mock_unrelated_question_should_skip_llm` |
| Rerank score 使用 | 第一轮召回顺序不一定最适合 prompt | 开启 rerank 时多召回并按余弦相似度重排 | `app/rag/reranker.py`, `app/services/chat_service.py` | fast 测试 `test_fast_mock_rerank_true_should_use_rerank` |
| Evidence debug | 只看有没有 references 不够 | 统计 max/min/avg evidence score 和 warning | `app/services/chat_service.py` | 观察 `debug_trace.evidence_warning` |
| Redis 异常降级 | Redis 不可用可能阻断对话 | Redis 读写异常直接返回空或跳过 | `app/services/memory_service.py` | 手动关闭 Redis 后测试主流程 |
| LLM provider 降级 | 外部 LLM 未配置或失败 | 支持 mock、mock_fallback、错误返回 | `app/services/llm_service.py` | 修改 `.env` 或 mock 测试 |
| Query Rewrite | 用户问题表达不稳定 | 建议补充独立 rewrite 模块 | 待补充 | 待补充 eval |
| 流式响应体验优化 | 长回答等待时间长 | 建议补充 `/chat/stream` | 待补充 | 待补充截图/接口测试 |
| 前端交互优化 | 当前无真实前端源码 | 建议补充聊天 UI、引用展开、debug 面板 | 待补充 | 待补充截图 |

## 已实现优化说明

### 1. 角色和知识库隔离

优化前问题：

```text
如果角色不限制知识库范围，法律角色可能查到医学资料，导致答非所问。
```

优化后方案：

```text
chat_service 根据 role.kb_id 调用 retriever.search(query, top_k, kb_id)。
retriever 生成 Milvus expr：kb_id == "..."
```

### 2. 低质量检索降级

优化前问题：

```text
没有相关资料时继续调用 LLM，容易产生无依据回答。
```

优化后方案：

```text
final_context_count == 0 时跳过 LLM，
返回 no_relevant_context，
references=[]，
provider=skipped。
```

### 3. Rerank 重排

优化前问题：

```text
第一轮召回结果可能不适合作为最终 prompt 上下文。
```

优化后方案：

```text
use_rerank=true 时先召回 top_k * 3，
再计算 query 和候选 chunk 的余弦相似度，
按 rerank_score 取 top_k。
```

注意：

```text
当前是轻量余弦 rerank，不是生产级 cross-encoder reranker。
```

## 建议后续优化

- 接入真实 BGE embedding 或其他正式 embedding 服务。
- 接入独立 reranker 模型。
- 增加 Query Rewrite。
- 增加 RAG eval 脚本，评估召回率、引用命中率、答案忠实度。
- 增加 `/chat/stream` 流式输出。
- 增加前端引用展示和 debug 面板。
- 补充 Nginx、Redis、backend 的完整 docker-compose。

