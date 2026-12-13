from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.db.crud import create_account, get_account, get_transactions
from app.db.database import get_db
from app.schemas.account import AccountCreate, AccountResponse
from app.schemas.transaction import TransactionResponse

router = APIRouter(prefix="/accounts", tags=["accounts"])


@router.post("/", response_model=AccountResponse, status_code=201)
def post_account(body: AccountCreate, db: Session = Depends(get_db)) -> AccountResponse:
    """Cria uma nova conta bancária com saldo inicial em centavos.

    - D-08: O saldo inicial é fornecido no momento do cadastro. Não existe endpoint de depósito.
    - D-02: `initial_balance_cents` é INTEGER (centavos). Sem floats.
    """
    account = create_account(db, owner=body.owner, initial_balance_cents=body.initial_balance_cents)
    return account


@router.get("/{account_id}", response_model=AccountResponse)
def get_account_endpoint(account_id: int, db: Session = Depends(get_db)) -> AccountResponse:
    """Retorna os dados de uma conta pelo ID.

    Retorna 404 se a conta não existir.
    """
    account = get_account(db, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Conta {account_id} não encontrada.")
    return account


@router.get("/{account_id}/transactions", response_model=list[TransactionResponse])
def get_account_transactions(account_id: int, db: Session = Depends(get_db)) -> list[TransactionResponse]:
    """Retorna o histórico de transferências de uma conta (como origem ou destino).

    Retorna 404 se a conta não existir.
    """
    account = get_account(db, account_id)
    if account is None:
        raise HTTPException(status_code=404, detail=f"Conta {account_id} não encontrada.")
    return get_transactions(db, account_id)
