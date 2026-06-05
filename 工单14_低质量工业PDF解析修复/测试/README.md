# 工单14 测试说明

## 测试目标

- 验证 PDF 质量检测、扫描页判断、OCR fallback 判断。
- 保持口径为诊断验证，不把 OCR 修复效果写成已完成。

## 推荐命令

```powershell
python 工单14_低质量工业PDF解析修复/研发/industrial_pdf_repair_demo.py --pdf <pdf路径>
```

## 当前状态

- 真实附件诊断验证：已完成。
- 真实 OCR 修复：待补。
