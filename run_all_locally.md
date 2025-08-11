### Example local run order

```bash
# 01 Cost lakehouse
python 01_cost_lakehouse/generate_data.py --out 01_cost_lakehouse/data
python 01_cost_lakehouse/jobs/daily_costs.py --in 01_cost_lakehouse/data --out 01_cost_lakehouse/out

# 02 Clickstream
python 02_clickstream_sessions/generate_data.py --out 02_clickstream_sessions/data
python 02_clickstream_sessions/jobs/sessionize.py --in 02_clickstream_sessions/data --out 02_clickstream_sessions/out

# 03 Recsys ETL
python 03_recsys_etl/generate_data.py --out 03_recsys_etl/data
python 03_recsys_etl/jobs/build_dims_and_facts.py --in 03_recsys_etl/data --out 03_recsys_etl/out

# 04 IoT (batch-like stats)
python 04_iot_streaming/generate_data.py --out 04_iot_streaming/data
python 04_iot_streaming/jobs/anomaly_batchlike.py --in 04_iot_streaming/data --out 04_iot_streaming/out

# 05 Data Quality
python 05_data_quality/generate_data.py --out 05_data_quality/data
python 05_data_quality/jobs/quality_checks.py --in 05_data_quality/data --out 05_data_quality/out

# 06 Skew lab
python 06_skew_lab/generate_data.py --out 06_skew_lab/data
python 06_skew_lab/jobs/skew_join_demo.py --in 06_skew_lab/data --out 06_skew_lab/out
```
