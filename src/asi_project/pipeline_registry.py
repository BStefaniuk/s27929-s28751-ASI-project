"""Rejestrowanie pipeline'ów Kedro (Sprint 2).

Po przygotowaniu ``create_pipeline()`` w podpakietach
``data_processing`` oraz ``data_science`` Kedro wykrywa je automatycznie
"""

from kedro.pipeline import Pipeline

from asi_project.pipelines.data_processing import create_pipeline as create_processing_pipeline
from asi_project.pipelines.data_science import create_pipeline as create_science_pipeline
from asi_project.pipelines.data_science.experiment_pipeline import create_experiment_pipeline


def register_pipelines() -> dict[str, Pipeline]:
    data_processing = create_processing_pipeline()
    data_science = create_science_pipeline()

    return {
        "__default__": data_processing + data_science,
        "data_processing": data_processing,
        "data_science": data_science,
        "autogluon_experiments": (
            data_processing
            + data_science.to_nodes("prepare_train_test")
            + create_experiment_pipeline()
        ),
    }
