import argparse
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from common.session import build
from common.schemas import transactions_schema, items_schema, users_schema

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="outp", required=True)
    args = p.parse_args()

    spark = build("recsys-etl")

    txns = spark.read.schema(transactions_schema).parquet(f"{args.inp}/transactions/transactions.parquet")
    items = spark.read.schema(items_schema).json(f"{args.inp}/dimensions/items.json")
    users = spark.read.schema(users_schema).csv(f"{args.inp}/dimensions/users.csv", header=True)

    txns = txns.withColumn("ts", F.col("ts").cast("timestamp"))
    fact_sales = (txns
        .withColumn("amount", F.col("qty")*F.col("price"))
        .withColumn("dt", F.to_date("ts"))
    )
    fact_sales.write.mode("overwrite").partitionBy("dt").parquet(f"{args.outp}/fact_sales")

    # Simple SCD2 for items on effective_from
    w = Window.partitionBy("item_id").orderBy(F.col("effective_from").cast("timestamp"))
    item_scd = (items
        .withColumn("effective_from", F.col("effective_from").cast("timestamp"))
        .withColumn("effective_to", F.lead("effective_from").over(w))
        .withColumn("is_current", F.col("effective_to").isNull())
    )
    item_scd.write.mode("overwrite").parquet(f"{args.outp}/dim_item")

    # co-occurrence: items bought by same user on same day
    pairs = (fact_sales.select("user_id","item_id","dt").dropDuplicates()
        .alias("a").join(fact_sales.select("user_id","item_id","dt").dropDuplicates().alias("b"),
                         on=["user_id","dt"]).where("a.item_id < b.item_id")
        .groupBy("a.item_id","b.item_id").agg(F.count("*").alias("co_count"))
    )
    pairs.write.mode("overwrite").parquet(f"{args.outp}/cooccurrence")

    spark.stop()

if __name__ == "__main__":
    main()
