from fastapi import APIRouter, Depends, Response
from sqlalchemy.orm import Session

from app.db.crud import transfer
from app.db.database import get_db
from app.models.transaction import Transaction
from app.schemas.transaction import TransactionResponse, TransferRequest

router = APIRouter(prefix="/transfers", tags=["transfers"])


@router.post("/", response_model=TransactionResponse)
def post_transfer(
    body: TransferRequest,
    response: Response,
    db: Session = Depends(get_db),
) -> TransactionResponse:
    """Executa uma transferência entre contas.

    - D-04: Idempotência — se idempotency_key já foi usada, retorna a transação original com 200.
    - D-03: Usa BEGIN IMMEDIATE para garantir consistência em cenários concorrentes.
    - D-09: Rejeita amount_cents <= 0 e from_account_id == to_account_id.
    - BL-04: Rejeita saldo insuficiente.

    Retorna 201 para nova transferência, 200 para replay idempotente.
    """
    # Verifica se a chave já existe antes de executar (para determinar o status code)
    is_replay = (
        db.query(Transaction)
        .filter(Transaction.idempotency_key == body.idempotency_key)
        .first()
    ) is not None

    tx = transfer(
        db,
        from_id=body.from_account_id,
        to_id=body.to_account_id,
        amount_cents=body.amount_cents,
        idempotency_key=body.idempotency_key,
    )

    response.status_code = 200 if is_replay else 201
    return tx
