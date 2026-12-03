"""Pipeline treningu i ewaluacji eksperymentów AutoGluona"""

from kedro.pipeline import Pipeline, node, pipeline

from .autogluon_nodes import evaluate_autogluon, train_autogluon


def create_experiment_pipeline() -> Pipeline:
    return pipeline(
        [
            node(
                func=train_autogluon,
                inputs=["X_train", "y_train", "params:autogluon_experiments"],
                outputs="autogluon_model_paths",
                name="train_autogluon",
            ),
            node(
                func=evaluate_autogluon,
                inputs=["autogluon_model_paths", "X_test", "y_test"],
                outputs="autogluon_metrics",
                name="evaluate_autogluon",
            ),
        ]
    )
