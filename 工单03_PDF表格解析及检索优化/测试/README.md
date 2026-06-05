# 工单03 测试说明

## 测试目标

- 验证表格解析、Milvus 入库、TopK 检索脚本。
- 验证 `run_milvus_validation.py` 不会回退使用工单 PDF。
- 区分正式业务 PDF 验证与 sample-mode 链路验证。

## 推荐命令

```powershell
python scripts/run_milvus_validation.py --sample-mode
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
```

## 当前状态

- 正式业务 PDF 验证：见 `测试结果.md` 中 formal section。
- sample-mode 链路验证：见 `测试结果.md` 中 sample section。
- 待补：人工验收结论、标准答案整理、检索精度优化。
