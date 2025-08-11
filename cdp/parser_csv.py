import pandas as pd
from typing import List

from cdp.cdm_schema import CDMEvent


def parse(path: str, storage_options: dict = None) -> List[CDMEvent]:
    """
    Parses a CSV file from a given path (local or S3) into a list of CDMEvent objects.
    """
    df = pd.read_csv(path, storage_options=storage_options)
    return [
        CDMEvent.model_validate(
            {
                "ts": row["timestamp"],
                "src_ip": row.get("src_ip"),
                "dest_ip": row.get("dest_ip"),
                "src_port": row.get("src_port"),
                "dest_port": row.get("dest_port"),
                "protocol": row.get("protocol"),
                "event_type": row.get("event_type"),
                "user": row.get("username"),
                "device_id": row.get("device_id"),
                "message": row.get("message"),
            }
        )
        for row in df.to_dict(orient="records")
    ]