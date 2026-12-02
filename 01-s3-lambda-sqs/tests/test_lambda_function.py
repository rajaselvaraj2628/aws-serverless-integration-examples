
import os
import json
import pytest
from io import BytesIO
from unittest.mock import MagicMock

# Set environment variable before importing Lambda module
os.environ["QUEUE_URL"] = "https://sqs.us-east-1.amazonaws.com/123456789012/test-queue"
os.environ["AWS_DEFAULT_REGION"] = "us-east-1"
os.environ["AWS_ACCESS_KEY_ID"] = "testing"
os.environ["AWS_SECRET_ACCESS_KEY"] = "testing"

import lambda_function


@pytest.fixture
def mock_aws(monkeypatch):
    mock_s3 = MagicMock()
    mock_sqs = MagicMock()

    monkeypatch.setattr(lambda_function, "s3_client", mock_s3)
    monkeypatch.setattr(lambda_function, "sqs_client", mock_sqs)

    mock_s3.get_object.return_value = {
        "Body": BytesIO(
            b'{"customer_id": "123", "name": "Test Customer"}'
        )
    }

    mock_sqs.send_message.return_value = {
        "MessageId": "test-message-123"
    }

    return mock_s3, mock_sqs


@pytest.fixture
def s3_event():
    return {
        "Records": [
            {
                "eventSource": "aws:s3",
                "eventName": "ObjectCreated:Put",
                "s3": {
                    "bucket": {
                        "name": "test-input-bucket"
                    },
                    "object": {
                        "key": "input/customer.json"
                    }
                }
            }
        ]
    }


def test_successful_s3_to_sqs_processing(mock_aws, s3_event):
    mock_s3, mock_sqs = mock_aws

    response = lambda_function.lambda_handler(s3_event, None)

    assert response["statusCode"] == 200

    body = json.loads(response["body"])
    assert body["processed_count"] == 1

    mock_s3.get_object.assert_called_once_with(
        Bucket="test-input-bucket",
        Key="input/customer.json"
    )

    mock_sqs.send_message.assert_called_once()

    message = json.loads(
        mock_sqs.send_message.call_args.kwargs["MessageBody"]
    )

    assert message["data"]["customer_id"] == "123"
    assert message["source_bucket"] == "test-input-bucket"


def test_missing_s3_records():
    with pytest.raises(ValueError, match="No S3 records found"):
        lambda_function.lambda_handler({}, None)


def test_invalid_json(mock_aws, s3_event):
    mock_s3, mock_sqs = mock_aws

    mock_s3.get_object.return_value = {
        "Body": BytesIO(b"invalid-json")
    }

    with pytest.raises(json.JSONDecodeError):
        lambda_function.lambda_handler(s3_event, None)

    mock_sqs.send_message.assert_not_called()


def test_sqs_failure(mock_aws, s3_event):
    mock_s3, mock_sqs = mock_aws

    mock_sqs.send_message.side_effect = Exception(
        "SQS publishing failed"
    )

    with pytest.raises(Exception, match="SQS publishing failed"):
        lambda_function.lambda_handler(s3_event, None)
