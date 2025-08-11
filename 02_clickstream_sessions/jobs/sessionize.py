import argparse
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from common.session import build
from common.schemas import clickstream_schema

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="outp", required=True)
    p.add_argument("--timeout_min", type=int, default=30)
    args = p.parse_args()

    spark = build("clickstream-sessions")
    df = spark.read.schema(clickstream_schema).csv(f"{args.inp}/events.csv", header=True)
    df = df.withColumn("ts", F.col("ts").cast("timestamp")).withColumn("dt", F.to_date("ts"))

    w = Window.partitionBy("user_id").orderBy("ts")
    delta = (F.col("ts").cast("long") - F.lag("ts").over(w).cast("long")).alias("delta")
    with_flags = df.withColumn("delta", delta).withColumn(
        "new_session", F.when((F.col("delta").isNull()) | (F.col("delta") > args.timeout_min*60), 1).otherwise(0)
    )
    sessions = with_flags.withColumn(
        "session_id", F.sum("new_session").over(w.rowsBetween(Window.unboundedPreceding, 0))
    )

    # Simple funnel counts per session
    funnel = (sessions
        .groupBy("user_id","session_id")
        .agg(F.collect_set("url").alias("pages"))
        .withColumn("landed", F.array_contains("pages", F.lit("/")))
        .withColumn("product", F.array_contains("pages", F.lit("/product")))
        .withColumn("cart", F.array_contains("pages", F.lit("/cart")))
        .withColumn("checkout", F.array_contains("pages", F.lit("/checkout")))
    )

    funnel.write.mode("overwrite").parquet(f"{args.outp}/funnel")

    spark.stop()

if __name__ == "__main__":
    main()
