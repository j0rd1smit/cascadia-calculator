import os
from argparse import ArgumentParser
from datetime import datetime
from pathlib import Path
from typing import Any

from roboflow import Roboflow
import tqdm


def main():
    args = parse_args()

    folder = Path(args.folder)

    if not folder.exists():
        print(f"Folder {folder} does not exist")
        return

    label_mapping_path = folder / "label_mapping.txt"
    image_folder = folder / "images"
    label_folder = folder / "labels"



    assert label_mapping_path.exists(), f"Path {label_mapping_path} does not exist"
    assert image_folder.exists(), f"Path {image_folder} does not exist"
    assert label_folder.exists(), f"Path {label_folder} does not exist"

    rf = Roboflow(api_key=os.environ["ROBOFLOW_API_KEY"])
    project = rf.workspace(args.workspace).project(args.project)


    image_extensions = ["jpg", "jpeg", "png"]
    image_paths = [path for path in image_folder.iterdir() if path.suffix[1:] in image_extensions]

    # create a timestamp link 2024-12-05-12-00-00
    timestamp = datetime.now().strftime("%Y-%m-%d-%H-%M-%S")
    batch_name = f"prediction_upload_{args.split}_{timestamp}"

    for image_path in tqdm.tqdm(image_paths, desc=f"[Uploading to Roboflow/{args.workspace}/{args.project}/{args.split}]"):
        label_path = label_folder / f"{image_path.stem}.txt"
        assert label_path.exists(), f"Path {label_path} does not exist"
        is_file_empty = _is_file_empty(label_path)

        if _is_file_empty(label_path):
            label_path = None
        else:
            label_path = str(label_path)

        response = project.single_upload(
            image_path=str(image_path),
            annotation_path=label_path,
            annotation_labelmap=str(label_mapping_path),
            batch_name=batch_name,
            split=args.split,
            tag_names=['prediction', batch_name],
            is_prediction=True,
            annotation_overwrite=True,
            num_retry_uploads=5,
        )

        if not _is_image_upload_successful(response):
            raise ValueError(f"Image upload failed: {image_path} with response {response}")



        if not is_file_empty and not _is_annotation_upload_successful(response):
            raise ValueError(f"Annotation upload failed: {label_path} with response {response}")

def _is_file_empty(file_path: Path) -> bool:
    return os.path.getsize(file_path) == 0

def _is_image_upload_successful(response: dict[str, Any]) -> bool:
    if "image" not in response:
        return False

    if "duplicate" in response["image"]:
        if response["image"]["duplicate"]:
            print(f"Image is a duplicate: {response['image']['duplicate']}")

        return response["image"]["duplicate"]

    return "success" in response["image"] and response["image"]["success"]


def _is_annotation_upload_successful(response: dict[str, Any]) -> bool:
    return "annotation" in response and "success" in response["annotation"] and response["annotation"]["success"]




def parse_args():
    parser = ArgumentParser()
    parser.add_argument("--folder", type=Path, required=True)
    parser.add_argument(
        "--workspace",
        type=str,
        required=True,
    )
    parser.add_argument(
        "--project",
        type=str,
        required=True,
    )
    parser.add_argument(
        "--split",
        type=str,
        default="train",
    )


    return parser.parse_args()

if __name__ == '__main__':
    main()