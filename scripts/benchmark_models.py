"""Porownuje zapisane modele Sprintu 3 na tym samym zbiorze testowym"""

import argparse
import gc
import json
import pickle
from pathlib import Path
from statistics import median
from time import perf_counter

import pandas as pd

from asi_project.metrics import compute_metrics

BASELINE = "logistic_regression"
MODEL_NAMES = (BASELINE, "lightgbm", "catboost")
BATCH_SIZE = 100
REPEATS = 30


def read_json(path: str) -> dict:
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", choices=MODEL_NAMES)
    parser.add_argument(
        "--prepare",
        action="store_true",
        help="Tworzy osobna kopie AutoGluona do predykcji",
    )
    args = parser.parse_args()
    import psutil
    from autogluon.tabular import TabularPredictor

    from asi_project.pipelines.data_science.split_nodes import (
        prepare_train_test,
        prepare_xy,
    )

    if args.model == BASELINE:
        if args.prepare:
            parser.error("Model regresji jest juz gotowym plikiem .pkl")
        model_path = Path("data/06_models/logistic_model.pkl")
        report = read_json("data/08_reporting/evaluation_metrics.json")
        expected = report["models"][BASELINE]
    else:
        report = read_json("data/08_reporting/autogluon_metrics.json")
        entry = report[args.model]
        source = Path(entry["model_path"])
        model_path = source.with_name(f"{source.name}-deploy")
        if args.prepare:
            predictor = TabularPredictor.load(str(source))
            predictor.clone_for_deployment(str(model_path))
            print(f"kopia do predykcji: {model_path}")
            return
        expected = entry["metrics"]

    process = psutil.Process()
    gc.collect()
    rss_before = process.memory_info().rss

    if args.model == BASELINE:
        with model_path.open("rb") as model_file:
            model = pickle.load(model_file)
    else:
        model = TabularPredictor.load(str(model_path))
        if not model.persist(models="best"):
            raise RuntimeError("AutoGluon nie zaladowal modelu do pamieci")

    rss_after = process.memory_info().rss
    processed = pd.read_csv("data/02_intermediate/processed_data.csv")
    X, y = prepare_xy(processed)
    _, X_test, _, y_test = prepare_train_test(X, y)
    batch = X_test.iloc[:BATCH_SIZE].copy()

    model.predict(batch)
    latencies_ms = []
    for _ in range(REPEATS):
        started = perf_counter()
        model.predict(batch)
        latencies_ms.append((perf_counter() - started) * 1000)

    metrics = compute_metrics(y_test, model.predict(X_test))
    if metrics["confusion_matrix"] != expected["confusion_matrix"]:
        raise RuntimeError("Wynik modelu rozni sie od zapisanego raportu testowego")

    if model_path.is_file():
        size_bytes = model_path.stat().st_size
    else:
        size_bytes = sum(file.stat().st_size for file in model_path.rglob("*") if file.is_file())

    print(f"Model: {args.model}")
    print(f"Plik lub katalog: {model_path}")
    print(f"F1 na {len(X_test)} rekordach: {metrics['f1']:.6f}")
    print(f"Mediana predykcji ({len(batch)} rekordów): {median(latencies_ms):.3f} ms")
    print(f"Rozmiar plików modelu: {size_bytes / 1024:.2f} KiB")
    print(f"RSS przed ładowaniem: {rss_before / 1024**2:.2f} MiB")
    print(f"RSS po załadowaniu: {rss_after / 1024**2:.2f} MiB")
    print(f"Przyrost RSS po załadowaniu: {(rss_after - rss_before) / 1024**2:.2f} MiB")


if __name__ == "__main__":
    main()
