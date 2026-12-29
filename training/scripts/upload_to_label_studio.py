import argparse
import shutil
from pathlib import Path
from typing import Iterable

import imagehash
import tqdm
from dotenv import load_dotenv
from PIL import Image
from label_studio_sdk._legacy.project import Project

from cascadia_score_calculator.dataset.yolo_dataset import YoloDataset
from cascadia_score_calculator.utils.label_studio_utils import get_label_studio_client

EXTS = ['jpg', 'jpeg', 'png']


def main() -> None:
    args = parse_args()

    ls_client = get_label_studio_client()

    datasets = YoloDataset.from_yaml(args.data_yaml_path)
    if len(datasets) == 0:
        raise ValueError(f"No datasets found in {args.data_yaml_path}")

    check_for_duplicate_images(datasets.values(), args.image_storage_path)

    for dataset_type, dataset in datasets.items():
        for i in tqdm.trange(len(dataset), desc=f"Uploading images of {dataset_type} dataset"):
            image_path = dataset.image_paths[i]

            image_output_path = args.image_storage_path / image_path.name

            shutil.copy(image_path, image_output_path)

    # need since we are manually uploading images to mounted volume
    # This triggers the registration of the images in the storage
    # Same image can upload as many times as needed,
    # it will not change the ID or result in duplicate images
    for project in tqdm.tqdm(ls_client.get_projects(), desc="Syncing image storage"):
        sync_image_storage(project)

    for dataset_type, dataset in datasets.items():
        type_label = "predictions" if args.is_prediction else "annotations"
        for i in tqdm.trange(len(dataset), desc=f"Uploading {type_label} of {dataset_type} dataset"):
            item = dataset[i]
            labels = item['labels']
            image_name = item['image_path'].name

            results = []
            for label in labels:
                if not label.is_valid():
                    print(f"Skipping invalid label {label.label} for {image_name}")

                results.append({
                    "value": {
                        "points": [(x * 100, y * 100) for x, y in label.polygon],
                        "closed": True,
                        "polygonlabels": [label.label.lower()]
                    },
                    "model_version": "1.0.0",
                    "model": "cascade_score_calculator",
                    "score": 1.0,
                    "from_name": "label",
                    "to_name": "image",
                    "type": "polygonlabels"
                })


            for project in ls_client.get_projects():
                project_labels = get_project_labels(project)

                upload_results = [result for result in results if result["value"]["polygonlabels"][0] in project_labels]

                if len(upload_results) == 0:
                    continue

                if args.is_prediction:
                    project.create_prediction(
                        task_id=get_task_id_for_image_name(project, image_name),
                        result=upload_results,
                        score=1.0,
                        model_version="1.0.0",
                    )
                else:
                    project.create_annotation(
                        task_id=get_task_id_for_image_name(project, image_name),
                        result=upload_results
                    )


def sync_image_storage(project: Project) -> None:
    for import_storage in project.get_import_storages():
        project.sync_storage(storage_id=import_storage["id"], storage_type=import_storage["type"])


def get_task_id_for_image_name(project: Project, image_name: str) -> int:
    tasks = project.get_tasks()
    for task in tasks:
        if Path(task["data"]["image"]).name == image_name:
            return task["id"]

    raise ValueError(f"Could not find task for image {image_name}")


def check_for_duplicate_images(datasets: Iterable[YoloDataset], target_folder: Path) -> None:
    assert target_folder.exists(), f"Target folder {target_folder} does not exist"
    assert target_folder.is_dir(), f"Target folder {target_folder} is not a directory"

    hashes_in_target_folder = {}
    for ext in EXTS:
        for img_path in target_folder.glob(f'*.{ext}'):
            image_hash = _image_to_hash(img_path)
            if image_hash in hashes_in_target_folder:
                raise ValueError(f"Duplicate image found: {img_path} and {hashes_in_target_folder[image_hash]}")
            hashes_in_target_folder[image_hash] = img_path

    duplicates = []
    for dataset in datasets:
        for image_path in dataset.image_paths:
            image_hash = _image_to_hash(image_path)
            if image_hash in hashes_in_target_folder:
                target_path = hashes_in_target_folder[image_hash]
                if target_path.name != image_path.name:
                    duplicates.append((image_path, target_path))

    if len(duplicates) > 0:
        message = "Duplicate images found:\n"
        for image_path, target_path in duplicates:
            message += f"-  '{image_path}' and '{target_path}'\n"
        raise ValueError(message)


def _image_to_hash(img_path: Path) -> imagehash.ImageHash:
    with Image.open(img_path) as img:
        return imagehash.phash(img)


def get_project_labels(project: Project) -> list[str]:
    return [label.lower() for label in project.get_params()["parsed_label_config"]["label"]["labels"]]


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Upload data to Label Studio")
    parser.add_argument("--data_yaml_path", type=Path, required=True, help="Path to the input folder with data.yaml")
    parser.add_argument("--image_storage_path", type=Path, required=True, help="Path to store images")
    parser.add_argument("--is_prediction", action="store_true",
                        help="Whether the data is a prediction else it an annotation", default=False)

    args = parser.parse_args()
    assert args.data_yaml_path.exists(), f"Input folder {args.description} does not exist"
    assert args.data_yaml_path.is_file(), f"Input folder {args.description} is not a file"
    assert args.data_yaml_path.suffix == ".yaml", f"Input folder {args.description} is not a YAML file"

    assert args.image_storage_path.exists(), f"Image storage folder {args.image_storage_path} does not exist"
    assert args.image_storage_path.is_dir(), f"Image storage folder {args.image_storage_path} is not a directory"

    return args


if __name__ == "__main__":
    load_dotenv()
    main()
