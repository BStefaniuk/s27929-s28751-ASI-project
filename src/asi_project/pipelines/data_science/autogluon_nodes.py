from math import ceil
from pathlib import Path
from tempfile import mkdtemp

import pandas as pd

from asi_project.metrics import compute_metrics


def train_autogluon(
    X_train: pd.DataFrame,
    y_train: pd.Series,
    experiments: dict,
) -> dict[str, str]:
    """Trenuje warianty AutoGluona i zwraca scieżki do zapisanych modeli"""
    from autogluon.tabular import TabularPredictor

    training_data = X_train.assign(y=y_train)
    validation_size = ceil(len(training_data) * 0.2)
    cut = len(training_data) - validation_size
    fit_data = training_data.iloc[:cut]
    validation_data = training_data.iloc[cut:]

    if fit_data["y"].nunique() != 2 or validation_data["y"].nunique() != 2:
        raise ValueError("Trening i walidacja AutoGluona muszą zawierac obie klasy")

    models_dir = Path("data/06_models/autogluon")
    models_dir.mkdir(parents=True, exist_ok=True)
    run_dir = Path(mkdtemp(prefix="run-", dir=models_dir))
    model_paths = {}

    for name, config in experiments.items():
        model_path = run_dir / name
        predictor = TabularPredictor(
            label="y",
            problem_type="binary",
            positive_class=1,
            eval_metric="f1",
            path=str(model_path),
        )
        predictor.fit(
            train_data=fit_data,
            tuning_data=validation_data,
            time_limit=config["time_limit"],
            hyperparameters=config["hyperparameters"],
            fit_weighted_ensemble=False,
        )
        model_paths[name] = str(model_path)

    return model_paths


def evaluate_autogluon(
    model_paths: dict[str, str],
    X_test: pd.DataFrame,
    y_test: pd.Series,
) -> dict[str, dict]:
    """Wczytuje zapisane modele i ocenia je na zbiorze testowym"""
    from autogluon.tabular import TabularPredictor

    results = {}
    for name, model_path in model_paths.items():
        predictor = TabularPredictor.load(model_path)
        predictions = predictor.predict(X_test)
        results[name] = {
            "model_path": model_path,
            "metrics": compute_metrics(y_test, predictions),
        }
    return results
