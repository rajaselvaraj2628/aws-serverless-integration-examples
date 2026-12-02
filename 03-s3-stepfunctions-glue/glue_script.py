import sys
import json
import traceback


def validate_arguments(args):
    required = ["JOB_NAME", "INPUT_PATH", "OUTPUT_PATH"]

    for argument in required:
        if not args.get(argument):
            raise ValueError(f"Missing required argument: {argument}")


def main():
    try:
        
        from awsglue.utils import getResolvedOptions
        from awsglue.context import GlueContext
        from awsglue.job import Job
        from pyspark.context import SparkContext
        from pyspark.sql.functions import col, current_timestamp

        args = getResolvedOptions(
            sys.argv,
            ["JOB_NAME", "INPUT_PATH", "OUTPUT_PATH"]
        )

        validate_arguments(args)

        sc = SparkContext.getOrCreate()
        glue_context = GlueContext(sc)
        spark = glue_context.spark_session

        job = Job(glue_context)
        job.init(args["JOB_NAME"], args)

        input_path = args["INPUT_PATH"]
        output_path = args["OUTPUT_PATH"]

        print(f"Reading input from: {input_path}")

        dataframe = spark.read.json(input_path)

        required_columns = ["customer_id", "name", "email"]

        missing_columns = [
            field for field in required_columns
            if field not in dataframe.columns
        ]

        if missing_columns:
            raise ValueError(
                f"Missing required columns: {missing_columns}"
            )

        valid_data = dataframe.filter(
            col("customer_id").isNotNull()
            & col("name").isNotNull()
            & col("email").isNotNull()
        )

        processed_data = valid_data.withColumn(
            "processed_at",
            current_timestamp()
        )

        print(f"Writing processed data to: {output_path}")

        processed_data.write.mode("overwrite").parquet(output_path)

        print("Glue ETL job completed successfully")

        job.commit()

    except Exception as error:
        print(f"ERROR: {str(error)}")
        print(traceback.format_exc())
        raise


if __name__ == "__main__":
    main()
