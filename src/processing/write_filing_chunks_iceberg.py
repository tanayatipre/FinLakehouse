from pyspark.sql import SparkSession
from pyspark.sql.types import (
    StructType, StructField, StringType,
    IntegerType
)

BUCKET = "finlakehouse-824708342420-ap-south-1"

SOURCE_PATH = (
    "/opt/finlakehouse/data/processed/sec_filings/"
    "0000320193/chunks.jsonl"
)

TABLE = "glue_catalog.finlakehouse.filing_chunks_iceberg"

schema = StructType([
    StructField("chunk_id", StringType(), False),
    StructField("ticker", StringType(), True),
    StructField("cik", StringType(), True),
    StructField("filing_date", StringType(), True),
    StructField("form_type", StringType(), True),
    StructField("section", StringType(), True),
    StructField("chunk_index", IntegerType(), True),
    StructField("source_file", StringType(), True),
    StructField("char_count", IntegerType(), True),
    StructField("word_count", IntegerType(), True),
    StructField("text", StringType(), True),
])

spark = (
    SparkSession.builder
    .appName("FinLakehouse-Filing-Chunks-Iceberg")
    .config(
        "spark.sql.extensions",
        "org.apache.iceberg.spark.extensions.IcebergSparkSessionExtensions"
    )
    .config(
        "spark.sql.catalog.glue_catalog",
        "org.apache.iceberg.spark.SparkCatalog"
    )
    .config("spark.sql.catalog.glue_catalog.type", "glue")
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
    print("Reading filing chunks...")

    df = (
        spark.read
        .schema(schema)
        .option("mode", "FAILFAST")
        .json(SOURCE_PATH)
    )

    print(f"Source records: {df.count()}")
    df.printSchema()

    print("\nChecking duplicate chunk IDs...")

    duplicate_count = (
        df.groupBy("chunk_id")
        .count()
        .filter("count > 1")
        .count()
    )

    if duplicate_count > 0:
        raise ValueError(f"Found {duplicate_count} duplicate chunk IDs")

    print("\nCreating Iceberg table...")

    (
        df.writeTo(TABLE)
        .using("iceberg")
        .tableProperty("format-version", "2")
        .create()
    )

    print("\nTable created successfully.")

    print("\nVerifying records:")
    spark.sql(
        f"SELECT COUNT(*) AS total_records FROM {TABLE}"
    ).show()

    print("\nChunks by section:")
    spark.sql(
        f"""
        SELECT section, COUNT(*) AS total_chunks
        FROM {TABLE}
        GROUP BY section
        ORDER BY section
        """
    ).show()

finally:
    spark.stop()