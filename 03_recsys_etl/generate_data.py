import argparse, random
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

CATS = ["electronics","books","toys","beauty"]
def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--users", type=int, default=1000)
    p.add_argument("--items", type=int, default=500)
    p.add_argument("--txns", type=int, default=20000)
    args = p.parse_args()

    out = Path(args.out); (out/"transactions").mkdir(parents=True, exist_ok=True)
    (out/"dimensions").mkdir(parents=True, exist_ok=True)
    now = datetime.utcnow()

    users = [{"user_id": f"U{i}", "country": random.choice(["US","KR","DE","IN"]), "signup_dt": (now - timedelta(days=random.randint(1,1000))).date().isoformat()} for i in range(args.users)]
    pd.DataFrame(users).to_csv(out/"dimensions"/"users.csv", index=False)

    items = []
    for i in range(args.items):
        items.append({
            "item_id": f"I{i}",
            "category": random.choice(CATS),
            "tags": str([random.choice(["new","sale","trending","eco","pro"]) for _ in range(random.randint(1,3))]),
            "attributes": str({"color": random.choice(["red","blue","green"]), "size": random.choice(["S","M","L"])}),
            "effective_from": (now - timedelta(days=random.randint(1,365))).isoformat()
        })
    pd.DataFrame(items).to_json(out/"dimensions"/"items.json", orient="records", lines=True)

    txns = []
    for k in range(args.txns):
        txns.append({
            "user_id": f"U{random.randint(0,args.users-1)}",
            "item_id": f"I{random.randint(0,args.items-1)}",
            "qty": random.randint(1,4),
            "price": round(random.uniform(5,200),2),
            "ts": (now - timedelta(days=random.randint(0,60), minutes=random.randint(0,1440))).isoformat()
        })
    pd.DataFrame(txns).to_parquet(out/"transactions"/"transactions.parquet", index=False)

if __name__ == "__main__":
    main()
