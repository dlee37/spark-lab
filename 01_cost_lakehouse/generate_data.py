import os, argparse, random, math
from datetime import datetime, timedelta
import pandas as pd
from pathlib import Path

SERVICES = ["compute", "storage", "network", "database", "ai"]
REGIONS = ["us-phx-1", "us-ashburn-1", "eu-frankfurt-1", "ap-seoul-1"]
UNITS = {"compute": "hours", "storage": "GB", "network": "GB", "database": "hours", "ai": "tokens"}

def main():
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--days", type=int, default=7)
    p.add_argument("--tenants", type=int, default=20)
    args = p.parse_args()

    out = Path(args.out)
    (out / "usage").mkdir(parents=True, exist_ok=True)
    (out / "pricing").mkdir(parents=True, exist_ok=True)
    (out / "accounts").mkdir(parents=True, exist_ok=True)

    start = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0) - timedelta(days=args.days)

    # accounts
    rows = []
    for t in range(args.tenants):
        tenant = f"T{t:03d}"
        for a in range(random.randint(2, 5)):
            rows.append({
                "tenant_id": tenant,
                "account_id": f"A{t:03d}-{a:02d}",
                "org_name": f"Org-{t}",
                "region": random.choice(REGIONS)
            })
    pd.DataFrame(rows).to_csv(out / "accounts" / "accounts.csv", index=False)

    # pricing (simple step changes)
    pr = []
    for svc in SERVICES:
        for reg in REGIONS:
            base = random.uniform(0.01, 0.5)
            for k in range(3):
                pr.append({
                    "service": svc, "unit": UNITS[svc], "price_per_unit": round(base*(1+0.05*k), 4),
                    "region": reg, "effective_from": (start + timedelta(days=k*3)).isoformat()
                })
    pd.DataFrame(pr).to_csv(out / "pricing" / "pricing.csv", index=False)

    # usage
    urows = []
    for d in range(args.days):
        day = start + timedelta(days=d)
        for _ in range(5000):
            svc = random.choices(SERVICES, weights=[5,4,3,2,1])[0]
            qty = abs(random.gauss(10 if svc=="compute" else 5, 3))
            urows.append({
                "tenant_id": f"T{random.randint(0,args.tenants-1):03d}",
                "account_id": f"A{random.randint(0,args.tenants-1):03d}-{random.randint(0,4):02d}",
                "service": svc,
                "resource_id": f"res-{random.randint(1,2000)}",
                "usage_qty": round(qty, 3),
                "unit": UNITS[svc],
                "region": random.choice(REGIONS),
                "ts": (day + timedelta(minutes=random.randint(0, 1435))).isoformat()
            })
        pd.DataFrame(urows).to_json(out / "usage" / f"usage_{day.date()}.json", orient="records", lines=True)
        urows.clear()

if __name__ == "__main__":
    main()
