from __future__ import annotations

# 工单11: Embedding 模型微调训练脚本

import argparse
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from common.utils.file_utils import load_jsonl


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--pairs", required=True)
    parser.add_argument("--output-dir", required=True)
    parser.add_argument("--model-name", default="BAAI/bge-small-zh-v1.5")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    pairs = load_jsonl(args.pairs)
    if args.dry_run:
        print(f"dry_run_pairs={len(pairs)} model={args.model_name}")
        return
    try:
        from sentence_transformers import InputExample, SentenceTransformer, losses
        from torch.utils.data import DataLoader
    except ModuleNotFoundError as exc:
        raise SystemExit("请先安装 sentence-transformers 和 torch，再执行真实训练。") from exc

    model = SentenceTransformer(args.model_name)
    samples = [InputExample(texts=[row["query"], row["positive"]]) for row in pairs]
    loader = DataLoader(samples, batch_size=16, shuffle=True)
    loss = losses.MultipleNegativesRankingLoss(model)
    model.fit(train_objectives=[(loader, loss)], epochs=1, output_path=args.output_dir, show_progress_bar=True)
    print(f"saved_model={args.output_dir}")


if __name__ == "__main__":
    main()
