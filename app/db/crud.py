from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.account import Account
from app.models.transaction import Transaction


def create_account(db: Session, owner: str, initial_balance_cents: int) -> Account:
    """Cria uma nova conta bancária com saldo inicial em centavos.

    Args:
        db: Sessão do banco de dados.
        owner: Nome do titular da conta.
        initial_balance_cents: Saldo inicial em centavos (D-02 — sem floats).

    Returns:
        A conta recém-criada.
    """
    account = Account(owner=owner, balance_cents=initial_balance_cents)
    db.add(account)
    db.commit()
    db.refresh(account)
    return account


def get_account(db: Session, account_id: int) -> Account | None:
    """Busca uma conta pelo ID.

    Args:
        db: Sessão do banco de dados.
        account_id: ID da conta a ser buscada.

    Returns:
        A conta encontrada, ou None se não existir.
    """
    return db.query(Account).filter(Account.id == account_id).first()


def get_transactions(db: Session, account_id: int) -> list[Transaction]:
    """Retorna o histórico de transações de uma conta (como origem ou destino).

    Args:
        db: Sessão do banco de dados.
        account_id: ID da conta cujo histórico será retornado.

    Returns:
        Lista de transações em que a conta é origem ou destino.
    """
    return (
        db.query(Transaction)
        .filter(
            (Transaction.from_account_id == account_id)
            | (Transaction.to_account_id == account_id)
        )
        .all()
    )


def transfer(
    db: Session,
    from_id: int,
    to_id: int,
    amount_cents: int,
    idempotency_key: str,
) -> Transaction:
    """Executa uma transferência entre contas com garantias de atomicidade e idempotência.

    Regras de negócio aplicadas:
    - D-03: Usa BEGIN IMMEDIATE para evitar leitura suja em SQLite concorrente.
      O BEGIN IMMEDIATE é emitido via exec_driver_sql na conexão subjacente,
      após fechar qualquer transação implícita aberta pelo SQLAlchemy.
    - D-04: Idempotência — se idempotency_key já existe, retorna a transação original.
    - D-09: Rejeita amount_cents <= 0, from_id == to_id, e saldo insuficiente.
    - BL-04: Debita a conta de origem e credita a conta de destino atomicamente.

    Args:
        db: Sessão do banco de dados.
        from_id: ID da conta de origem.
        to_id: ID da conta de destino.
        amount_cents: Valor da transferência em centavos (D-02 — sem floats).
        idempotency_key: Chave de idempotência única para esta operação.

    Returns:
        A transação criada (ou a existente, se idempotente).

    Raises:
        HTTPException 422: Se amount_cents <= 0, from_id == to_id, ou saldo insuficiente.
        HTTPException 404: Se a conta de origem ou destino não existir.
    """
    # D-09: Validações de entrada realizadas ANTES do BEGIN IMMEDIATE para evitar
    # deixar uma transação aberta em caso de rejeição imediata.
    if amount_cents <= 0:
        raise HTTPException(
            status_code=422,
            detail="O valor da transferência deve ser maior que zero.",
        )

    if from_id == to_id:
        raise HTTPException(
            status_code=422,
            detail="A conta de origem e destino não podem ser iguais.",
        )

    # D-03: BEGIN IMMEDIATE — adquire lock de escrita imediatamente para prevenir
    # leituras concorrentes inconsistentes no SQLite.
    # exec_driver_sql opera na conexão subjacente sem interferir no estado do ORM.
    conn = db.connection()
    conn.exec_driver_sql("BEGIN IMMEDIATE")

    # D-04: Idempotência — retorna transação existente sem re-executar
    existing = (
        db.query(Transaction)
        .filter(Transaction.idempotency_key == idempotency_key)
        .first()
    )
    if existing is not None:
        return existing

    # Carrega as contas (dentro do lock BEGIN IMMEDIATE)
    from_account = db.query(Account).filter(Account.id == from_id).first()
    if from_account is None:
        raise HTTPException(status_code=404, detail=f"Conta de origem {from_id} não encontrada.")

    to_account = db.query(Account).filter(Account.id == to_id).first()
    if to_account is None:
        raise HTTPException(status_code=404, detail=f"Conta de destino {to_id} não encontrada.")

    # BL-04 / D-09: Saldo insuficiente
    if from_account.balance_cents < amount_cents:
        raise HTTPException(
            status_code=422,
            detail="Saldo insuficiente para realizar a transferência.",
        )

    # Débito e crédito atômicos
    from_account.balance_cents -= amount_cents
    to_account.balance_cents += amount_cents

    tx = Transaction(
        idempotency_key=idempotency_key,
        from_account_id=from_id,
        to_account_id=to_id,
        amount_cents=amount_cents,
    )
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx
