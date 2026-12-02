
import json
import os
import urllib.parse
import boto3
import traceback

s3_client = boto3.client("s3")
sqs_client = boto3.client("sqs")

QUEUE_URL = os.environ["QUEUE_URL"]


def lambda_handler(event, context):
    try:
        print("Received S3 event:")
        print(json.dumps(event))

        records = event.get("Records", [])

        if not records:
            raise ValueError("No S3 records found in event")

        processed_count = 0

        for record in records:
            bucket_name = record["s3"]["bucket"]["name"]
            object_key = urllib.parse.unquote_plus(
                record["s3"]["object"]["key"]
            )

            print(f"Processing file: s3://{bucket_name}/{object_key}")

            # Read file from S3
            response = s3_client.get_object(
                Bucket=bucket_name,
                Key=object_key
            )

            file_content = response["Body"].read().decode("utf-8")

            # Parse JSON content
            json_data = json.loads(file_content)

            # Validate JSON is an object or array
            if not isinstance(json_data, (dict, list)):
                raise ValueError("JSON must contain an object or array")

            # Prepare SQS message
            message = {
                "source_bucket": bucket_name,
                "source_key": object_key,
                "data": json_data
            }

            # Send message to SQS
            sqs_response = sqs_client.send_message(
                QueueUrl=QUEUE_URL,
                MessageBody=json.dumps(message)
            )

            print(
                f"Message sent successfully. "
                f"MessageId: {sqs_response['MessageId']}"
            )

            processed_count += 1

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "S3 files processed successfully",
                "processed_count": processed_count
            })
        }

    except Exception as error:
        print(f"ERROR: {str(error)}")
        print(traceback.format_exc())
        raise
