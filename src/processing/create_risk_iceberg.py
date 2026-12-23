
import json
from pathlib import Path

from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType,
    StructField,
    StringType,
    IntegerType,
)

# --------------------------------------------------
# Configuration
# --------------------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parents[2]

BUCKET = "finlakehouse-824708342420-ap-south-1"

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "risk_extractions"
    / "AAPL_2026-11-03_item_1a_classified.jsonl"
)

TABLE_NAME = "glue_catalog.finlakehouse.fact_filing_risks_iceberg"

# --------------------------------------------------
# Spark schema
# --------------------------------------------------

schema = StructType([
    StructField("ticker", StringType(), False),
    StructField("cik", StringType(), False),
    StructField("filing_date", StringType(), False),
    StructField("form_type", StringType(), False),
    StructField("section", StringType(), False),
    StructField("risk_category", StringType(), False),
    StructField("severity", IntegerType(), False),
    StructField("risk_description", StringType(), False),
    StructField("evidence_quote", StringType(), False),
    StructField("chunk_id", StringType(), False),
    StructField("risk_domain", StringType(), False),
    StructField("risk_domain_reasoning", StringType(), True),
])


# --------------------------------------------------
# Main pipeline
# --------------------------------------------------

def main():

    # Initialize Spark with AWS Glue Catalog and Iceberg
    spark = (
        SparkSession.builder
        .appName("FinLakehouse-Risk-Iceberg")
        .config(
            "spark.sql.extensions",
            "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions"
        )
        .config(
            "spark.sql.catalog.glue_catalog",
            "org.apache.iceberg.spark.SparkCatalog"
        )
        .config(
            "spark.sql.catalog.glue_catalog.type",
            "glue"
        )
        .config(
            "spark.sql.catalog.glue_catalog.warehouse",
            f"s3://{BUCKET}/iceberg/"
        )
        .config(
            "spark.sql.catalog.glue_catalog.io-impl",
            "org.apache.iceberg.aws.s3.S3FileIO"
        )
        .getOrCreate()
    )

    spark.sparkContext.setLogLevel("WARN")

    try:
        # 1. Read classified risk extractions
        print("Reading classified risk records...")

        records = []

        with INPUT_FILE.open("r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    records.append(json.loads(line))

        print(f"Loaded JSON records: {len(records)}")

        if not records:
            raise ValueError("No risk records found in input file.")

        # 2. Create Spark DataFrame
        df = spark.createDataFrame(records, schema=schema)

        print("\nDataFrame schema:")
        df.printSchema()

        total_records = df.count()
        print(f"Total records: {total_records}")

        # 3. Write to AWS Glue Catalog as Iceberg
        print(f"\nWriting Iceberg table: {TABLE_NAME}")

        df.writeTo(TABLE_NAME) \
            .using("iceberg") \
            .createOrReplace()

        # 4. Verify table
        final_df = spark.table(TABLE_NAME)
        final_count = final_df.count()

        print("\nIceberg table created successfully.")
        print(f"Table: {TABLE_NAME}")
        print(f"Final record count: {final_count}")

        if final_count != total_records:
            raise RuntimeError(
                f"Record count mismatch: expected {total_records}, "
                f"found {final_count}"
            )

        print("\nRisk extraction ingestion completed successfully.")

    finally:
        spark.stop()


if __name__ == "__main__":
    main()
