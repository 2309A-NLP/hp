# 工单14 PDF质量诊断 - 研发说明

## 核心脚本

`industrial_pdf_repair_demo.py` — PDF 质量诊断演示脚本。

## 核心接口

使用 `LowQualityPDFParser.inspect()` 方法对 PDF 进行质量扫描。

## 输出指标

| 指标 | 说明 |
| --- | --- |
| total_pages | PDF 总页数 |
| avg_chars | 平均每页字符数 |
| scan_like_pages | 扫描件页数 |
| needs_ocr_fallback | 是否需要 OCR 回退 |
| images | 提取的图像资源列表 |

## 运行命令

```bash
python 14_PDF质量诊断/研发/industrial_pdf_repair_demo.py --pdf "招股说明书2.pdf"
```

## 当前限制

仅输出诊断结果，不执行实际 OCR 修复。
