import datetime
import os
from typing import Any

from label_studio_sdk import Client


def get_label_studio_client() -> Client:
    label_studio_client = Client(url=os.environ["LABEL_STUDIO_URL"], api_key=os.environ['LABEL_STUDIO_API_KEY'])
    response = label_studio_client.check_connection()
    assert response["status"] == "UP", f"Could not connect to Label Studio: {response['status']}"
    return label_studio_client


def get_latest_annotation(task: dict[str, Any]) -> dict[str, Any]:
    annotations = sorted(task["annotations"], key=lambda x: datetime.datetime.fromisoformat(x["updated_at"]),
                         reverse=True)
    return annotations[-1] if annotations else None
