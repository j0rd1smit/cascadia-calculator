from __future__ import annotations

import os
from argparse import ArgumentParser, Namespace
from pathlib import Path

import yaml
from dotenv import load_dotenv
from roboflow import Roboflow


def main() -> None:
    args = parse_args()

    rf = Roboflow(api_key=os.environ["ROBOFLOW_API_KEY"])
    workspace_name = args.workspace_name
    project_name = args.project_name
    format = args.format
    version = args.version
    output_dir = args.output

    if output_dir.is_file():
        raise ValueError(f"Output directory {output_dir} is a file")
    if not output_dir.exists():
        output_dir.mkdir(parents=True)

    print(f"Downloading dataset from Roboflow workspace {workspace_name}, project {project_name}, version {version}")
    project = rf.workspace(workspace_name).project(project_name)

    dataset = project.version(version).download(format, location=str(output_dir), overwrite=True)
    print(f"Downloaded dataset to {dataset.location}")
    _fix_yaml(Path(dataset.location) / "data.yaml")


def _fix_yaml(dataset_yaml_path: Path) -> None:
    with open(dataset_yaml_path, "r") as file:
        data = yaml.safe_load(file)

    for dataset_type in ["train", "val", "test"]:
        assert dataset_type in data, f"Unknown key in data: {dataset_type}"

    data["train"] = "../train/images"
    data["val"] = "../valid/images"

    for dataset_type in ["train", "val"]:
        dataset_folder = dataset_yaml_path / data[dataset_type]
        dataset_folder = dataset_folder.resolve()
        assert dataset_folder.exists(), f"Path {dataset_folder} does not exist"
        assert dataset_folder.is_dir(), f"Path {dataset_folder} is not a directory"

    with open(dataset_yaml_path, "w") as file:
        yaml.dump(data, file)


def parse_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument(
        "--output",
        type=Path,
        required=True,
    )
    parser.add_argument(
        "--workspace_name",
        type=str,
        default="cascadia",
    )
    parser.add_argument(
        "--project_name",
        type=str,
        default="cascadia",
    )
    parser.add_argument(
        "--format",
        type=str,
        default="yolov8",
    )
    parser.add_argument(
        "--version",
        type=int,
        required=True,
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        default=False,
    )
    return parser.parse_args()


if __name__ == "__main__":
    load_dotenv()
    main()
