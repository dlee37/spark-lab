import argparse, random
from pyspark.sql import functions as F
from common.session import build

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="outp", required=True)
    args = p.parse_args()

    spark = build("skew-lab", configs={"spark.sql.shuffle.partitions": 32})
    left = spark.read.csv(f"{args.inp}/skewed.csv", header=True, inferSchema=True)
    right = left.select("key").distinct().withColumn("weight", F.rand())

    # Baseline shuffle join (will skew)
    joined = left.join(right, on="key", how="left")
    joined.write.mode("overwrite").parquet(f"{args.outp}/baseline")

    # Salting: add random bucket to hot key
    salt_buckets = 16
    left_salted = left.withColumn("salt", F.when(F.col("key")=="HOT", (F.rand()*salt_buckets).cast("int")).otherwise(F.lit(0)))
    right_expanded = right.withColumn("salt", F.explode(F.array([F.lit(i) for i in range(salt_buckets)])))
    salted_join = left_salted.join(right_expanded, on=["key","salt"], how="left")
    salted_join.write.mode("overwrite").parquet(f"{args.outp}/salted")

if __name__ == "__main__":
    main()
