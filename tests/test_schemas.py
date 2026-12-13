import pytest
from pydantic import ValidationError

from app.schemas.account import AccountCreate
from app.schemas.transaction import TransferRequest


def test_account_create_valid():
    """Schema AccountCreate aceita dados válidos sem erros (BL-02)."""
    schema = AccountCreate(owner="Alice", initial_balance_cents=10000)

    assert schema.owner == "Alice"
    assert schema.initial_balance_cents == 10000


def test_transfer_request_invalid_amount():
    """TransferRequest rejeita amount_cents <= 0 com ValidationError (D-09)."""
    with pytest.raises(ValidationError):
        TransferRequest(
            from_account_id=1,
            to_account_id=2,
            amount_cents=0,
            idempotency_key="key-invalid",
        )
