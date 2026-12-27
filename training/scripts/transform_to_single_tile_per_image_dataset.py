from __future__ import annotations

from argparse import ArgumentParser, Namespace
from pathlib import Path

from cascadia_score_calculator.dataset.yolo_dataset import YoloDataset
from cascadia_score_calculator.dataset.yolo_segmentation_label import YoloSegmentationLabel

import tqdm
import yaml

from cascadia_score_calculator.perception.cropper import Cropper


def main() -> None:
    args = parse_args()

    assert args.model_path.is_file(), f"Path {args.model_path} is not a file"
    assert args.model_path.suffix == ".pt", f"Model {args.model_path} is not an .pt file"

    datasets = YoloDataset.from_yaml(args.dataset_yaml_path)

    cropper = Cropper.from_path(args.model_path)
    new_data_yaml_content = {
        "names": datasets["train"].label_names,
        "nc": len(datasets["train"].label_names),
        "train": "../train/images",
        "val": "../val/images",
        "test": "../test/images",
    }

    for dataset_type, dataset in datasets.items():
        new_data_yaml_content[dataset_type] = f"../{dataset_type}/images"
        for i in tqdm.trange(len(dataset), desc=f"Processing {dataset_type} dataset"):
            item = dataset[i]
            image = item["image"]
            labels = item["labels"]

            labels = [label.expand_polygon(args.smoothness_factor) for label in labels]
            image_path = item["image_path"]
            original_file_name = image_path.stem
            original_file_extension = image_path.suffix

            output_image_dir = args.output_dir / dataset_type / "images"
            output_image_dir.mkdir(parents=True, exist_ok=True)

            output_image_dir_no_labels = args.output_dir / dataset_type / "no-label-images"
            output_image_dir_no_labels.mkdir(parents=True, exist_ok=True)

            labels_dir = args.output_dir / dataset_type / "labels"
            labels_dir.mkdir(parents=True, exist_ok=True)

            metadata_dir = args.output_dir / dataset_type / "metadata"
            metadata_dir.mkdir(parents=True, exist_ok=True)

            bboxes = cropper(image, labels=args.labels, margin=args.margin)
            if len(bboxes) > 0:

                for idx, bbox in enumerate(bboxes):
                    if bbox.confidence < args.confidence:
                        continue

                    containment_fractions = []
                    cropped_labels = []
                    for label in labels:
                        containment_fraction = label.calc_containment_fraction(bbox)
                        if label.is_valid() and label.is_inside(bbox) and label:
                            cropped_label = label.crop(bbox)
                            cropped_labels.append(cropped_label)
                            containment_fractions.append(containment_fraction)

                    file_name = f"{original_file_name}_{idx}"

                    cropped_image = bbox.crop(image)
                    if len(cropped_labels) == 0:
                        print(f"No labels found for {original_file_name}_{idx}")
                        cropped_image.save(output_image_dir_no_labels / f"{file_name}{original_file_extension}")

                        continue

                    cropped_image.save(output_image_dir / f"{file_name}{original_file_extension}")
                    cropped_image.close()

                    output_file = labels_dir / f"{file_name}.txt"
                    export_label(output_file, cropped_labels, dataset.label_names)

                    output_containment_fractions_file = metadata_dir / f"{file_name}.txt"
                    with output_containment_fractions_file.open("w") as f:
                        f.write("\n".join(map(str, containment_fractions)))
            else:
                print(f"No bboxes found for {original_file_name}")
                image.save(output_image_dir / f"{original_file_name}{original_file_extension}")
                export_label(labels_dir / f"{original_file_name}.txt", [], dataset.label_names)

                output_containment_fractions_file = metadata_dir / f"{original_file_name}.txt"
                with output_containment_fractions_file.open("w") as f:
                    f.write("")

            image.close()



    with open(args.output_dir / "data.yaml", "w") as f:
        f.write(yaml.dump(new_data_yaml_content))


def export_label(
    file_path: Path,
    labels: list[YoloSegmentationLabel],
    label_names: list[str],
) -> None:
    with open(file_path, "w") as f:
        for label in labels:
            f.write(label.to_yolo_string(label_names) + "\n")


def parse_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument("--dataset_yaml_path", type=Path, required=True)
    parser.add_argument("--model_path", type=Path, required=True)
    parser.add_argument("--output_dir", type=Path, required=True)
    parser.add_argument("--confidence", type=float, default=0.95)
    parser.add_argument("--margin", type=float, default=0.1)
    parser.add_argument("--smoothness_factor", type=int, default=4)
    parser.add_argument("--label", action="append", dest="labels", type=str, required=True)
    parser.add_argument("--fully_inside", action="store_true", dest="fully_inside", default=False)
    return parser.parse_args()


if __name__ == "__main__":
    main()
