from sqlalchemy import Column, Integer, String

from app.db.database import Base


class Account(Base):
    """Representa uma conta bancária com saldo em centavos (INTEGER)."""

    __tablename__ = "accounts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    owner = Column(String, nullable=False)
    balance_cents = Column(Integer, nullable=False, default=0)
