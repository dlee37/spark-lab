from __future__ import annotations
import argparse
from pyspark.sql import DataFrame, functions as F
from pyspark.sql.window import Window
from common.session import build
from common.schemas import usage_schema, pricing_schema, accounts_schema

# TODO: Implement these small, testable functions. Keep side-effects (I/O) in main().

def load_usage(spark, path: str) -> DataFrame:
    """Read JSON usage with schema and add a `dt` column = to_date(ts)."""
    raise NotImplementedError

def load_pricing(spark, path: str) -> DataFrame:
    """Read CSV pricing with schema and cast effective_from to timestamp."""
    raise NotImplementedError

def load_accounts(spark, path: str) -> DataFrame:
    """Read CSV accounts with schema."""
    raise NotImplementedError

def apply_time_bounded_price(usage: DataFrame, pricing: DataFrame) -> DataFrame:
    """
    For each (service, region, unit), use the last price_per_unit where effective_from <= ts.
    Hint: window by service, region, unit ordered by effective_from; use last(..., ignorenulls=True)
    """
    raise NotImplementedError

def compute_daily_costs(df: DataFrame) -> DataFrame:
    """Group by tenant_id, account_id, region, dt and compute daily_cost and daily_usage."""
    raise NotImplementedError

def top_services_by_tenant_day(costed: DataFrame, k: int = 3) -> DataFrame:
    """
    Top-K services by cost per (tenant_id, dt).
    Output: tenant_id, dt, service, svc_cost, rnk.
    """
    raise NotImplementedError

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--in", dest="inp", required=True)
    parser.add_argument("--out", dest="outp", required=True)
    args = parser.parse_args()

    spark = build("cost-lakehouse")

    usage = load_usage(spark, f"{args.inp}/usage/*.json")
    pricing = load_pricing(spark, f"{args.inp}/pricing/*.csv")
    accounts = load_accounts(spark, f"{args.inp}/accounts/*.csv")

    priced = apply_time_bounded_price(usage, pricing)
    costs = priced.withColumn("cost", F.col("usage_qty") * F.col("price_per_unit"))
    daily = compute_daily_costs(costs)
    top3 = top_services_by_tenant_day(costs, k=3)

    # TODO: join accounts and write partitioned outputs (dt, region) for daily; (dt) for top3
    raise NotImplementedError

if __name__ == "__main__":
    main()
