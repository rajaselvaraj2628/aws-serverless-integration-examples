
import os
import json
import pytest
from unittest.mock import MagicMock

os.environ["TABLE_NAME"] = "test-customers"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"

import lambda_function


@pytest.fixture
def mock_dynamodb(monkeypatch):
    mock_table = MagicMock()
    mock_resource = MagicMock()
    mock_resource.Table.return_value = mock_table

    monkeypatch.setattr(
        lambda_function,
        "dynamodb",
        mock_resource
    )

    return mock_table


@pytest.fixture
def api_event():
    return {
        "httpMethod": "POST",
        "path": "/customers",
        "body": json.dumps({
            "name": "Test Customer",
            "email": "test@example.com"
        })
    }


def test_successful_customer_creation(mock_dynamodb, api_event):
    result = lambda_function.lambda_handler(api_event, None)

    assert result["statusCode"] == 201

    body = json.loads(result["body"])

    assert body["message"] == "Customer created successfully"
    assert body["customer"]["name"] == "Test Customer"
    assert body["customer"]["email"] == "test@example.com"

    mock_dynamodb.put_item.assert_called_once()

    saved_item = mock_dynamodb.put_item.call_args.kwargs["Item"]

    assert saved_item["name"] == "Test Customer"
    assert saved_item["email"] == "test@example.com"
    assert "customer_id" in saved_item
    assert "created_at" in saved_item


def test_missing_request_body(mock_dynamodb):
    result = lambda_function.lambda_handler({}, None)

    assert result["statusCode"] == 400
    assert json.loads(result["body"])["message"] == "Request body is required"


def test_invalid_json(mock_dynamodb):
    event = {"body": "{invalid-json"}

    result = lambda_function.lambda_handler(event, None)

    assert result["statusCode"] == 400
    assert json.loads(result["body"])["message"] == "Invalid JSON format"


def test_missing_customer_fields(mock_dynamodb):
    event = {
        "body": json.dumps({
            "name": "Test Customer"
        })
    }

    result = lambda_function.lambda_handler(event, None)

    assert result["statusCode"] == 400
    assert json.loads(result["body"])["message"] == (
        "Both name and email are required"
    )


def test_dynamodb_failure(mock_dynamodb, api_event):
    mock_dynamodb.put_item.side_effect = Exception("DynamoDB write failed")

    result = lambda_function.lambda_handler(api_event, None)

    assert result["statusCode"] == 500
    assert json.loads(result["body"])["message"] == "Internal server error"
