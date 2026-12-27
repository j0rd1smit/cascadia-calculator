import argparse
import sys
from pathlib import Path

import imagehash
from PIL import Image

EXTS = ['jpg', 'jpeg', 'png']


def main():
    args = parse_args()
    folder = args.folder

    hashes = {}
    conflicts = []

    for ext in EXTS:
        for path in folder.rglob(f"*.{ext}"):
            with Image.open(path) as img:
                hash = imagehash.phash(img)
                if hash in hashes:
                    conflicts.append((path.relative_to(folder), hashes[hash].relative_to(folder)))
                else:
                    hashes[hash] = path

    if conflicts:
        print(f"Conflicts (near) duplicates in '{folder}':")
        for conflict in conflicts:
            print(f"- '{conflict[0]}' and '{conflict[1]}'")

        if not args.do_not_fail_on_conflicts:
            sys.exit(1)





def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Duplicate image finder")
    parser.add_argument('--folder', type=Path, required=True)
    parser.add_argument('--do_not_fail_on_conflicts', action='store_true', default=False)
    args = parser.parse_args()

    assert args.folder.exists(), f"Folder {args.folder} does not exist"
    assert args.folder.is_dir(), f"Folder {args.folder} is not a directory"
    return args


if __name__ == '__main__':
    main()