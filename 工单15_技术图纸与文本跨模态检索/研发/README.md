# 工单15 研发说明

## 当前交付

- 图文块抽取与文本化
- 图文块入库 `rag_ticket15_cross_modal`
- TopK 检索脚本
- Milvus 链路验证脚本接入

## 当前口径

- 当前可以写“已基于真实招股说明书完成图文块文本化 + Milvus TopK 联调”。
- 不可写成真实跨模态检索完成。

## 运行命令

```bash
python 工单15_技术图纸与文本跨模态检索/研发/cross_modal_demo.py --pdf <招股说明书PDF路径> --collection rag_ticket15_cross_modal
python scripts/run_milvus_validation.py --prospectus1 <招股说明书1.pdf> --prospectus2 <招股说明书2.pdf>
```

## 当前限制

- 仓库当前未内置真实招股说明书 PDF，但已使用附件目录中的真实 PDF 完成图文块检索联调。
- 真实 CLIP/VLM 编码器接入与正式跨模态评测待补。
