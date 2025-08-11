import argparse, random
from pathlib import Path
import pandas as pd

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--rows", type=int, default=200000)
    args = p.parse_args()

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    # 80% hot key 'HOT', rest are distributed among 2000 keys
    data = []
    for i in range(args.rows):
        key = "HOT" if random.random() < 0.8 else f"K{random.randint(1,2000)}"
        data.append({"key": key, "val": random.randint(1,1000)})
    pd.DataFrame(data).to_csv(out/"skewed.csv", index=False)

if __name__ == "__main__":
    main()
