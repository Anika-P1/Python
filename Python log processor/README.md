Log Analyzer using Cloud Functions, Cloud Storage, and BigQuery

Overview
- Upload log files to a Cloud Storage bucket.
- A Cloud Function (`gcs_log_processor`) triggers on upload, parses logs (Python), and inserts rows into BigQuery.

Files
- `main.py`: Cloud Function entrypoint (`gcs_log_processor`).
- `parser.py`: Log-line parser for common log format.
- `requirements.txt`: Python dependencies.
- `bq_schema.json`: BigQuery table schema (for `bq mk --table`).
- `sample_log.log`: Example log file.

Setup (local / GCP)
1. Install dependencies for local testing (optional):

   pip install -r requirements.txt

2. Create a BigQuery dataset and table (replace placeholders):

   # Create dataset
   bq --location=US mk --dataset PROJECT_ID:logs_dataset

   # Create table using schema file
   bq mk --table PROJECT_ID:logs_dataset.access_logs bq_schema.json

3. Deploy Cloud Function (requires `gcloud` CLI configured):

   # Set variables
   export BQ_PROJECT=PROJECT_ID
   export BQ_DATASET=logs_dataset
   export BQ_TABLE=access_logs

   # Deploy (Python 3.9+), trigger on Cloud Storage object finalization
   gcloud functions deploy gcs_log_processor \
     --runtime=python39 \
     --trigger-resource=YOUR_BUCKET_NAME \
     --trigger-event=google.storage.object.finalize \
     --set-env-vars=BQ_PROJECT=$BQ_PROJECT,BQ_DATASET=$BQ_DATASET,BQ_TABLE=$BQ_TABLE \
     --entry-point=gcs_log_processor

4. Test
- Upload `sample_log.log` to the configured bucket; verify rows appear in BigQuery via the console or `bq`.

Notes
- `parser.py` handles common log format. If your logs differ, update the parser accordingly.
- BigQuery timestamps: parser attempts to convert the log time to ISO; if parsing fails the raw time string is stored.

Want me to: deploy the function, add CI, or extend parser to other formats? Reply with which step to do next.



I’m ready to deploy — please provide these values (or confirm defaults):

GCP Project ID:
Cloud Storage bucket name to use as trigger:
Region (default: us-central1):
Use 1st-gen Cloud Functions? (yes for gcloud functions deploy, no for gen2 Cloud Run-style) (default: yes)