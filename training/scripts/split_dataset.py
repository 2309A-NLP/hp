import argparse
import json
import random
import sys
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from training.scripts.validate_alpaca_dataset import validate_dataset


def _read_records(path: Path) -> list[dict]:
    result = validate_dataset(path)
    if not result["ok"]:
        raise ValueError(
            "Input dataset failed validation:\n" + "\n".join(result["errors"])
        )

    records = []
    for raw_line in path.read_text(encoding="utf-8").splitlines():
        records.append(json.loads(raw_line))
    return records


def _write_records(path: Path, records: list[dict]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = "\n".join(
        json.dumps(record, ensure_ascii=False) for record in records
    )
    if payload:
        payload += "\n"
    path.write_text(payload, encoding="utf-8")


def split_dataset(
    input_path: Path,
    train_output: Path,
    val_output: Path,
    val_ratio: float = 0.1,
    seed: int = 42,
) -> dict:
    if not 0 < val_ratio < 1:
        raise ValueError("val_ratio must be between 0 and 1.")

    records = _read_records(input_path)
    if len(records) < 2:
        raise ValueError("At least 2 valid records are required to split the dataset.")

    rng = random.Random(seed)
    shuffled = list(records)
    rng.shuffle(shuffled)

    val_count = max(1, round(len(shuffled) * val_ratio))
    train_count = len(shuffled) - val_count
    if train_count <= 0:
        train_count = len(shuffled) - 1
        val_count = 1

    train_records = shuffled[:train_count]
    val_records = shuffled[train_count:]

    _write_records(train_output, train_records)
    _write_records(val_output, val_records)

    return {
        "input_path": str(input_path),
        "train_output": str(train_output),
        "val_output": str(val_output),
        "total_samples": len(shuffled),
        "train_samples": len(train_records),
        "val_samples": len(val_records),
        "val_ratio": val_ratio,
        "seed": seed,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Split an Alpaca-style JSONL dataset into train and validation files."
    )
    parser.add_argument("input_path", type=Path, help="Input .jsonl file.")
    parser.add_argument(
        "--train-output",
        type=Path,
        default=Path("training/datasets/train.jsonl"),
        help="Output path for train.jsonl",
    )
    parser.add_argument(
        "--val-output",
        type=Path,
        default=Path("training/datasets/val.jsonl"),
        help="Output path for val.jsonl",
    )
    parser.add_argument(
        "--val-ratio",
        type=float,
        default=0.1,
        help="Validation split ratio, default 0.1",
    )
    parser.add_argument(
        "--seed",
        type=int,
        default=42,
        help="Random seed for shuffling",
    )
    args = parser.parse_args()

    result = split_dataset(
        input_path=args.input_path,
        train_output=args.train_output,
        val_output=args.val_output,
        val_ratio=args.val_ratio,
        seed=args.seed,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
