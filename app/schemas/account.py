from pydantic import BaseModel, ConfigDict


class AccountCreate(BaseModel):
    """Schema de entrada para criação de conta bancária (D-08 — saldo inicial fornecido no POST)."""

    owner: str
    initial_balance_cents: int = 0

    model_config = ConfigDict(json_schema_extra={"example": {"owner": "Alice", "initial_balance_cents": 10000}})


class AccountResponse(BaseModel):
    """Schema de saída para conta bancária. Todos os valores monetários em centavos (D-02)."""

    id: int
    owner: str
    balance_cents: int

    model_config = ConfigDict(from_attributes=True)
