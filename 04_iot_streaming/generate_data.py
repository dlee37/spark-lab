import argparse, random
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--devices", type=int, default=100)
    p.add_argument("--rows", type=int, default=20000)
    args = p.parse_args()

    out = Path(args.out); (out/"sensors").mkdir(parents=True, exist_ok=True); (out/"devices").mkdir(parents=True, exist_ok=True)
    now = datetime.utcnow() - timedelta(hours=6)
    devs = [{"device_id": f"D{i}","site": f"S{random.randint(1,10)}","threshold": round(random.uniform(30,70),2)} for i in range(args.devices)]
    pd.DataFrame(devs).to_csv(out/"devices"/"devices.csv", index=False)

    rows = []
    for k in range(args.rows):
        rows.append({
            "device_id": f"D{random.randint(0,args.devices-1)}",
            "ts": (now + timedelta(seconds=random.randint(0, 6*3600))).isoformat(),
            "reading": round(random.gauss(50, 10), 2)
        })
    pd.DataFrame(rows).to_csv(out/"sensors"/"sensors.csv", index=False)

if __name__ == "__main__":
    main()
