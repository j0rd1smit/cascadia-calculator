import argparse
from pathlib import Path

from PIL import Image
import tqdm


def main():
    args = arg_parser()
    input_folder = args.input_folder
    output_folder = args.output_folder

    assert input_folder.exists(), f"{input_folder} does not exist"
    output_folder.mkdir(parents=True, exist_ok=True)

    image_paths = []
    for ext in ['jpg', 'jpeg', 'png']:
        for img_path in input_folder.glob(f'*.{ext}'):
            image_paths.append(img_path)

    for img_path in tqdm.tqdm(image_paths, desc="[Fixing rotation]"):
        with Image.open(img_path) as image:
            rotated_image = _fix_rotation(image)


            rotated_image = _remove_orientation_tag(rotated_image)
            rotated_image.save(output_folder / img_path.name)



def _fix_rotation(image: Image) -> Image:
    exif = image._getexif()
    if exif is None:
        return image.copy()

    orientation_key = 274
    if orientation_key not in exif:
        return image.copy()

    orientation = exif[orientation_key]
    rotation_values = {3: 180, 6: 270, 8: 90}
    if orientation in rotation_values:
        return image.rotate(rotation_values[orientation], expand=True)

    return image

def _remove_orientation_tag(image: Image) -> Image:
    exif = image.info.get('exif')
    if exif is None:
        return image

    exif = {k: exif[k] for k in exif if k != 274}
    image.info['exif'] = exif
    return image



def arg_parser() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description='Fix rotation of images')
    parser.add_argument('--input_folder', type=Path, required=True)
    parser.add_argument('--output_folder', type=Path, required=True)

    return parser.parse_args()

if __name__ == '__main__':
    main()