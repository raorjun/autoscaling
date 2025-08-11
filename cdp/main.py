
import asyncio
import os
import logging
from pathlib import Path

import nats
from nats.aio.msg import Msg

from cdp import parser_json, parser_csv
from cdp import writer_parquet

#config
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
NATS_URL = os.getenv("NATS_URL", "nats://localhost:4222")
NATS_SUB_SUBJECT = os.getenv("NATS_SUB_SUBJECT", "files.new")
NATS_DURABLE_NAME = os.getenv("NATS_DURABLE_NAME", "cdp-consumer")
S3_ENDPOINT_URL = os.getenv("S3_ENDPOINT_URL")
S3_ACCESS_KEY = os.getenv("S3_ACCESS_KEY")
S3_SECRET_KEY = os.getenv("S3_SECRET_KEY")
INPUT_BUCKET = os.getenv("INPUT_BUCKET", "raw-data")
OUTPUT_BUCKET = os.getenv("OUTPUT_BUCKET", "processed-data")

logging.basicConfig(level=LOG_LEVEL, format="%(asctime)s - %(levelname)s - %(message)s")

async def message_handler(msg: Msg):
    """Processes incoming NATS messages."""
    try:
        
        await msg.in_progress()

        object_key = msg.data.decode()
        logging.info(f"Received message for object: {object_key}")

        s3_path = f"s3://{INPUT_BUCKET}/{object_key}"

        file_extension = Path(object_key).suffix.lower()
        if file_extension == ".json":
            parser = parser_json
        elif file_extension == ".csv":
            parser = parser_csv
        else:
            logging.error(f"Unsupported file type: {file_extension}")
            await msg.ack()
            return

        storage_options = {
            "key": S3_ACCESS_KEY,
            "secret": S3_SECRET_KEY,
            "client_kwargs": {"endpoint_url": S3_ENDPOINT_URL}
        }

        events = parser.parse(s3_path, storage_options=storage_options)
        logging.info(f"Successfully parsed {len(events)} events from {s3_path}")

        output_key = f"{Path(object_key).stem}.parquet"
        output_path = f"s3://{OUTPUT_BUCKET}/{output_key}"
        writer_parquet.write(events, output_path, storage_options=storage_options)
        logging.info(f"Wrote {len(events)} events to {output_path}")

        await msg.ack()
        logging.info(f"Finished processing and acknowledged message for {object_key}")

    except Exception as e:
        logging.error(f"Error processing message for object '{msg.data.decode()}': {e}", exc_info=True)
  
        await msg.term()

async def main():
    """Main function to connect to NATS and subscribe."""
    logging.info(f"Connecting to NATS at {NATS_URL}...")
    nc = await nats.connect(NATS_URL)

    
    js = nc.jetstream()

    logging.info(f"Subscribing to subject '{NATS_SUB_SUBJECT}' with durable consumer '{NATS_DURABLE_NAME}'")

    # This is the proper way to subscribe to a durable JetStream consumer.
    await js.subscribe(
        subject=NATS_SUB_SUBJECT,
        durable=NATS_DURABLE_NAME,
        cb=message_handler,
        manual_ack=True,
    )

    logging.info("Subscription successful. Application is stable and listening.")
    while True:
        await asyncio.sleep(1)

if __name__ == "__main__":
    asyncio.run(main())