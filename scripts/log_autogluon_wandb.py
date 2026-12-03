"""Zapisuje wyniki eksperymentow AutoGluona w W&B"""

import argparse
import hashlib
import json
import subprocess
from pathlib import Path

import yaml

from asi_project.config import get_contract, load_project_config


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--entity", required=True)
    parser.add_argument("--project", required=True)
    args = parser.parse_args()
    import wandb
    from autogluon.tabular import TabularPredictor

    report_path = Path("data/08_reporting/autogluon_metrics.json")
    results = json.loads(report_path.read_text(encoding="utf-8"))

    params_path = Path("conf/base/parameters_experiments.yml")
    experiments = yaml.safe_load(params_path.read_text(encoding="utf-8"))["autogluon_experiments"]

    data_path = Path("data/01_raw/bank_marketing/bank-full.csv")
    with data_path.open("rb") as data_file:
        fingerprint = hashlib.file_digest(data_file, "sha256").hexdigest()

    git_sha = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    config = load_project_config()
    contract = get_contract(config)

    for name, result in results.items():
        predictor = TabularPredictor.load(result["model_path"])
        with wandb.init(
            entity=args.entity,
            project=args.project,
            name=f"autogluon-{name}",
            job_type="experiment",
            mode="online",
            config={
                "model": name,
                "model_params": experiments[name],
                "decision_threshold": predictor.decision_threshold,
                "dataset": contract.dataset_id,
                "data_mode": "full",
                "target": contract.target,
                "positive_class": contract.positive_class,
                "features": list(config.model_features),
                "split": {
                    "strategy": contract.split_strategy,
                    "test_size": config.test_size,
                    "validation_fraction_of_train": 0.2,
                },
                "git_sha": git_sha,
                "data_fingerprint_sha256": fingerprint,
            },
        ) as run:
            metrics = result["metrics"]
            run.log({key: metrics[key] for key in ("f1", "precision", "recall", "accuracy")})
            print(f"Zapisano autogluon-{name}, ID runu: {run.id}")


if __name__ == "__main__":
    main()
