# Spark Lab

A hands-on PySpark lab designed for interview prep. It includes six focused projects that exercise
partitioning, joins, filters, windowing, skew handling, streaming, and data quality.

## Quickstart
```bash
# (Optional) create a venv
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

# Run a generator, then a transform
python 01_cost_lakehouse/generate_data.py --out 01_cost_lakehouse/data
python 01_cost_lakehouse/jobs/daily_costs.py --in 01_cost_lakehouse/data --out 01_cost_lakehouse/out
```

## Tuning toggles to practice
- `spark.sql.shuffle.partitions`
- `spark.sql.adaptive.enabled`, `spark.sql.adaptive.skewJoin.enabled`
- `spark.sql.autoBroadcastJoinThreshold`

Capture before/after run times and Spark UI screenshots while toggling these.

## Projects
- **01_cost_lakehouse** — Cloud Cost Lakehouse (batch)
- **02_clickstream_sessions** — Clickstream Sessionization (batch + micro-batch)
- **03_recsys_etl** — Transactions → Recommendations ETL
- **04_iot_streaming** — IoT Streaming with Stateful Detection
- **05_data_quality** — Data Quality & Dedup Framework
- **06_skew_lab** — Skew & Performance Shootout
