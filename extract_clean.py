"""AWS Glue (PySpark) job: contract PDFs in S3 -> Parquet in S3.

Job parameters:
  --BUCKET                     your bucket name
  --extra-py-files             s3://<bucket>/code/contract_utils.py
  --additional-python-modules  pypdf
"""
import sys

import boto3
from awsglue.utils import getResolvedOptions
from pyspark.sql import SparkSession
from pyspark.sql.types import DateType, DoubleType, StringType, StructField, StructType

from contract_utils import parse_contract, pdf_to_text, validate

bucket = getResolvedOptions(sys.argv, ["BUCKET"])["BUCKET"]
s3 = boto3.client("s3")
spark = SparkSession.builder.getOrCreate()

records = []
for page in s3.get_paginator("list_objects_v2").paginate(Bucket=bucket, Prefix="raw/"):
    for obj in page.get("Contents", []):
        if obj["Key"].lower().endswith(".pdf"):
            body = s3.get_object(Bucket=bucket, Key=obj["Key"])["Body"].read()
            records.append(parse_contract(pdf_to_text(body)))

valid, rejected = validate(records)

columns = [
    StructField("contract_id", StringType()),
    StructField("client_name", StringType()),
    StructField("start_date", DateType()),
    StructField("end_date", DateType()),
    StructField("value", DoubleType()),
]
for rows, folder, extra in [
    (valid, "curated", []),
    (rejected, "rejected", [StructField("reason", StringType())]),
]:
    schema = StructType(columns + extra)
    data = [tuple(r[f.name] for f in schema.fields) for r in rows]
    spark.createDataFrame(data, schema).write.mode("overwrite").parquet(f"s3://{bucket}/{folder}/contracts/")

print(f"valid={len(valid)} rejected={len(rejected)}")
