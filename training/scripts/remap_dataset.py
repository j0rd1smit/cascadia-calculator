import argparse
import copy
import shutil
from pathlib import Path


import yaml

from cascadia_score_calculator.score_calculation.data_models.habitat_type import HabitatType
from cascadia_score_calculator.score_calculation.data_models.token_type import TokenType

_LABELS = ["tile", "arrow"] + list(HabitatType.values()) + list(TokenType.values())
_IMAGE_EXTENSIONS = ["jpg", "jpeg", "png"]


def main():
    args = parse_args()

    input_folder = Path(args.input_folder)
    output_folder = args.output_folder

    if not input_folder.exists():
        print(f"Input folder {input_folder} does not exist!")
        return

    assert input_folder.exists(), f"Folder {input_folder} does not exist!"
    assert all(label in _LABELS for label in args.drop_labels), f"Unknown label! Available labels are: {', '.join(_LABELS)} provided: {args.drop_labels}."
    assert all(label in _LABELS for label in args.keep_labels), f"Unknown label! Available labels are: {', '.join(_LABELS)}. provided: {args.keep_labels}."

    if len(args.drop_labels) > 0 and len(args.keep_labels) > 0:
        raise ValueError("You can only drop or keep labels, not both!")

    yaml_path = input_folder / "data.yaml"
    assert yaml_path.exists(), f"File {yaml_path} does not exist!"

    with open(yaml_path, "r") as f:
        dataset_metedata = yaml.safe_load(f)
        if "roboflow" in dataset_metedata:
            del dataset_metedata["roboflow"]

    original_labels = dataset_metedata["names"]

    new_dataset_metedata = copy.deepcopy(dataset_metedata)
    if len(args.drop_labels) > 0:
        new_dataset_metedata["names"] = [label for label in original_labels if label not in args.drop_labels]

    elif len(args.keep_labels) > 0:
        new_dataset_metedata["names"] = [label for label in original_labels if label in args.keep_labels]

    new_dataset_metedata["names"] = sorted(new_dataset_metedata["names"])
    new_dataset_metedata["nc"] = len(new_dataset_metedata["names"])
    print(f"Original labels: {original_labels}")
    print(f"New labels: {new_dataset_metedata['names']}")

    print(f"Copying dataset from `{input_folder}` to `{output_folder}`")
    output_folder.mkdir(parents=True, exist_ok=True)
    with open(output_folder / "data.yaml", "w") as f:
        yaml.dump(new_dataset_metedata, f)

    with open(output_folder / "label_mapping.txt", "w") as f:
        f.write("\n".join(new_dataset_metedata["names"]))


    for extention in _IMAGE_EXTENSIONS:

        for path in input_folder.rglob(f"*.{extention}"):
            label_path = path.parent.parent / "labels" / f"{path.stem}.txt"
            assert label_path.exists(), f"Label file {label_path} does not exist!"

            metadata_path = path.parent.parent / "metadata" / f"{path.stem}.txt"

            relative_label_path = label_path.relative_to(input_folder)
            relative_image_path = path.relative_to(input_folder)
            relative_metadata_path = metadata_path.relative_to(input_folder)

            output_label_path = output_folder / relative_label_path
            output_image_path = output_folder / relative_image_path
            output_metadata_path = output_folder / relative_metadata_path

            output_label_path.parent.mkdir(parents=True, exist_ok=True)
            output_image_path.parent.mkdir(parents=True, exist_ok=True)

            shutil.copy(path, output_image_path)
            annotation = []
            keep_line_idxs = []

            with open(label_path, "r") as f:
                for idx, line in enumerate(f):
                    label_idx, *rest = line.split(" ")
                    label = original_labels[int(label_idx)]
                    if label in new_dataset_metedata["names"]:
                        keep_line_idxs.append(idx)
                        new_label_idx = new_dataset_metedata["names"].index(label)
                        annotation.append(f"{new_label_idx} {' '.join(rest)}".strip())

            with open(output_label_path, "w") as f:
                f.write("\n".join(annotation))

            if metadata_path.exists():
                with open(metadata_path, "r") as f:
                    metadata = f.readlines()

                output_metadata_path.parent.mkdir(parents=True, exist_ok=True)
                with open(output_metadata_path, "w") as f:
                    f.write("".join(metadata[idx] for idx in keep_line_idxs))





def parse_args():
    parser = argparse.ArgumentParser(description='Remap dataset')
    parser.add_argument('--input_folder', type=Path)
    parser.add_argument('--output_folder', type=Path)
    parser.add_argument("--drop", action="append", dest="drop_labels", type=str, default=[])
    parser.add_argument("--keep", action="append", dest="keep_labels", type=str, default=[])

    return parser.parse_args()


if __name__ == '__main__':
    main()