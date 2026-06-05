# 工单15 测试说明

## 测试目标

- 验证图文块文本化、Milvus 入库、TopK 检索。
- 区分正式业务 PDF 验证与 sample-mode 链路验证。
- 明确当前不是视觉编码器驱动的真实跨模态检索。

## 推荐命令

```powershell
python scripts/run_milvus_validation.py --sample-mode
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
```

## 当前状态

- 正式业务 PDF 验证：见 `测试结果.md` 中 formal section。
- sample-mode 链路验证：见 `测试结果.md` 中 sample section。
- 待补：真实视觉编码器、正式跨模态评测。
