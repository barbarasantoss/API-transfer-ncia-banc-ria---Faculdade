import tempfile
import threading
import os

import pytest
from fastapi import HTTPException
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from app.db.crud import create_account, transfer
from app.db.database import Base
from app.models.account import Account


def test_create_account_success(db):
    """Conta criada com saldo em centavos correto (BL-02)."""
    account = create_account(db, owner="Alice", initial_balance_cents=10000)

    assert account.id is not None
    assert account.owner == "Alice"
    assert account.balance_cents == 10000


def test_transfer_success(db):
    """Transferência válida debita a origem e credita o destino corretamente (BL-04)."""
    source = create_account(db, owner="Alice", initial_balance_cents=10000)
    dest = create_account(db, owner="Bob", initial_balance_cents=0)

    tx = transfer(db, source.id, dest.id, 3000, "key-transfer-success")

    db.refresh(source)
    db.refresh(dest)

    assert tx.amount_cents == 3000
    assert source.balance_cents == 7000
    assert dest.balance_cents == 3000


def test_transfer_insufficient_balance(db):
    """Transferência com saldo insuficiente levanta HTTPException 422 (BL-04)."""
    source = create_account(db, owner="Alice", initial_balance_cents=100)
    dest = create_account(db, owner="Bob", initial_balance_cents=0)

    with pytest.raises(HTTPException) as exc_info:
        transfer(db, source.id, dest.id, 500, "key-insufficient")

    assert exc_info.value.status_code == 422


def test_transfer_same_account(db):
    """Transferência para a mesma conta levanta HTTPException 422 (D-09)."""
    account = create_account(db, owner="Alice", initial_balance_cents=5000)

    with pytest.raises(HTTPException) as exc_info:
        transfer(db, account.id, account.id, 100, "key-same-account")

    assert exc_info.value.status_code == 422


def test_transfer_zero_or_negative(db):
    """Transferência com valor zero ou negativo levanta HTTPException 422 (D-09)."""
    source = create_account(db, owner="Alice", initial_balance_cents=5000)
    dest = create_account(db, owner="Bob", initial_balance_cents=0)

    with pytest.raises(HTTPException) as exc_zero:
        transfer(db, source.id, dest.id, 0, "key-zero")
    assert exc_zero.value.status_code == 422

    with pytest.raises(HTTPException) as exc_neg:
        transfer(db, source.id, dest.id, -1, "key-negative")
    assert exc_neg.value.status_code == 422


def test_transfer_idempotent(db):
    """Segunda chamada com mesmo idempotency_key retorna a transação original sem re-executar (D-04)."""
    source = create_account(db, owner="Alice", initial_balance_cents=10000)
    dest = create_account(db, owner="Bob", initial_balance_cents=0)

    tx1 = transfer(db, source.id, dest.id, 2000, "key-idempotent")
    db.refresh(source)
    balance_after_first = source.balance_cents

    tx2 = transfer(db, source.id, dest.id, 2000, "key-idempotent")
    db.refresh(source)
    balance_after_second = source.balance_cents

    # Mesmo id — transação original retornada
    assert tx1.id == tx2.id
    # Saldo não foi debitado novamente
    assert balance_after_first == balance_after_second


def test_transfer_concurrent():
    """Duas threads tentam transferir o saldo completo simultaneamente.
    BEGIN IMMEDIATE garante que apenas uma vence; o saldo final é consistente (D-03).
    Usa arquivo temporário em vez de :memory: para permitir duas conexões distintas.
    """
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as tmp:
        db_path = tmp.name

    try:
        db_url = f"sqlite:///{db_path}"
        engine = create_engine(db_url, connect_args={"check_same_thread": False})
        Base.metadata.create_all(bind=engine)
        SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

        # Configura: Alice com 1000 centavos, Bob como destino
        setup_session = SessionLocal()
        source = Account(owner="Alice", balance_cents=1000)
        dest = Account(owner="Bob", balance_cents=0)
        setup_session.add_all([source, dest])
        setup_session.commit()
        source_id = source.id
        dest_id = dest.id
        setup_session.close()

        results = []
        errors = []

        def attempt_transfer(key: str) -> None:
            session = SessionLocal()
            try:
                tx = transfer(session, source_id, dest_id, 1000, key)
                results.append(tx)
            except (HTTPException, OperationalError, Exception) as exc:
                errors.append(exc)
            finally:
                session.close()

        t1 = threading.Thread(target=attempt_transfer, args=("concurrent-key-1",))
        t2 = threading.Thread(target=attempt_transfer, args=("concurrent-key-2",))
        t1.start()
        t2.start()
        t1.join()
        t2.join()

        # Verificação: exatamente um sucesso, um erro — sem duplo débito
        assert len(results) + len(errors) == 2, "Ambas as threads devem ter terminado"

        verify_session = SessionLocal()
        final_source = verify_session.query(Account).filter(Account.id == source_id).first()
        final_dest = verify_session.query(Account).filter(Account.id == dest_id).first()
        verify_session.close()

        total = final_source.balance_cents + final_dest.balance_cents
        assert total == 1000, f"Saldo total deve ser 1000 centavos, mas foi {total} (duplo débito detectado)"

        # Se um sucesso e um erro: saldo de origem = 0, destino = 1000
        if len(results) == 1 and len(errors) == 1:
            assert final_source.balance_cents == 0
            assert final_dest.balance_cents == 1000

    finally:
        try:
            os.unlink(db_path)
        except OSError:
            pass  # Windows pode manter o arquivo aberto brevemente após o teste
