# 测试材料

## 测试分类

| 测试类型 | 文件 | 依赖 | 说明 |
|---|---|---|---|
| Fast mock 测试 | `tests/test_chat_fast_mock.py` | 不依赖真实 Milvus / LLM | 验证 `/chat` 主链路关键分支 |
| Integration 测试 | `tests/test_chat_regression.py` | 依赖真实 Milvus、角色数据、LLM 配置 | 验证真实 RAG 链路 |
| Milvus 连接测试 | `tests/test_milvus_connection.py` | 依赖 Milvus 服务 | 验证 Milvus 可连接并返回版本 |

## 测试命令

推荐使用项目统一入口：

```powershell
python dev.py fast
python dev.py milvus
python dev.py integration
python dev.py all
```

直接 pytest：

```powershell
python -m pytest -q tests -m fast -s
python -m pytest -q tests -m milvus -s
python -m pytest -q tests -m integration -s
```

Windows 终端如果遇到 `UnicodeEncodeError`，可临时使用：

```powershell
$env:PYTHONIOENCODING='utf-8'
python dev.py fast
```

## 已有真实测试结果

本次整理过程中的真实本地验收记录：

| 检查项 | 命令 | 真实结果 |
|---|---|---|
| 后端 fast 测试 | `python dev.py fast` | 失败：当前 Windows GBK 控制台无法编码 `app/rag/embedder.py` 打印的 `✅`，在 pytest 收集阶段触发 `UnicodeEncodeError` |
| 后端 fast 测试 UTF-8 复跑 | `$env:PYTHONIOENCODING='utf-8'; python dev.py fast` | 通过：`5 passed, 6 deselected` |
| RAG eval | `python scripts/run_rag_eval.py` | 未运行：当前仓库未发现该脚本 |
| 前端构建 | `npm run build` | 未运行：当前仓库未发现 `package.json` |
| Markdown 可读性 | Python 读取 6 个 README | 通过：`markdown files readable` |

当前代码中可确认的 fast mock 覆盖点：

| 覆盖点 | 对应测试 |
|---|---|
| 法律问题命中 references | `test_fast_mock_law_question_should_answer_with_references` |
| 无关问题跳过 LLM | `test_fast_mock_unrelated_question_should_skip_llm` |
| 角色不存在 | `test_fast_mock_role_not_found` |
| `top_k` 限制 references | `test_fast_mock_top_k_should_limit_references` |
| `use_rerank=true` 时调用 rerank | `test_fast_mock_rerank_true_should_use_rerank` |

## 接口测试建议

| 接口 | 测试重点 | 状态 |
|---|---|---|
| `GET /health` | 服务基础存活 | 可手动补截图 |
| `POST /chat` | answer / references / debug_trace | 可手动补截图 |
| `POST /kb/upload` | PDF 入库、chunk_count | 可手动补截图 |
| `GET /search` | 检索和 rerank 结果 | 可手动补截图 |
| `GET /roles` | 角色和 `kb_id` | 可手动补截图 |

## 测试截图

截图目录：

```text
测试/screenshots/
```

请补充真实运行截图：

- RAG 问答效果。
- 知识库隔离测试。
- pytest 运行结果。
- Milvus 连接结果。
- Swagger 接口测试结果。

> 以下截图需要放入 `测试/screenshots/` 后再取消注释展示。

<!--
![RAG 问答效果](./screenshots/rag-chat.png)
![知识库隔离测试](./screenshots/kb-isolation.png)
![pytest 结果](./screenshots/pytest-result.png)
-->

## 不写入的内容

- 未提供真实截图，所以不展示伪截图。
- 未提供线上部署结果，所以不写线上可用性指标。
- 未发现 RAG eval 脚本，所以不写 RAGAS 或 eval 分数。
