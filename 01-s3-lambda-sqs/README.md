# S3 to Lambda to SQS Integration

## Overview

This project demonstrates an event-driven serverless integration using Amazon S3, AWS Lambda and Amazon SQS.

When a JSON file is uploaded to an S3 bucket, an S3 event notification triggers the Lambda function.

The Lambda function reads the uploaded file, parses the JSON content and sends the processed data to an SQS queue.

## Architecture

Amazon S3 → AWS Lambda → Amazon SQS

## AWS Services Used

- Amazon S3
- AWS Lambda
- Amazon SQS
- Amazon CloudWatch

## Implementation

1. Configure an S3 bucket for incoming JSON files.
2. Configure an S3 ObjectCreated event notification.
3. Configure the Lambda function with the SQS queue URL.
4. Grant Lambda permission to read objects from S3.
5. Grant Lambda permission to send messages to SQS.
6. Configure the S3 bucket to invoke Lambda.

## Environment Variables

| Variable | Description |
|---|---|
| QUEUE_URL | Destination SQS queue URL |

## IAM Permissions

The Lambda execution role requires:

- `s3:GetObject` on the input bucket.
- `sqs:SendMessage` on the destination queue.
- CloudWatch Logs permissions.

The S3 bucket also needs permission to invoke the Lambda function.

## Testing

Use `test_event.json` as a sample S3 event for a Lambda handler test.

Configure the S3 bucket name and create a matching test object when testing against actual AWS resources.

## Error Handling

The function logs exceptions and raises them again so invocation failures are visible to AWS.

Invalid JSON, missing S3 objects and SQS publishing errors are not silently ignored.

## Future Improvements

- Add file-size validation.
- Add duplicate-message protection.
- Add dead-letter queue configuration.
- Add structured logging and monitoring.

## Author

AWS Developer | Python | Serverless Integrations
