import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from asi_project.config import load_project_config
from asi_project.model import build_baseline_pipeline


def main() -> None:
    parser = argparse.ArgumentParser(description="Zapis baselineu sprintu 2 w W&B")
    parser.add_argument("--entity", required=True, help="Nazwa zespolu w W&B")
    parser.add_argument("--project", required=True, help="Nazwa projektu w W&B")
    args = parser.parse_args()
    import wandb

    report_path = Path("data/08_reporting/evaluation_metrics.json")
    report = json.loads(report_path.read_text(encoding="utf-8"))
    if report["data_mode"] != "full":
        raise SystemExit("Najpierw uruchom kedro run na pelnych danych")

    raw_data_path = Path("data/01_raw/bank_marketing/bank-full.csv")
    with raw_data_path.open("rb") as raw_data:
        fingerprint = hashlib.file_digest(raw_data, "sha256").hexdigest()

    git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    config = load_project_config()
    pipeline = build_baseline_pipeline(config.numeric_features, config.categorical_features)
    metrics = report["models"]["logistic_regression"]

    with wandb.init(
        entity=args.entity,
        project=args.project,
        name="baseline-logistic-regression",
        job_type="baseline",
        mode="online",
        config={
            "model": "logistic_regression",
            "model_params": pipeline.named_steps["classifier"].get_params(),
            "dataset": report["dataset"],
            "data_mode": report["data_mode"],
            "target": report["target"],
            "positive_class": report["positive_class"],
            "features": report["features"],
            "split": report["split"],
            "git_sha": git_sha,
            "data_fingerprint_sha256": fingerprint,
        },
    ) as run:
        run.log(
            {
                "f1": metrics["f1"],
                "recall": metrics["recall"],
                "precision": metrics["precision"],
                "accuracy": metrics["accuracy"],
            }
        )
        print(f"Run W&B: {run.url}")


if __name__ == "__main__":
    main()
