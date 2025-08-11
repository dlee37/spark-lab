Exercises: partitioned writes, time-bounded joins, window top-K, skew handling, broadcast vs shuffle.

Commands:
```
python 01_cost_lakehouse/generate_data.py --out 01_cost_lakehouse/data
python 01_cost_lakehouse/jobs/daily_costs.py --in 01_cost_lakehouse/data --out 01_cost_lakehouse/out
```
