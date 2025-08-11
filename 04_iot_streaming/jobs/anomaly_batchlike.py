import argparse
from pyspark.sql import functions as F
from pyspark.sql.window import Window
from common.session import build
from common.schemas import sensors_schema, devices_schema

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--in", dest="inp", required=True)
    p.add_argument("--out", dest="outp", required=True)
    args = p.parse_args()

    spark = build("iot-anomaly")
    sensors = spark.read.schema(sensors_schema).csv(f"{args.inp}/sensors/sensors.csv", header=True)
    sensors = sensors.withColumn("ts", F.col("ts").cast("timestamp")).withColumn("dt", F.to_date("ts"))
    devices = spark.read.schema(devices_schema).csv(f"{args.inp}/devices/devices.csv", header=True)

    w = Window.partitionBy("device_id").orderBy(F.col("ts")).rowsBetween(-100, 0)
    stats = (sensors
        .withColumn("mean", F.avg("reading").over(w))
        .withColumn("std", F.stddev_pop("reading").over(w))
        .withColumn("z", (F.col("reading")-F.col("mean"))/F.col("std"))
    )
    enriched = stats.join(devices, on="device_id", how="left")
    alerts = enriched.where((F.abs("z") > 3) | (F.col("reading") > F.col("threshold")))

    enriched.write.mode("overwrite").partitionBy("dt").parquet(f"{args.outp}/stats")
    alerts.write.mode("overwrite").partitionBy("dt").parquet(f"{args.outp}/alerts")

    spark.stop()

if __name__ == "__main__":
    main()
