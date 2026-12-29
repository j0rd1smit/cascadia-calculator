import argparse
import os
import shutil
from pathlib import Path
from typing import Any
from functools import lru_cache

import imagehash
import yaml
from PIL import Image
from dotenv import load_dotenv
from label_studio_sdk._legacy.project import Project

from cascadia_score_calculator.dataset.yolo_segmentation_label import YoloSegmentationLabel
from cascadia_score_calculator.utils.label_studio_utils import get_label_studio_client, get_latest_annotation
from label_studio_sdk import Client
import tqdm

TOTAL_BUCKETS = 1000


def main() -> None:
    args = parse_args()

    ls_client = get_label_studio_client()
    project_name_to_id_mapping = _get_project_name_to_id_mapping(ls_client)
    projects = [ls_client.get_project(project_name_to_id_mapping[project_name]) for project_name in
                args.label_studio_project_names]
    assert len(projects) == len(args.label_studio_project_names), f"Could not find all projects! Only know about: {','.join(project_name_to_id_mapping.keys())} not {','.join(args.label_studio_project_names)}"

    label_names = _get_all_label_names(projects)
    output_folder = args.output_folder

    has_valid_folder = False
    has_train_folder = False
    for project_idx, project in enumerate(projects):

        for task in tqdm.tqdm(project.get_labeled_tasks(), desc=f"Exporting dataset for project {project.get_params()['title']}"):
            annotation = get_latest_annotation(task)

            image_data = task["data"]["image"].replace(os.environ["LABEL_STUDIO_IMAGE_ROOT_URL"], "")

            image_path = args.label_studio_image_storage / image_data
            assert image_path.exists(), f"Image {image_path} does not exist"
            is_train = _is_training_image(image_path, args.train_fraction)

            if is_train:
                has_train_folder = True
                output_bucket_folder = output_folder / "train"
            else:
                has_valid_folder = True
                output_bucket_folder = output_folder / "valid"

            label_folder = output_bucket_folder / "labels"
            label_folder.mkdir(parents=True, exist_ok=True)

            with open(label_folder / f"{image_path.stem}.txt", "a") as f:
                content = _annotations_to_yolo_string(annotation, label_names)
                if content.strip() != "":
                    if project_idx < len(projects) - 1:
                        content += "\n"
                    f.write(content)

            image_folder = output_bucket_folder / "images"
            image_folder.mkdir(parents=True, exist_ok=True)

            image_output_path = image_folder / image_path.name
            if not image_output_path.exists():
                shutil.copy(image_path, image_output_path)

    data_config_path = output_folder / "data.yaml"

    with open(data_config_path, "w") as f:
        yaml.dump(_create_data_config(label_names, has_train_folder, has_valid_folder), f)


def _get_annotation_label_names(project: Project) -> list[str]:
    unique_label_names = set()

    for task in tqdm.tqdm(project.get_labeled_tasks(), desc="Collecting unique label names"):
        annotation = get_latest_annotation(task)
        for result in annotation["result"]:
            polygonlabels = result["value"]["polygonlabels"]
            assert len(polygonlabels) == 1
            unique_label_names.add(polygonlabels[0])

    return list(unique_label_names)


def _annotations_to_yolo_string(annotation: dict[str, Any], label_names: list[str]) -> str:
    lines = []

    for result in annotation["result"]:
        points = tuple((x / 100, y / 100) for x, y in result["value"]["points"])
        polygonlabels = result["value"]["polygonlabels"]
        assert len(polygonlabels) == 1
        label_value = polygonlabels[0]

        yolo_segmentation_label = YoloSegmentationLabel(label_value, points)
        if not yolo_segmentation_label.is_valid():
            print(f"Skipping invalid label project={annotation['project']}, task={annotation['task']}, annotation={annotation['id']}, result={result['id']} label={label_value}")
            continue

        label_idx = label_names.index(label_value)
        line = [f"{label_idx}"]
        for x, y in points:
            line.append(f"{x} {y}")

        lines.append(" ".join(line))

    return "\n".join(lines)


def _is_training_image(image_path: Path, train_fraction: float) -> bool:
    phash = _image_to_hash(image_path)
    bucket_num = _hash_to_bucket(phash)
    return bucket_num < train_fraction * TOTAL_BUCKETS


@lru_cache(maxsize=2048)
def _image_to_hash(image_path):
    # Open the image and compute the perceptual hash
    with Image.open(image_path) as img:
        phash = imagehash.phash(img, hash_size=16, highfreq_factor=8)
        return str(phash)


def _hash_to_bucket(phash):
    # Convert the hash to a number (by interpreting it as a hexadecimal)
    bucket_num = int(phash, 16) % TOTAL_BUCKETS
    return bucket_num


def _create_data_config(label_names: list[str], has_train_folder: bool, has_valid_folder: bool) -> dict[str, Any]:
    data_config_data = {
        "names": label_names,
        "nc": len(label_names),
    }
    if has_train_folder:
        data_config_data["train"] = "../train/images"
    if has_valid_folder:
        data_config_data["val"] = "../valid/images"

    return data_config_data


def _get_project_name_to_id_mapping(ls_client: Client) -> dict[str, int]:
    projects = ls_client.get_projects()
    mapping = {}
    for project in projects:
        name = project.get_params()["title"]
        project_id =  project.get_params()["id"]
        mapping[name] = project_id
    return mapping


def _get_all_label_names(projects: list[Project]) -> list[str]:
    label_names = set()
    for project in projects:
        for label in project.get_params()["parsed_label_config"]["label"]["labels"]:
            label_names.add(label)

    return list(sorted(label_names))


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser()
    parser.add_argument("--output_folder", type=Path, required=True, help="Path to the output folder")
    parser.add_argument("--label_studio_project_names", type=str, nargs="+", required=True,
                        help="Label Studio project names to export")
    parser.add_argument("--label_studio_image_storage", type=Path, required=True,
                        help="Path were Label Studio stores its images")
    parser.add_argument('--train_fraction', type=float, default=0.9)

    args = parser.parse_args()

    assert len(args.label_studio_project_names) > 0, "At least one Label Studio project name should be provided"
    assert args.label_studio_image_storage.exists(), f"Label Studio image storage folder {args.label_studio_image_storage} does not exist"
    assert args.train_fraction > 0 and args.train_fraction < 1, f"Train fraction should be between 0 and 1"

    return args


if __name__ == "__main__":
    load_dotenv()
    main()
