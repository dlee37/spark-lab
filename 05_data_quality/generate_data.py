import argparse, random
from pathlib import Path
from datetime import datetime, timedelta
import pandas as pd

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--days", type=int, default=3)
    args = p.parse_args()

    out = Path(args.out); (out/"orders").mkdir(parents=True, exist_ok=True); (out/"payments").mkdir(parents=True, exist_ok=True)

    now = datetime.utcnow()
    orders = []
    for d in range(args.days):
        for i in range(1000):
            oid = f"O{d}-{i}"
            orders.append({
                "order_id": oid,
                "user_id": f"U{random.randint(1,500)}",
                "amount": round(random.uniform(10,300),2),
                "ts": (now - timedelta(days=d, minutes=random.randint(0, 1440))).isoformat(),
                "status": random.choice(["NEW","PAID","CANCELLED", None])
            })
    pd.DataFrame(orders).to_csv(out/"orders"/"orders.csv", index=False)

    # payments (intentionally messy: dup rows, nulls)
    pays = []
    for d in range(args.days):
        for i in range(900):
            oid = f"O{d}-{random.randint(0,999)}"
            pays.append({
                "payment_id": f"P{d}-{i}",
                "order_id": oid if random.random()>0.02 else None,
                "amount": round(random.uniform(5,320),2),
                "method": random.choice(["card","paypal","gift", None]),
                "ts": (now - timedelta(days=d, minutes=random.randint(0, 1440))).isoformat()
            })
    # introduce duplicates
    if pays:
        pays.append(pays[0])
        pays.append(pays[1])
    pd.DataFrame(pays).to_csv(out/"payments"/"payments.csv", index=False)

if __name__ == "__main__":
    main()
