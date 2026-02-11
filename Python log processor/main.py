import os
import logging
from google.cloud import storage, bigquery
from parser import parse_log_line

# Configure via env vars
BQ_PROJECT = os.environ.get("BQ_PROJECT") or os.environ.get("GCP_PROJECT")
BQ_DATASET = os.environ.get("BQ_DATASET", "logs_dataset")
BQ_TABLE = os.environ.get("BQ_TABLE", "access_logs")


def gcs_log_processor(event, context):
    """Cloud Function entry point triggered by Cloud Storage uploads.

    Expects `event` with `bucket` and `name` for the uploaded object.
    Parses each line and writes rows to BigQuery table.
    """
    logging.info(f"Event received: {event}")
    bucket_name = event.get("bucket")
    name = event.get("name")
    if not bucket_name or not name:
        raise ValueError("Missing bucket or name in event")

    storage_client = storage.Client()
    bq_client = bigquery.Client(project=BQ_PROJECT)

    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(name)
    try:
        content = blob.download_as_text().splitlines()
    except Exception as e:
        logging.exception("Failed to download blob")
        raise

    rows_to_insert = []
    for line in content:
        parsed = parse_log_line(line)
        if parsed:
            rows_to_insert.append(parsed)
        else:
            logging.debug(f"Skipped unparsable line: {line}")

    if not rows_to_insert:
        logging.info("No parsable rows found in the uploaded file.")
        return

    table_id = f"{bq_client.project}.{BQ_DATASET}.{BQ_TABLE}"
    logging.info(f"Inserting {len(rows_to_insert)} rows into {table_id}")
    errors = bq_client.insert_rows_json(table_id, rows_to_insert)
    if errors:
        logging.error(f"BigQuery insert errors: {errors}")
        raise RuntimeError("Failed to insert rows into BigQuery")
    logging.info("Insert completed successfully")
