from pyspark.sql import SparkSession

BUCKET = "finlakehouse-824708342420-ap-south-1"

SOURCE_PATH = (
    "/opt/finlakehouse/data/processed/company_facts/"
    "0000320193/company_facts.parquet"
)

TABLE = "glue_catalog.finlakehouse.company_facts_iceberg"

spark = (
    SparkSession.builder
    .appName("FinLakehouse-Create-Company-Facts-Iceberg")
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
    print("Reading Company Facts Parquet...")
    df = spark.read.parquet(SOURCE_PATH)

    print(f"Source record count: {df.count()}")
    df.printSchema()

    print("\nCreating Iceberg table...")

    (
        df.writeTo(TABLE)
        .using("iceberg")
        .tableProperty("format-version", "2")
        .create()
    )

    print("\nCompany Facts Iceberg table created.")

    print("\nVerifying record count:")
    spark.sql(
        f"SELECT COUNT(*) AS total_records FROM {TABLE}"
    ).show()

    print("\nSample records:")
    spark.sql(f"SELECT * FROM {TABLE} LIMIT 5").show(truncate=False)

finally:
    spark.stop()