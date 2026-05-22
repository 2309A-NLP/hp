# Training Module

This directory adds a small, self-contained SFT/LoRA/QLoRA experiment management module to the RAG Roleplay System project.

Important boundary:

- SFT fine-tunes a base model, not the FastAPI application itself.
- The existing RAG application remains the serving layer.
- After fine-tuning, you swap the model used by the LLM calling layer.
- Redis, Milvus, prompt building, references, and `/chat` response structure do not become training targets.

## Directory layout

```text
training/
  datasets/
  configs/
  scripts/
  reports/
  outputs/
```

## Dataset format

All training samples use Alpaca-style JSONL:

```json
{"instruction": "...", "input": "...", "output": "..."}
```

Required fields:

- `instruction`
- `input`
- `output`

Recommended workflow:

1. Start from `training/datasets/sample_alpaca.jsonl`
2. Validate the raw dataset
3. Split into train/validation sets
4. Run LoRA or QLoRA with a framework such as LLaMA-Factory or ms-swift
5. Record the experiment in the training report
6. Compare the base model and fine-tuned model before switching the serving model

## Commands

Validate a dataset:

```powershell
python training/scripts/validate_alpaca_dataset.py training/datasets/sample_alpaca.jsonl
```

Split a dataset:

```powershell
python training/scripts/split_dataset.py training/datasets/sample_alpaca.jsonl --train-output training/datasets/train.jsonl --val-output training/datasets/val.jsonl --val-ratio 0.1 --seed 42
```

Generate a training report template:

```powershell
python training/scripts/build_training_report.py --output training/reports/sft_experiment_template.csv
```

Optional XLSX output when `openpyxl` is available:

```powershell
python training/scripts/build_training_report.py --output training/reports/sft_experiment_template.csv --xlsx
```

Estimate rough LoRA or QLoRA memory:

```powershell
python training/scripts/estimate_lora_memory.py --model-size-b 7 --precision int4 --batch-size 1 --seq-len 2048 --gradient-accumulation-steps 8 --lora-rank 8
```

## Monitoring during training

During training, watch these signals together instead of relying on one number:

1. GPU memory usage in `nvidia-smi`
2. GPU utilization
3. `train_loss`
4. `eval_loss`
5. Checkpoint size
6. Adapter size
7. Merged model size
8. Training time
9. Test-set or validation-set quality

## Evaluation notes

Do not judge the run by loss alone.

1. Keep a held-out validation or test split, usually 5% to 10%
2. Compare the base model and the fine-tuned model on the same prompts
3. Consider BLEU, ROUGE, cosine similarity, and human evaluation
4. For open-ended QA, BLEU alone is not enough
5. Check for catastrophic forgetting
6. Check for overfitting

## RAG boundary

The current RAG app flow stays the same:

`user question -> Redis history -> Milvus retrieval -> prompt_builder -> LLM -> answer/references`

After SFT, only the model used inside the LLM calling layer changes:

`user question -> Redis history -> Milvus retrieval -> prompt_builder -> fine-tuned model -> answer/references`

Notes:

- `references` still come from retrieval results
- SFT improves domain style, response format, role consistency, and answer stability
- RAG handles fresh knowledge, private documents, retrieval grounding, and source references

See also:

- [docs/sft_rag_integration.md](../docs/sft_rag_integration.md)
- [docs/sft_common_problems.md](../docs/sft_common_problems.md)

## Memory estimate note

The output of `estimate_lora_memory.py` is only a rough estimate, not an exact measurement.

- Real GPU memory usage depends on model internals, tokenizer behavior, framework implementation, optimizer, gradient checkpointing, padding, and runtime kernels
- Always use `nvidia-smi` and actual training logs as the final source of truth
