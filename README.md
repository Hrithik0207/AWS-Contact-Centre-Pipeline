# AWS Contract Data Pipeline

Turns contract PDFs into clean, queryable data. All sample data is made up.

**Status:** parsing and quality checks run locally. AWS deployment in progress.

## Flow
S3 (raw/) -> Lambda -> Glue (PySpark) -> S3 Parquet (curated/, rejected/) -> Athena

## Run locally
    pip install -r requirements.txt
    python scripts/generate_samples.py
    python scripts/run_local.py
    pytest

## Deploy on AWS
1. Set a billing alert. Create an S3 bucket.
2. Upload `glue/contract_utils.py` to `code/`.
3. Create a Glue Spark job from `glue/extract_clean.py` with the parameters listed at the top of that file. Give its role access to the bucket only.
4. Upload the sample PDFs to `raw/`.
5. Create a Lambda from `lambda/trigger_glue.py`, set `GLUE_JOB_NAME`, allow `glue:StartJobRun`, and add an S3 trigger for `raw/*.pdf`.
6. Run `sql/create_tables.sql` in Athena, one statement at a time.

## Data quality checks
Required fields, unique contract_id, end date after start date, non-negative value.

## Limitations
Expects one fixed text layout (no scanned PDFs). Each run reprocesses all files.
