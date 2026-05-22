import argparse
import csv
import json
from pathlib import Path


REPORT_HEADERS = [
    "experiment_id",
    "base_model",
    "finetune_method",
    "framework",
    "dataset_name",
    "train_samples",
    "val_samples",
    "max_length",
    "learning_rate",
    "epoch",
    "batch_size",
    "gradient_accumulation_steps",
    "lora_rank",
    "lora_alpha",
    "lora_target",
    "gpu_name",
    "gpu_memory_used",
    "gpu_utilization",
    "train_loss",
    "eval_loss",
    "training_time",
    "adapter_size",
    "merged_model_size",
    "test_method",
    "test_result",
    "problems",
    "solutions",
    "conclusion",
]


def build_csv(output_path: Path) -> Path:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with output_path.open("w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(REPORT_HEADERS)
    return output_path


def build_xlsx(output_path: Path) -> Path | None:
    try:
        from openpyxl import Workbook
    except ImportError:
        return None

    workbook = Workbook()
    sheet = workbook.active
    sheet.title = "sft_experiments"
    sheet.append(REPORT_HEADERS)
    workbook.save(output_path)
    return output_path


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Generate a training experiment report template."
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=Path("training/reports/sft_experiment_template.csv"),
        help="CSV output path",
    )
    parser.add_argument(
        "--xlsx",
        action="store_true",
        help="Also generate an XLSX file when openpyxl is available.",
    )
    args = parser.parse_args()

    csv_path = build_csv(args.output)
    result = {
        "csv_created": str(csv_path),
        "headers": REPORT_HEADERS,
    }

    if args.xlsx:
        xlsx_path = args.output.with_suffix(".xlsx")
        created = build_xlsx(xlsx_path)
        result["xlsx_created"] = str(created) if created else None
        result["xlsx_supported"] = created is not None

    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
