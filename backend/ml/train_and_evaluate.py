"""Standalone CLI script to train, benchmark, and save DevBridge AI's ML models."""

import json
from app.services.risk_model import train_and_save_models


def main() -> None:
    metrics = train_and_save_models()
    print("=== DevBridge AI Sprint Risk Model Evaluation ===")
    print(json.dumps(metrics, indent=2))


if __name__ == "__main__":
    main()
