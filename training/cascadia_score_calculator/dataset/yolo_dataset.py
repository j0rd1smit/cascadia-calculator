from __future__ import annotations

import typing
from pathlib import Path
from typing import Iterator, Any

from cascadia_score_calculator.dataset.yolo_segmentation_label import YoloSegmentationLabel

import yaml
from PIL import Image

class YoloDatasetItem(typing.TypedDict):
    image: Image
    labels: list[YoloSegmentationLabel]
    image_path: Path
    label_path: Path

class YoloDataset:
    def __init__(
        self,
        image_paths: list[Path],
        label_paths: list[Path],
        label_names: list[str],
        metadata_paths: list[Path] | None = None,
    ) -> None:
        self.image_paths = image_paths
        self.label_paths = label_paths
        self.label_names = label_names
        self.metadata_paths = metadata_paths

        assert len(image_paths) == len(label_paths), "The number of images and labels should be the same"
        assert metadata_paths is None or len(image_paths) == len(metadata_paths), "The number of images and metadata should be the same"

        for i in range(len(image_paths)):
            assert image_paths[i].stem == label_paths[i].stem, f"Image {image_paths[i]} and label {label_paths[i]} should have the same name"

    @property
    def has_containment_fractions(self) -> bool:
        return self.metadata_paths is not None

    def __iter__(self) -> Iterator[YoloDatasetItem]:
        for i in range(len(self.image_paths)):
            yield self[i]

    def __getitem__(self, idx: int) -> YoloDatasetItem:
        image_path = self.image_paths[idx]
        label_path = self.label_paths[idx]

        image = Image.open(image_path)


        containment_fraction_path = self.metadata_paths[idx] if self.metadata_paths is not None else None
        labels = YoloSegmentationLabel.from_file(
            label_path,
            self.label_names,
            containment_fraction_path=containment_fraction_path
        )

        return {
            "image": image,
            "labels": labels,
            "image_path": image_path,
            "label_path": label_path,
        }

    def __len__(self) -> int:
        return len(self.image_paths)

    @classmethod
    def from_folder(
        cls,
        image_folder_path: str | Path,
        label_names: list[str],
    ) -> YoloDataset:
        image_folder_path = Path(image_folder_path)
        label_folder_path = image_folder_path.parent / "labels"
        metadata_folder_path = image_folder_path.parent / "metadata"
        image_paths = []
        label_paths = []
        if metadata_folder_path.exists():
            metadata_paths = []
        else:
            metadata_paths = None




        for image_extension in ["*.jpg", "*.jpeg", "*.png"]:
            for image_path in image_folder_path.rglob(image_extension):
                label_path = label_folder_path / f"{image_path.stem}.txt"
                metadata_path = metadata_folder_path / f"{image_path.stem}.txt"

                if label_path.exists():
                    image_paths.append(image_path)
                    label_paths.append(label_path)

                if metadata_path.exists():
                    metadata_paths.append(metadata_path)

        return cls(image_paths, label_paths, label_names, metadata_paths=metadata_paths)

    @classmethod
    def from_yaml(
        cls,
        path: str | Path,
    ) -> dict[str, YoloDataset]:
        path = Path(path)
        with open(path) as f:
            data = yaml.safe_load(f)

        datasets = {}

        for dataset_type in ["train", "val", "test"]:
            if dataset_type not in data:
                continue

            folder_path = path / data[dataset_type]
            folder_path = folder_path.resolve()

            if folder_path.exists():
                datasets[dataset_type] = cls.from_folder(folder_path, data["names"])

        return datasets
