from pyspark.sql import SparkSession

def build(app_name: str = "spark-lab", local: bool = True, configs: dict | None = None) -> SparkSession:
    builder = SparkSession.builder.appName(app_name)
    if local:
        builder = builder.master("local[*]")

    default = {
        "spark.sql.shuffle.partitions": "8",
        "spark.sql.adaptive.enabled": "true",
        "spark.sql.adaptive.coalescePartitions.enabled": "true",
        "spark.sql.adaptive.skewJoin.enabled": "true",
        "spark.sql.autoBroadcastJoinThreshold": "50MB",
        "spark.sql.execution.arrow.pyspark.enabled": "true",
    }

    # apply defaults + overrides
    merged = {**default, **({k: str(v) for k, v in (configs or {}).items()})}
    for k, v in merged.items():
        builder = builder.config(k, v)

    spark = builder.getOrCreate()
    spark.sparkContext.setLogLevel("WARN")
    return spark
