import argparse
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from common.session import build
from common.schemas import usage_schema, pricing_schema, accounts_schema
from common.io import write_partitioned

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="outp", required=True)
    args = p.parse_args()

    spark = build("cost-lakehouse")
    usage = (spark.read.schema(usage_schema).json(f"{args.inp}/usage/*.json")
             .withColumn("dt", F.to_date("ts")))

    pricing = spark.read.schema(pricing_schema).csv(f"{args.inp}/pricing/*.csv", header=True)
    accounts = spark.read.schema(accounts_schema).csv(f"{args.inp}/accounts/*.csv", header=True)

    # time-bounded pricing: pick last price <= ts per (service, region)
    w = Window.partitionBy("service", "region").orderBy(F.col("effective_from").cast("timestamp")).rangeBetween(Window.unboundedPreceding, 0)
    priced = (usage
        .join(pricing
              .withColumn("effective_from", F.col("effective_from").cast("timestamp")), on=["service","region","unit"], how="left")
        .where(F.col("effective_from") <= F.col("ts"))
        .withColumn("price_per_unit", F.last("price_per_unit", ignorenulls=True).over(w))
        .drop("effective_from"))

    costs = priced.withColumn("cost", F.col("usage_qty") * F.col("price_per_unit"))
    daily = (costs
        .groupBy("tenant_id","account_id","region","dt")
        .agg(F.sum("cost").alias("daily_cost"), F.sum("usage_qty").alias("daily_usage")))

    # top 3 services by cost per tenant/day
    by_svc = (costs.groupBy("tenant_id","dt","service").agg(F.sum("cost").alias("svc_cost")))
    w2 = Window.partitionBy("tenant_id","dt").orderBy(F.desc("svc_cost"))
    top3 = (by_svc.withColumn("rnk", F.row_number().over(w2)).where("rnk<=3"))

    # join accounts (could broadcast in practice)
    out = (daily.join(accounts, on=["tenant_id","account_id","region"], how="left"))

    write_partitioned(out, f"{args.outp}/daily_cost", ["dt","region"])
    write_partitioned(top3, f"{args.outp}/top_services", ["dt"])

    spark.stop()

if __name__ == "__main__":
    main()
