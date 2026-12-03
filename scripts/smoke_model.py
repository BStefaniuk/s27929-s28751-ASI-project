"""Pobiera pakiet modelu z W&B i sprawdza pięć predykcji."""

import argparse
import json
from math import isclose
from pathlib import Path
from tempfile import TemporaryDirectory

import pandas as pd

from asi_project.data import normalize_input
from asi_project.model_package import load_model_package


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--artifact", required=True)
    parser.add_argument("--sample", required=True, type=Path)
    args = parser.parse_args()

    import wandb

    artifact = wandb.Api().artifact(args.artifact, type="model")

    with TemporaryDirectory() as download_dir:
        package_dir = artifact.download(root=download_dir)
        model, metadata = load_model_package(package_dir)

        if not isclose(model.decision_threshold, metadata["decision_threshold"]):
            raise RuntimeError("Próg predyktora różni się od progu w metadanych.")

        sample = pd.read_csv(args.sample).head(5)
        X = normalize_input(sample).loc[:, metadata["features"]]
        labels = model.predict(X)
        probabilities = model.predict_proba(X)[metadata["positive_label"]]

        if len(labels) != 5 or len(probabilities) != 5:
            raise RuntimeError("Oczekiwano dokładnie pięciu predykcji.")
        if not labels.isin([0, 1]).all() or not probabilities.between(0, 1).all():
            raise RuntimeError("Niepoprawne etykiety lub prawdopodobieństwa.")

        predictions = [
            {
                "label": int(label),
                "positive_probability": float(probability),
                "model_version": artifact.version,
            }
            for label, probability in zip(labels, probabilities, strict=True)
        ]

    print(f"Artefakt: {artifact.qualified_name}")
    print(f"Run treningowy: {metadata['training_run_id']}")
    print(json.dumps(predictions, indent=2))
    print("OK — pobrano artefakt, wczytano model i sprawdzono 5 predykcji.")


if __name__ == "__main__":
    main()
