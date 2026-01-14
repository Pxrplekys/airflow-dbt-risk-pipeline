import random
from datetime import date

import pandas as pd
from faker import Faker
from sqlalchemy import text

from app.db import engine
from app.models import Base

fake = Faker("fr_FR")

def _month_range(start_month: date, months: int):
    y, m = start_month.year, start_month.month
    for _ in range(months):
        yield date(y, m, 1)
        m += 1
        if m > 12:
            m = 1
            y += 1

def seed_if_empty():
    Base.metadata.create_all(bind=engine)

    with engine.begin() as conn:
        cnt = conn.execute(text("SELECT COUNT(*) FROM clients")).scalar() or 0
        if cnt > 0:
            print("[seed] already populated")
            return

    random.seed(42)
    n_clients = 1200
    n_contracts = 2200
    start_month = date(2022, 1, 1)
    n_months = 36

    segments = ["Retail", "SME", "Corporate"]
    regions = ["IDF", "NAQ", "ARA", "HDF", "PACA", "OCC", "GES", "BRE"]
    products = ["Loan", "Mortgage", "Auto", "LifeInsurance", "HomeInsurance"]

    clients = []
    for cid in range(1, n_clients + 1):
        seg = random.choices(segments, weights=[0.72, 0.22, 0.06])[0]
        region = random.choice(regions)
        age = random.randint(18, 80)
        income = int(random.gauss(36000, 13000))
        income = max(12000, min(income, 200000))
        clients.append({"client_id": cid, "segment": seg, "region": region, "age": age, "annual_income": income})
    df_clients = pd.DataFrame(clients)

    contracts = []
    for k in range(1, n_contracts + 1):
        client_id = random.randint(1, n_clients)
        product = random.choice(products)
        orig_amount = int(max(1000, random.gauss(28000, 35000)))
        orig_amount = min(orig_amount, 600000)
        rate = round(max(0.5, random.gauss(3.6, 1.3)), 2)
        contracts.append({"contract_id": k, "client_id": client_id, "product": product, "orig_amount": orig_amount, "interest_rate": rate})
    df_contracts = pd.DataFrame(contracts)

    exposures = []
    for _, c in df_contracts.sample(frac=1.0, random_state=42).iterrows():
        seg = df_clients.loc[df_clients["client_id"] == c["client_id"], "segment"].values[0]
        base_pd = {"Retail": 0.010, "SME": 0.020, "Corporate": 0.008}[seg]
        prod_adj = {"Loan": 1.0, "Mortgage": 0.6, "Auto": 1.2, "LifeInsurance": 0.4, "HomeInsurance": 0.3}[c["product"]]
        rate_adj = 1.0 + (float(c["interest_rate"]) - 3.0) * 0.08
        pd_month = max(0.001, base_pd * prod_adj * rate_adj)

        outstanding = float(c["orig_amount"])
        defaulted = False

        for m in _month_range(start_month, n_months):
            if outstanding <= 0:
                break
            paydown = outstanding * random.uniform(0.015, 0.045)
            outstanding = max(0.0, outstanding - paydown)

            if not defaulted and random.random() < pd_month:
                defaulted = True

            exposures.append({"month": m.isoformat(), "contract_id": int(c["contract_id"]), "client_id": int(c["client_id"]), "ead": round(outstanding, 2), "is_default": defaulted})

            if defaulted:
                outstanding = max(0.0, outstanding - outstanding * random.uniform(0.005, 0.02))

    df_exposures = pd.DataFrame(exposures)

    df_clients.to_sql("clients", engine, if_exists="append", index=False)
    df_contracts.to_sql("contracts", engine, if_exists="append", index=False)
    df_exposures.to_sql("exposures_monthly", engine, if_exists="append", index=False)

    print(f"[seed] inserted {len(df_clients)} clients, {len(df_contracts)} contracts, {len(df_exposures)} exposure rows")

if __name__ == "__main__":
    seed_if_empty()
