
# Project 3: S3 - Step Functions - AWS Glue

## Overview

A serverless data-processing workflow that uses AWS Step Functions
to orchestrate an AWS Glue ETL job.

## Architecture

Amazon S3 -> AWS Step Functions -> AWS Glue -> Amazon S3

## Workflow

1. Customer JSON files are uploaded to the input S3 location.
2. Step Functions starts the Glue job.
3. Glue reads JSON files from the input location.
4. Required customer fields are validated.
5. Valid records are written as Parquet files to the output location.
6. Step Functions waits for Glue completion.
7. Retry and failure handling are configured.

## Technologies

- Amazon S3
- AWS Step Functions
- AWS Glue
- Python
- PySpark
- Pytest

## Glue Job Arguments

- JOB_NAME
- INPUT_PATH
- OUTPUT_PATH

## Local Testing

Install dependencies:

python -m pip install -r requirements-dev.txt

Run tests:

python -m pytest tests/ -v

Note: Local tests validate argument handling and the state machine
configuration. They do not execute the actual AWS Glue ETL runtime.
