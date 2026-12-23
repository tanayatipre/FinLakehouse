from pyspark.sql import SparkSession

BUCKET = "finlakehouse-824708342420-ap-south-1"

spark = (
    SparkSession.builder
    .appName("FinLakehouse-Iceberg-Connection-Test")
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

print("\nConnected to Spark.")
print("\nGlue databases visible to Spark:")

spark.sql("SHOW NAMESPACES IN glue_catalog").show(truncate=False)

spark.stop()