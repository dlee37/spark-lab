from pyspark.sql.types import (
    StructType, StructField, StringType, IntegerType, LongType, DoubleType,
    TimestampType, DateType, ArrayType, MapType
)

usage_schema = StructType([
    StructField("tenant_id", StringType(), False),
    StructField("account_id", StringType(), False),
    StructField("service", StringType(), False),
    StructField("resource_id", StringType(), False),
    StructField("usage_qty", DoubleType(), False),
    StructField("unit", StringType(), False),
    StructField("region", StringType(), False),
    StructField("ts", TimestampType(), False),
])

pricing_schema = StructType([
    StructField("service", StringType(), False),
    StructField("unit", StringType(), False),
    StructField("price_per_unit", DoubleType(), False),
    StructField("region", StringType(), False),
    StructField("effective_from", TimestampType(), False),
])

accounts_schema = StructType([
    StructField("tenant_id", StringType(), False),
    StructField("account_id", StringType(), False),
    StructField("org_name", StringType(), True),
    StructField("region", StringType(), False),
])

clickstream_schema = StructType([
    StructField("user_id", StringType(), False),
    StructField("ts", TimestampType(), False),
    StructField("url", StringType(), False),
    StructField("referrer", StringType(), True),
    StructField("ua", StringType(), True),
    StructField("campaign", StringType(), True),
])

transactions_schema = StructType([
    StructField("user_id", StringType(), False),
    StructField("item_id", StringType(), False),
    StructField("qty", IntegerType(), False),
    StructField("price", DoubleType(), False),
    StructField("ts", TimestampType(), False),
])

items_schema = StructType([
    StructField("item_id", StringType(), False),
    StructField("category", StringType(), False),
    StructField("tags", ArrayType(StringType()), True),
    StructField("attributes", MapType(StringType(), StringType()), True),
    StructField("effective_from", TimestampType(), True),
])

users_schema = StructType([
    StructField("user_id", StringType(), False),
    StructField("country", StringType(), True),
    StructField("signup_dt", DateType(), True),
])

sensors_schema = StructType([
    StructField("device_id", StringType(), False),
    StructField("ts", TimestampType(), False),
    StructField("reading", DoubleType(), False),
])

devices_schema = StructType([
    StructField("device_id", StringType(), False),
    StructField("site", StringType(), False),
    StructField("threshold", DoubleType(), False),
])
