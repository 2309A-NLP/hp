import argparse
import json
from pathlib import Path


REQUIRED_FIELDS = ("instruction", "input", "output")


def _load_lines(path: Path) -> list[str]:
    if path.suffix.lower() != ".jsonl":
        raise ValueError("Dataset file must use the .jsonl extension.")
    if not path.exists():
        raise FileNotFoundError(f"Dataset file not found: {path}")
    return path.read_text(encoding="utf-8").splitlines()


def validate_dataset(path: Path) -> dict:
    lines = _load_lines(path)
    errors: list[str] = []
    seen: dict[tuple[str, str, str], int] = {}
    sample_count = 0

    for line_number, raw_line in enumerate(lines, start=1):
        if not raw_line.strip():
            errors.append(f"Line {line_number}: empty line is not allowed in jsonl.")
            continue

        try:
            item = json.loads(raw_line)
        except json.JSONDecodeError as exc:
            errors.append(f"Line {line_number}: invalid JSON: {exc.msg}")
            continue

        if not isinstance(item, dict):
            errors.append(f"Line {line_number}: each JSONL row must be an object.")
            continue

        missing = [field for field in REQUIRED_FIELDS if field not in item]
        if missing:
            errors.append(f"Line {line_number}: missing required fields: {', '.join(missing)}")
            continue

        output_value = item.get("output")
        if not isinstance(output_value, str) or not output_value.strip():
            errors.append(f"Line {line_number}: output must be a non-empty string.")
            continue

        key = (
            str(item.get("instruction", "")).strip(),
            str(item.get("input", "")).strip(),
            str(output_value).strip(),
        )
        if key in seen:
            errors.append(f"Line {line_number}: duplicate sample of line {seen[key]}.")
            continue

        seen[key] = line_number
        sample_count += 1

    return {
        "ok": not errors,
        "path": str(path),
        "sample_count": sample_count,
        "error_count": len(errors),
        "errors": errors,
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Validate an Alpaca-style JSONL dataset."
    )
    parser.add_argument("dataset", type=Path, help="Path to a .jsonl dataset file.")
    args = parser.parse_args()

    result = validate_dataset(args.dataset)
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
