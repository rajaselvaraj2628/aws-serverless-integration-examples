
# Project 2: API Gateway - Lambda - DynamoDB

## Overview

A serverless REST API that accepts customer details through API Gateway,
processes the request using AWS Lambda, and stores customer records in
Amazon DynamoDB.

## Architecture

API Gateway -> AWS Lambda -> Amazon DynamoDB

## Features

- Accepts POST requests to create customers.
- Validates name and email.
- Generates a unique customer ID.
- Stores customer records in DynamoDB.
- Handles invalid requests and database errors.
- Returns appropriate HTTP status codes.

## Technologies

- AWS API Gateway
- AWS Lambda
- Amazon DynamoDB
- Python
- Boto3
- Pytest

## Environment Variable

TABLE_NAME=test-customers

## Local Testing

Install dependencies:

python -m pip install -r requirements-dev.txt

Run tests:

python -m pytest tests/ -v

AWS services are mocked during local tests. No AWS deployment is required.
