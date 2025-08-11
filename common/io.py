from pyspark.sql import DataFrame

def write_partitioned(df: DataFrame, path: str, partitions: list[str]):
    (
        df.write
          .mode("overwrite")
          .partitionBy(*partitions)
          .parquet(path)
    )

def read_parquet(spark, path: str):
    return spark.read.parquet(path)
