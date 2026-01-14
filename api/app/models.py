from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Numeric, Boolean, Index

class Base(DeclarativeBase):
    pass

class Client(Base):
    __tablename__ = "clients"
    client_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    segment: Mapped[str] = mapped_column(String(20), index=True)
    region: Mapped[str] = mapped_column(String(10), index=True)
    age: Mapped[int] = mapped_column(Integer)
    annual_income: Mapped[int] = mapped_column(Integer)

class Contract(Base):
    __tablename__ = "contracts"
    contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, index=True)
    product: Mapped[str] = mapped_column(String(30), index=True)
    orig_amount: Mapped[float] = mapped_column(Numeric)
    interest_rate: Mapped[float] = mapped_column(Numeric)

class ExposureMonthly(Base):
    __tablename__ = "exposures_monthly"
    month: Mapped[str] = mapped_column(String(10), primary_key=True)  # YYYY-MM-01
    contract_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    client_id: Mapped[int] = mapped_column(Integer, index=True)
    ead: Mapped[float] = mapped_column(Numeric)
    is_default: Mapped[bool] = mapped_column(Boolean, default=False)

Index("ix_expo_contract_month", ExposureMonthly.contract_id, ExposureMonthly.month)
