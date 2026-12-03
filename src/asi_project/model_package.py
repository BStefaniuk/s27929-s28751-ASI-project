"""Zapis i odczyt pakietu modelu Bank Marketing."""

from __future__ import annotations

import json
from pathlib import Path
from shutil import copytree
from tempfile import TemporaryDirectory
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from autogluon.tabular import TabularPredictor

REQUIRED_METADATA = {
    "schema_version",
    "model_type",
    "dataset",
    "features",
    "target",
    "positive_class",
    "positive_label",
    "decision_threshold",
    "metrics",
    "git_sha",
    "data_fingerprint_sha256",
    "training_run_id",
    "library_versions",
}


def _validate_metadata(metadata: dict) -> None:
    if not isinstance(metadata, dict):
        raise ValueError("Metadane pakietu muszą być obiektem JSON.")
    missing = REQUIRED_METADATA - metadata.keys()
    if missing:
        raise ValueError(f"Brak pól w metadanych: {', '.join(sorted(missing))}")
    if metadata["schema_version"] != 1:
        raise ValueError("Nieobsługiwana wersja metadanych pakietu.")
    if metadata["model_type"] != "autogluon_lightgbm":
        raise ValueError("Nieobsługiwany typ modelu w pakiecie.")


def save_model_package(
    source_model_dir: str | Path,
    package_dir: str | Path,
    metadata: dict,
) -> Path:
    """Kopiuje gotowy predyktor i zapisuje metadane w nowym pakiecie."""
    source = Path(source_model_dir).resolve()
    destination = Path(package_dir).resolve()
    _validate_metadata(metadata)

    if not (source / "predictor.pkl").is_file():
        raise FileNotFoundError(f"Brak predictor.pkl w {source}")
    if destination.exists():
        raise FileExistsError(f"Pakiet już istnieje: {destination}")
    if destination.is_relative_to(source):
        raise ValueError("Katalog pakietu musi być poza katalogiem modelu źródłowego.")

    destination.parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(dir=destination.parent) as temp_dir:
        staged = Path(temp_dir) / "package"
        copytree(source, staged / "model")
        (staged / "metadata.json").write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2, allow_nan=False) + "\n",
            encoding="utf-8",
        )
        staged.rename(destination)
    return destination


def load_model_package(package_dir: str | Path) -> tuple[TabularPredictor, dict]:
    """Wczytuje predyktor i metadane gotowego pakietu."""
    from autogluon.tabular import TabularPredictor

    package = Path(package_dir)
    metadata = json.loads((package / "metadata.json").read_text(encoding="utf-8"))
    _validate_metadata(metadata)
    model_dir = package / "model"
    if not (model_dir / "predictor.pkl").is_file():
        raise FileNotFoundError(f"Brak predictor.pkl w {model_dir}")
    return TabularPredictor.load(str(model_dir)), metadata
