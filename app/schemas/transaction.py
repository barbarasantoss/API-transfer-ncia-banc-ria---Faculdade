from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class TransferRequest(BaseModel):
    """Schema de entrada para transferência. amount_cents deve ser > 0 (D-09)."""

    from_account_id: int
    to_account_id: int
    amount_cents: int = Field(gt=0, description="Valor em centavos. Deve ser maior que zero.")
    idempotency_key: str

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "from_account_id": 1,
                "to_account_id": 2,
                "amount_cents": 5000,
                "idempotency_key": "req-abc-123",
            }
        }
    )


class TransactionResponse(BaseModel):
    """Schema de saída para transação. Todos os valores monetários em centavos (D-02)."""

    id: int
    from_account_id: int
    to_account_id: int
    amount_cents: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
