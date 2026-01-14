from fastapi import FastAPI, Depends
from sqlalchemy.orm import Session
from sqlalchemy import text

from app.deps import get_db
from app.security import require_api_key
from app.schemas import KPIOut, DefaultRateOut

app = FastAPI(title="Risk Reporting API")

@app.get("/health")
def health():
    return {"status": "ok"}

@app.get("/kpis/portfolio", response_model=list[KPIOut], dependencies=[Depends(require_api_key)])
def portfolio_kpis(db: Session = Depends(get_db), limit: int = 24):
    q = text('''
        SELECT
          month,
          SUM(ead) AS total_ead,
          SUM(CASE WHEN is_default THEN ead ELSE 0 END) AS defaulted_ead,
          COUNT(DISTINCT contract_id) AS active_contracts
        FROM exposures_monthly
        GROUP BY month
        ORDER BY month DESC
        LIMIT :limit
    ''')
    rows = db.execute(q, {"limit": limit}).mappings().all()
    out = []
    for r in rows:
        total = float(r["total_ead"] or 0.0)
        defaulted = float(r["defaulted_ead"] or 0.0)
        out.append({
            "month": r["month"],
            "total_ead": total,
            "defaulted_ead": defaulted,
            "defaulted_share": (defaulted / total) if total else 0.0,
            "active_contracts": int(r["active_contracts"] or 0),
        })
    return list(reversed(out))

@app.get("/kpis/default-rates", response_model=list[DefaultRateOut], dependencies=[Depends(require_api_key)])
def default_rates(db: Session = Depends(get_db), limit_months: int = 12):
    q = text('''
      WITH last_months AS (
        SELECT DISTINCT month
        FROM exposures_monthly
        ORDER BY month DESC
        LIMIT :limit_months
      ),
      joined AS (
        SELECT
          e.month,
          c.segment,
          COUNT(DISTINCT e.contract_id) AS contracts,
          COUNT(DISTINCT CASE WHEN e.is_default THEN e.contract_id END) AS defaulted_contracts
        FROM exposures_monthly e
        JOIN clients c ON c.client_id = e.client_id
        WHERE e.month IN (SELECT month FROM last_months)
        GROUP BY e.month, c.segment
      )
      SELECT
        month,
        segment,
        contracts,
        defaulted_contracts,
        (defaulted_contracts::numeric / NULLIF(contracts, 0))::numeric(10,4) AS default_rate
      FROM joined
      ORDER BY month ASC, segment ASC;
    ''')
    rows = db.execute(q, {"limit_months": limit_months}).mappings().all()
    return [{
        "month": r["month"],
        "segment": r["segment"],
        "contracts": int(r["contracts"] or 0),
        "defaulted_contracts": int(r["defaulted_contracts"] or 0),
        "default_rate": float(r["default_rate"] or 0.0),
    } for r in rows]
