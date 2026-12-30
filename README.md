# AWS Contract Data Pipeline
Status: in progress

## Goal
Turn contract PDFs into clean, queryable data.

## Tech (planned)
S3, Lambda, Glue (PySpark), Athena, Redshift, IAM

## Fields extracted
contract_id, client_name, start_date, end_date, value

## Data quality checks
- contract_id is present and unique
- end_date is after start_date
- value is not negative
