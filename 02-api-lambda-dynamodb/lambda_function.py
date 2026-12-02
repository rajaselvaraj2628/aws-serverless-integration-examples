
import json
import os
import uuid
import traceback
import boto3
from datetime import datetime, timezone

dynamodb = boto3.resource("dynamodb")

TABLE_NAME = os.environ["TABLE_NAME"]


def lambda_handler(event, context):
    try:
        print("Received API Gateway event:")
        print(json.dumps(event))

        body = event.get("body")

        if not body:
            return response(400, {"message": "Request body is required"})

        if isinstance(body, str):
            try:
                customer_data = json.loads(body)
            except json.JSONDecodeError:
                return response(400, {"message": "Invalid JSON format"})
        elif isinstance(body, dict):
            customer_data = body
        else:
            return response(400, {"message": "Invalid request body"})

        name = customer_data.get("name")
        email = customer_data.get("email")

        if not name or not email:
            return response(
                400,
                {"message": "Both name and email are required"}
            )

        customer_id = str(uuid.uuid4())

        item = {
            "customer_id": customer_id,
            "name": name,
            "email": email,
            "created_at": datetime.now(timezone.utc).isoformat()
        }

        table = dynamodb.Table(TABLE_NAME)
        table.put_item(Item=item)

        print(f"Customer created successfully: {customer_id}")

        return response(
            201,
            {
                "message": "Customer created successfully",
                "customer": item
            }
        )

    except Exception as error:
        print(f"ERROR: {str(error)}")
        print(traceback.format_exc())

        return response(
            500,
            {"message": "Internal server error"}
        )


def response(status_code, body):
    return {
        "statusCode": status_code,
        "headers": {
            "Content-Type": "application/json"
        },
        "body": json.dumps(body)
    }
