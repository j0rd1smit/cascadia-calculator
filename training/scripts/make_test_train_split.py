import hashlib
import shutil
from argparse import Namespace
from pathlib import Path

import tqdm
from PIL import Image
import imagehash

_EXTS = ['jpg', 'jpeg', 'png']

def main() -> None:
    args = parse_args()

    input_folder = args.input_folder
    output_folder = args.output_folder

    assert input_folder.exists(), f"{input_folder} does not exist"
    output_folder.mkdir(parents=True, exist_ok=True)
    image_paths = []
    for ext in _EXTS:
        for img_path in input_folder.glob(f'*.{ext}'):
            image_paths.append(img_path)

    for img_path in tqdm.tqdm(image_paths, desc="[Making test train split]"):
            image_hash = _image_to_hash(img_path)
            bucket = _hash_to_bucket(image_hash)

            is_train = bucket < args.train_fraction * 100
            if is_train:
                output_bucket_folder = output_folder / "train"
            else:
                output_bucket_folder = output_folder / "valid"

            output_bucket_folder.mkdir(parents=True, exist_ok=True)
            shutil.copy(img_path, output_bucket_folder / img_path.name)


def _image_to_hash(image_path):
    # Open the image and compute the perceptual hash
    with Image.open(image_path) as img:
        phash = imagehash.phash(img)
        return str(phash)


def _hash_to_bucket(phash, total_buckets=100):
    # Convert the hash to a number (by interpreting it as a hexadecimal)
    bucket_num = int(phash, 16) % total_buckets
    return bucket_num


def parse_args() -> Namespace:
    import argparse

    parser = argparse.ArgumentParser(description="Make test train split")
    parser.add_argument('--input_folder', type=Path, required=True)
    parser.add_argument('--output_folder', type=Path, required=True)
    parser.add_argument('--train_fraction', type=float, default=0.9)

    return parser.parse_args()


if __name__ == '__main__':
    main()
