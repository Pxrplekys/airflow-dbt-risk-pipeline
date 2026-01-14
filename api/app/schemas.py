from pydantic import BaseModel

class KPIOut(BaseModel):
    month: str
    total_ead: float
    defaulted_ead: float
    defaulted_share: float
    active_contracts: int

class DefaultRateOut(BaseModel):
    month: str
    segment: str
    default_rate: float
    contracts: int
    defaulted_contracts: int
