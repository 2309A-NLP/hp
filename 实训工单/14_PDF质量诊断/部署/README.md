# 工单14 PDF质量诊断 - 部署说明

## 环境要求

- Python 3.11+
- 依赖包：见 `requirements.txt`

## 运行命令

```bash
python 14_PDF质量诊断/研发/industrial_pdf_repair_demo.py --pdf "招股说明书2.pdf"
```

## 输出说明

运行后将输出 PDF 质量诊断报告，包括总页数、平均字符数、
扫描页判断、OCR fallback 决策和图像提取结果。

## 当前说明

- 本部署仅用于质量诊断演示。
- 不包含实际 OCR 修复能力。
- 如需测试其他 PDF，替换 `--pdf` 参数即可。
