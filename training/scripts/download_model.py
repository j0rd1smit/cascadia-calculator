import argparse
import os
from pathlib import Path

import mlflow


def main() -> None:
    args = parse_args()
    output_folder = Path(args.output_folder)

    print("Connecting to MLflow...")
    mlflow.set_tracking_uri(os.environ["MLFLOW_TRACKING_URI"])
    client = mlflow.tracking.MlflowClient()
    print(f"Finding latest version of model {args.model}...")

    model = client.get_registered_model(args.model)
    latest_model = model.latest_versions[0]
    model_folder = output_folder / args.model / f"{latest_model.version}"
    model_folder = model_folder.absolute()

    if model_folder.exists():
        print(f"Model {args.model} already exists in {model_folder}. Skipping download.")
        return

    print(f"Downloading model {args.model} to {model_folder}")
    model_folder.mkdir(parents=True, exist_ok=True)
    client.download_artifacts(latest_model.run_id, path="weights/best.pt", dst_path=str(model_folder))




def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Download a model from MLflow")
    parser.add_argument("--model", type=str, required=True)
    parser.add_argument("--output_folder", type=str, required=True)
    return parser.parse_args()

if __name__ == '__main__':
    main()