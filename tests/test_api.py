import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.database import Base, get_db
from app.main import app

# Banco de dados em memória exclusivo para testes de API
_TEST_ENGINE = create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
)
_TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=_TEST_ENGINE)


def override_get_db():
    """Substitui a dependência get_db pelo banco de dados de teste em memória."""
    Base.metadata.create_all(bind=_TEST_ENGINE)
    db = _TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def reset_db():
    """Recria as tabelas antes de cada teste para garantir isolamento."""
    Base.metadata.drop_all(bind=_TEST_ENGINE)
    Base.metadata.create_all(bind=_TEST_ENGINE)
    yield


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


def test_post_accounts_success(client):
    """POST /accounts retorna 201 e dados corretos (BL-02)."""
    response = client.post("/accounts/", json={"owner": "Alice", "initial_balance_cents": 10000})

    assert response.status_code == 201
    data = response.json()
    assert data["owner"] == "Alice"
    assert data["balance_cents"] == 10000
    assert "id" in data


def test_get_account_balance(client):
    """GET /accounts/{id} retorna saldo correto (BL-03)."""
    create_resp = client.post("/accounts/", json={"owner": "Bob", "initial_balance_cents": 5000})
    account_id = create_resp.json()["id"]

    response = client.get(f"/accounts/{account_id}")

    assert response.status_code == 200
    assert response.json()["balance_cents"] == 5000


def test_post_transfer_success(client):
    """POST /transfers retorna 201 para nova transferência válida (BL-04)."""
    source_id = client.post("/accounts/", json={"owner": "Alice", "initial_balance_cents": 10000}).json()["id"]
    dest_id = client.post("/accounts/", json={"owner": "Bob", "initial_balance_cents": 0}).json()["id"]

    response = client.post(
        "/transfers/",
        json={
            "from_account_id": source_id,
            "to_account_id": dest_id,
            "amount_cents": 3000,
            "idempotency_key": "api-test-transfer-001",
        },
    )

    assert response.status_code == 201
    data = response.json()
    assert data["amount_cents"] == 3000
    assert data["from_account_id"] == source_id
    assert data["to_account_id"] == dest_id


def test_post_transfer_idempotent(client):
    """Segunda chamada com mesmo idempotency_key retorna 200 (D-04)."""
    source_id = client.post("/accounts/", json={"owner": "Alice", "initial_balance_cents": 10000}).json()["id"]
    dest_id = client.post("/accounts/", json={"owner": "Bob", "initial_balance_cents": 0}).json()["id"]

    payload = {
        "from_account_id": source_id,
        "to_account_id": dest_id,
        "amount_cents": 2000,
        "idempotency_key": "api-idempotent-key",
    }

    first_response = client.post("/transfers/", json=payload)
    assert first_response.status_code == 201

    second_response = client.post("/transfers/", json=payload)
    assert second_response.status_code == 200
    assert first_response.json()["id"] == second_response.json()["id"]


def test_get_transactions(client):
    """GET /accounts/{id}/transactions retorna histórico correto (BL-05)."""
    source_id = client.post("/accounts/", json={"owner": "Alice", "initial_balance_cents": 10000}).json()["id"]
    dest_id = client.post("/accounts/", json={"owner": "Bob", "initial_balance_cents": 0}).json()["id"]

    client.post(
        "/transfers/",
        json={
            "from_account_id": source_id,
            "to_account_id": dest_id,
            "amount_cents": 1500,
            "idempotency_key": "history-key-001",
        },
    )

    response = client.get(f"/accounts/{source_id}/transactions")

    assert response.status_code == 200
    transactions = response.json()
    assert len(transactions) == 1
    assert transactions[0]["amount_cents"] == 1500


def test_post_transfer_insufficient(client):
    """POST /transfers retorna 422 para saldo insuficiente (BL-04)."""
    source_id = client.post("/accounts/", json={"owner": "Alice", "initial_balance_cents": 100}).json()["id"]
    dest_id = client.post("/accounts/", json={"owner": "Bob", "initial_balance_cents": 0}).json()["id"]

    response = client.post(
        "/transfers/",
        json={
            "from_account_id": source_id,
            "to_account_id": dest_id,
            "amount_cents": 500,
            "idempotency_key": "insufficient-key",
        },
    )

    assert response.status_code == 422


def test_post_transfer_same_account(client):
    """POST /transfers retorna 422 quando origem e destino são a mesma conta (D-09)."""
    account_id = client.post("/accounts/", json={"owner": "Alice", "initial_balance_cents": 5000}).json()["id"]

    response = client.post(
        "/transfers/",
        json={
            "from_account_id": account_id,
            "to_account_id": account_id,
            "amount_cents": 100,
            "idempotency_key": "same-account-key",
        },
    )

    assert response.status_code == 422
