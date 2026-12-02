
import json
import pytest

from glue_script import validate_arguments


def test_valid_arguments():
    args = {
        "JOB_NAME": "customer-data-processing",
        "INPUT_PATH": "s3://input-bucket/customers/",
        "OUTPUT_PATH": "s3://output-bucket/processed/"
    }

    validate_arguments(args)


def test_missing_job_name():
    args = {
        "INPUT_PATH": "s3://input-bucket/customers/",
        "OUTPUT_PATH": "s3://output-bucket/processed/"
    }

    with pytest.raises(ValueError, match="JOB_NAME"):
        validate_arguments(args)


def test_missing_input_path():
    args = {
        "JOB_NAME": "customer-data-processing",
        "OUTPUT_PATH": "s3://output-bucket/processed/"
    }

    with pytest.raises(ValueError, match="INPUT_PATH"):
        validate_arguments(args)


def test_missing_output_path():
    args = {
        "JOB_NAME": "customer-data-processing",
        "INPUT_PATH": "s3://input-bucket/customers/"
    }

    with pytest.raises(ValueError, match="OUTPUT_PATH"):
        validate_arguments(args)


def test_state_machine_configuration():
    with open("state_machine.json", "r", encoding="utf-8") as file:
        definition = json.load(file)

    assert definition["StartAt"] == "RunGlueJob"

    glue_task = definition["States"]["RunGlueJob"]

    assert glue_task["Type"] == "Task"
    assert glue_task["Resource"] == "arn:aws:states:::glue:startJobRun.sync"
    assert glue_task["Next"] == "ProcessingCompleted"
    assert "Retry" in glue_task
    assert "Catch" in glue_task
