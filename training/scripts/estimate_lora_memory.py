import argparse
import json


PRECISION_BYTES = {
    "fp16": 2.0,
    "bf16": 2.0,
    "int4": 0.5,
}


def estimate_memory_gb(
    model_size_b: float,
    precision: str,
    batch_size: int,
    seq_len: int,
    gradient_accumulation_steps: int,
    lora_rank: int,
) -> dict:
    if precision not in PRECISION_BYTES:
        raise ValueError(f"Unsupported precision: {precision}")

    bytes_per_param = PRECISION_BYTES[precision]
    base_weight_gb = model_size_b * 1_000_000_000 * bytes_per_param / (1024 ** 3)

    activation_multiplier = 1.0 if precision in {"fp16", "bf16"} else 0.75
    activation_gb = (
        max(model_size_b, 0.5)
        * batch_size
        * max(seq_len, 1)
        / 2048
        * 0.12
        * activation_multiplier
    )

    accumulation_gb = max(gradient_accumulation_steps - 1, 0) * activation_gb * 0.05
    lora_gb = max(lora_rank, 1) / 8 * max(model_size_b, 0.5) * 0.03

    if precision == "int4":
        optimizer_and_quant_gb = base_weight_gb * 0.35 + lora_gb * 2.0
    else:
        optimizer_and_quant_gb = base_weight_gb * 0.25 + lora_gb * 2.0

    estimated_total_gb = base_weight_gb + activation_gb + accumulation_gb + lora_gb + optimizer_and_quant_gb
    recommended_gpu_gb = round(estimated_total_gb * 1.2, 2)

    return {
        "model_size_b": model_size_b,
        "precision": precision,
        "batch_size": batch_size,
        "seq_len": seq_len,
        "gradient_accumulation_steps": gradient_accumulation_steps,
        "lora_rank": lora_rank,
        "base_weight_gb": round(base_weight_gb, 2),
        "activation_gb": round(activation_gb, 2),
        "accumulation_overhead_gb": round(accumulation_gb, 2),
        "lora_overhead_gb": round(lora_gb, 2),
        "optimizer_and_quant_overhead_gb": round(optimizer_and_quant_gb, 2),
        "estimated_total_gb": round(estimated_total_gb, 2),
        "recommended_gpu_memory_gb": recommended_gpu_gb,
        "note": "This is a rough estimate only. Use nvidia-smi and real training logs as the final reference.",
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Roughly estimate LoRA or QLoRA training GPU memory."
    )
    parser.add_argument("--model-size-b", type=float, required=True, help="Base model size in billions of parameters, for example 0.6, 7, or 8")
    parser.add_argument("--precision", choices=sorted(PRECISION_BYTES.keys()), required=True)
    parser.add_argument("--batch-size", type=int, required=True)
    parser.add_argument("--seq-len", type=int, required=True)
    parser.add_argument("--gradient-accumulation-steps", type=int, required=True)
    parser.add_argument("--lora-rank", type=int, required=True)
    args = parser.parse_args()

    result = estimate_memory_gb(
        model_size_b=args.model_size_b,
        precision=args.precision,
        batch_size=args.batch_size,
        seq_len=args.seq_len,
        gradient_accumulation_steps=args.gradient_accumulation_steps,
        lora_rank=args.lora_rank,
    )
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
