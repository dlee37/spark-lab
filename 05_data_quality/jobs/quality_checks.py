import argparse
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from common.session import build

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="outp", required=True)
    args = p.parse_args()

    spark = build("data-quality")
    orders = spark.read.csv(f"{args.inp}/orders/orders.csv", header=True, inferSchema=True)
    payments = spark.read.csv(f"{args.inp}/payments/payments.csv", header=True, inferSchema=True)

    # Deterministic dedup by (payment_id, ts) keeping max ts
    w = Window.partitionBy("payment_id").orderBy(F.col("ts").cast("timestamp").desc())
    payments_dedup = (payments
        .withColumn("rn", F.row_number().over(w)).where("rn=1").drop("rn"))

    # Expectations
    bad_orders = orders.where("order_id is null or amount <= 0 or status is null")
    bad_payments = payments_dedup.where("order_id is null or amount <= 0 or method is null")

    # Referential integrity check (orders↔payments)
    orphan_payments = payments_dedup.join(orders.select("order_id").withColumnRenamed("order_id","oid"),
                                          payments_dedup.orderBy(F.monotonically_increasing_id()).orderBy().colRegex("`order_id`")==F.col("oid"),
                                          how="left_anti")

    # Write quarantine & good data
    bad_orders.write.mode("overwrite").parquet(f"{args.outp}/quarantine/orders")
    bad_payments.write.mode("overwrite").parquet(f"{args.outp}/quarantine/payments")
    orphan_payments.write.mode("overwrite").parquet(f"{args.outp}/quarantine/orphan_payments")

    # Simple metrics
    metrics = spark.createDataFrame([
        ("orders_bad", bad_orders.count()),
        ("payments_bad", bad_payments.count()),
        ("payments_orphan", orphan_payments.count())
    ], ["metric","value"])
    metrics.write.mode("overwrite").parquet(f"{args.outp}/metrics")

    spark.stop()

if __name__ == "__main__":
    main()
