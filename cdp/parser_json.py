import pandas as pd
from typing import List

from cdp.cdm_schema import CDMEvent


def _transform(raw: dict) -> dict:
    """Transforms a single raw dictionary to match the CDMEvent schema."""
    return {
        "ts": raw["timestamp"],
        "src_ip": raw.get("src_ip"),
        "dest_ip": raw.get("dest_ip"),
        "src_port": raw.get("src_port"),
        "dest_port": raw.get("dest_port"),
        "protocol": raw.get("protocol"),
        "event_type": raw.get("event_type"),
        "user": raw.get("username"),
        "device_id": raw.get("device_id"),
        "message": raw.get("message"),
    }


def parse(path: str, storage_options: dict = None) -> List[CDMEvent]:
    """
    Parses a JSON file from a given path (local or S3) into a list of CDMEvent objects.
    Assumes JSON where each line is a new record.
    """
    df = pd.read_json(path, storage_options=storage_options, lines=True)
    records = df.to_dict(orient="records")
    return [CDMEvent.model_validate(_transform(r)) for r in records]