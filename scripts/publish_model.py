"""Publikuje sprawdzony pakiet Bank Marketing w W&B."""

import argparse
from pathlib import Path

from asi_project.model_package import load_model_package


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", required=True, type=Path)
    parser.add_argument("--entity", required=True)
    parser.add_argument("--project", required=True)
    args = parser.parse_args()

    import wandb

    _, metadata = load_model_package(args.package)

    with wandb.init(
        entity=args.entity,
        project=args.project,
        job_type="publish-model",
        name="publish-bank-marketing-lightgbm",
        mode="online",
        config={
            "training_run_id": metadata["training_run_id"],
            "training_git_sha": metadata["git_sha"],
        },
    ) as run:
        artifact = wandb.Artifact("bank-marketing-model", type="model")
        artifact.add_file(str(args.package / "metadata.json"), name="metadata.json")
        artifact.add_dir(str(args.package / "model"), name="model")

        published = run.log_artifact(artifact, aliases=["production"]).wait()
        print(f"Opublikowana wersja: {published.qualified_name}")
        print(f"Aliasy: {', '.join(published.aliases)}")


if __name__ == "__main__":
    main()
