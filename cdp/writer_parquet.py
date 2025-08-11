from typing import Iterable
import pandas as pd

from cdp.cdm_schema import CDMEvent

def write(events: Iterable[CDMEvent], dest_path: str, storage_options: dict = None) -> None:
    """
    Writes an iterable of CDMEvent objects to a Parquet file at a given path (local or S3).
    """
    if not events:
        print("No events to write.")
        return

    # KEEP MODE JSON
    df = pd.DataFrame([e.model_dump(mode='json') for e in events])

    df.to_parquet(
        dest_path,
        compression="snappy",
        index=False,
        storage_options=storage_options
    )