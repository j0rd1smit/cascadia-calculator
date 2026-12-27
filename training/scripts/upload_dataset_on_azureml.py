from __future__ import annotations

from argparse import ArgumentParser, Namespace
from pathlib import Path

from azure.ai.ml import MLClient
from azure.ai.ml.constants import AssetTypes
from azure.ai.ml.entities import Data
from azure.identity import DefaultAzureCredential


def main() -> None:
    args = process_args()

    credential = DefaultAzureCredential()
    ml_client = MLClient.from_config(credential=credential)
    path = args.path
    assert path.is_dir(), f"Path {path} is not a directory"

    dataset = Data(
        path=str(path),
        type=AssetTypes.URI_FOLDER,
        name=args.name,
    )
    dataset = ml_client.data.create_or_update(dataset)
    print(f"Created {dataset.name} v{dataset.version}")




def process_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument(
        "--name",
        type=str,
        required=True,
    )
    parser.add_argument(
        "--path",
        type=Path,
        required=True,
    )

    return parser.parse_args()


if __name__ == "__main__":
    main()
