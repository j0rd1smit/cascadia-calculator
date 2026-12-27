from __future__ import annotations

from argparse import ArgumentParser, Namespace
from pathlib import Path

import azure.ai.ml._artifacts._artifact_utilities as artifact_utils
from azure.ai.ml import MLClient
from azure.identity import DefaultAzureCredential


def main() -> None:
    args = parse_args()
    assert args.output.is_dir(), f"Output path {args.output} is not a directory"

    ml_client = MLClient.from_config(credential=DefaultAzureCredential())
    data_asset = ml_client.data.get(args.name, version=args.version)

    artifact_utils.download_artifact_from_aml_uri(
        uri=data_asset.path,
        destination=str(args.output),
        datastore_operation=ml_client.datastores,
    )


def parse_args() -> Namespace:
    parser = ArgumentParser()
    parser.add_argument("--name", type=str, required=True)
    parser.add_argument("--version", type=str, required=True)
    parser.add_argument("--output", type=Path, required=True)

    return parser.parse_args()
