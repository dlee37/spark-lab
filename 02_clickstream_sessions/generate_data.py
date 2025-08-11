import argparse, random
from datetime import datetime, timedelta
from pathlib import Path
import pandas as pd

URLS = ["/", "/product", "/cart", "/checkout", "/search"]
CAMPAIGNS = ["summer", "retarget", "brand", None]
REFS = [None, "google", "email", "social"]

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--users", type=int, default=1000)
    p.add_argument("--events", type=int, default=20000)
    args = p.parse_args()

    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    start = datetime.utcnow() - timedelta(days=2)
    rows = []
    for i in range(args.events):
        rows.append({
            "user_id": f"U{random.randint(1,args.users)}",
            "ts": (start + timedelta(minutes=random.randint(0, 2*24*60))).isoformat(),
            "url": random.choice(URLS),
            "referrer": random.choice(REFS),
            "ua": "Chrome/120" if random.random()<0.7 else "Safari/17",
            "campaign": random.choice(CAMPAIGNS),
        })
    pd.DataFrame(rows).to_csv(out/"events.csv", index=False)

if __name__ == "__main__":
    main()
