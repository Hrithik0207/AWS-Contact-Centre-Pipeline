"""Starts the Glue job when a PDF lands in raw/.
Set the GLUE_JOB_NAME environment variable and Glue max concurrency to suit your uploads."""
import os

import boto3

glue = boto3.client("glue")


def lambda_handler(event, context):
    bucket = event["Records"][0]["s3"]["bucket"]["name"]
    try:
        run = glue.start_job_run(JobName=os.environ["GLUE_JOB_NAME"], Arguments={"--BUCKET": bucket})
    except glue.exceptions.ConcurrentRunsExceededException:
        return {"status": "job already running"}
    return {"status": "started", "run_id": run["JobRunId"]}
