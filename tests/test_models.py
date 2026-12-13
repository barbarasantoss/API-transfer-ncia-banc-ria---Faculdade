import pytest
from sqlalchemy.exc import IntegrityError

from app.models.account import Account
from app.models.transaction import Transaction


def test_create_account(db):
    """Verifica que uma conta é criada com id, owner e balance_cents corretos."""
    account = Account(owner="Alice", balance_cents=5000)
    db.add(account)
    db.commit()
    db.refresh(account)

    assert account.id is not None
    assert account.owner == "Alice"
    assert account.balance_cents == 5000


def test_create_transaction(db):
    """Verifica que uma transação é criada com todos os campos corretos."""
    source = Account(owner="Alice", balance_cents=10000)
    dest = Account(owner="Bob", balance_cents=0)
    db.add_all([source, dest])
    db.commit()
    db.refresh(source)
    db.refresh(dest)

    tx = Transaction(
        idempotency_key="key-001",
        from_account_id=source.id,
        to_account_id=dest.id,
        amount_cents=3000,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)

    assert tx.id is not None
    assert tx.idempotency_key == "key-001"
    assert tx.from_account_id == source.id
    assert tx.to_account_id == dest.id
    assert tx.amount_cents == 3000
    assert tx.created_at is not None


def test_idempotency_key_unique(db):
    """Verifica que inserir duas transações com o mesmo idempotency_key lança IntegrityError (D-04)."""
    source = Account(owner="Alice", balance_cents=20000)
    dest = Account(owner="Bob", balance_cents=0)
    db.add_all([source, dest])
    db.commit()
    db.refresh(source)
    db.refresh(dest)

    tx1 = Transaction(
        idempotency_key="duplicate-key",
        from_account_id=source.id,
        to_account_id=dest.id,
        amount_cents=1000,
    )
    db.add(tx1)
    db.commit()

    tx2 = Transaction(
        idempotency_key="duplicate-key",
        from_account_id=source.id,
        to_account_id=dest.id,
        amount_cents=500,
    )
    db.add(tx2)

    with pytest.raises(IntegrityError):
        db.commit()
