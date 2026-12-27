from __future__ import annotations

from argparse import Namespace
from pathlib import Path

from azure.ai.ml import Input, MLClient, command
from azure.ai.ml.entities import Environment
from azure.identity import DefaultAzureCredential


def main() -> None:
    args = parse_args()

    ml_client = MLClient.from_config(credential=DefaultAzureCredential())
    dataset = ml_client.data.get(args.dataset_name, f"{args.dataset_version}")

    data_path = Input(type="uri_folder", path=f"azureml:{dataset.name}:{dataset.version}")


    command_v = "poetry install"

    if len(args.keep_labels) > 0:
        derived_data_path = f"~/datasets/{args.dataset_name}"
        command_v += " && poetry run python scripts/remap_dataset.py --input_folder ${{inputs.data_path}} --output_folder " + derived_data_path
        for label in args.keep_labels:
            command_v += f" --keep {label}"
    else:
        derived_data_path = "${{inputs.data_path}}"

    command_v += f" && poetry run python scripts/train_yolo.py --data_path {derived_data_path}"
    command_v += f" --task detect"
    command_v += f" --imgsz {args.imgsz}"
    command_v += f" --epochs {args.epochs}"
    command_v += f" --model_size {args.model_size}"
    command_v += f" --close_mosaic_factor {args.close_mosaic_factor}"


    print("Submitting job with command:", command_v)

    job = command(
        inputs={
            "data_path": data_path,
        },
        code=str(Path(__file__).parent.parent.absolute()),
        compute="gpu-cluster" if args.gpu else "cpu-cluster",
        command=command_v,
        environment=get_environment(),
    )

    experiment_name = f"{args.experiment_name}-{args.dataset_name}-cropper"
    if len(args.keep_labels) > 0:
        experiment_name += "-" + "-".join(args.keep_labels)
    ml_client.jobs.create_or_update(job, experiment_name=experiment_name)


def get_environment() -> Environment:
    return Environment(
        image="j0rd1smit/poetry_with_cuda:3_11-latest",
    )


def parse_args() -> Namespace:
    import argparse

    parser = argparse.ArgumentParser(description="Submit a job to Azure ML")
    parser.add_argument("--dataset_name", type=str, required=True)
    parser.add_argument("--dataset_version", type=int, required=True)
    parser.add_argument("--experiment_name", type=str, required=True)
    parser.add_argument("--gpu", action="store_true", default=False)
    parser.add_argument("--imgsz", type=int, required=True, choices=[320, 480, 640, 960])
    parser.add_argument("--keep_label", action="append", dest="keep_labels", type=str, default=[])
    parser.add_argument("--model_size", type=str, required=True, choices=["n", "s", "m", "l", "x"])
    parser.add_argument("--epochs", type=int, required=True)
    parser.add_argument("--close_mosaic_factor", type=float, required=True)

    return parser.parse_args()


if __name__ == "__main__":
    main()
