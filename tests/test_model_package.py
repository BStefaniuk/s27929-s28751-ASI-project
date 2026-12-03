"""Testy lokalnego zapisu i odczytu pakietu modelu."""

import json
from pathlib import Path

import pandas as pd
import pytest

from asi_project.model_package import load_model_package, save_model_package


@pytest.fixture
def metadata():
    return {
        "schema_version": 1,
        "model_type": "autogluon_lightgbm",
        "dataset": "bank_marketing",
        "features": ["age"],
        "target": "y",
        "positive_class": "yes",
        "positive_label": 1,
        "decision_threshold": 0.05,
        "metrics": {"f1": 0.42},
        "git_sha": "a" * 40,
        "data_fingerprint_sha256": "b" * 64,
        "training_run_id": "test-run",
        "library_versions": {"autogluon.tabular": "1.6.3"},
    }


def test_package_roundtrip_and_prediction(tmp_path, monkeypatch, metadata):
    from autogluon.tabular import TabularPredictor

    source = tmp_path / "source"
    source.mkdir()
    (source / "predictor.pkl").write_bytes(b"test-predictor")
    (source / "metadata.json").write_text('{"internal": true}', encoding="utf-8")

    class TestPredictor:
        def predict(self, frame):
            return frame["age"].ge(40).astype(int)

    def fake_load(path):
        model_dir = Path(path)
        assert model_dir == tmp_path.resolve() / "package" / "model"
        assert (model_dir / "predictor.pkl").read_bytes() == b"test-predictor"
        internal = json.loads((model_dir / "metadata.json").read_text(encoding="utf-8"))
        assert internal == {"internal": True}
        return TestPredictor()

    monkeypatch.setattr(TabularPredictor, "load", staticmethod(fake_load))

    package = save_model_package(source, tmp_path / "package", metadata)
    model, loaded_metadata = load_model_package(package)

    assert loaded_metadata == metadata
    assert model.predict(pd.DataFrame({"age": [25, 50]})).tolist() == [0, 1]


def test_load_rejects_missing_metadata_field(tmp_path, metadata):
    metadata.pop("git_sha")
    (tmp_path / "metadata.json").write_text(json.dumps(metadata), encoding="utf-8")

    with pytest.raises(ValueError, match="git_sha"):
        load_model_package(tmp_path)
