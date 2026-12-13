# Code Summary — API de Transferência entre Contas Bancárias

## Visão Geral

API RESTful construída com FastAPI, SQLAlchemy e SQLite para cadastro de contas bancárias, transferências atômicas com idempotência, e consulta de histórico.

## Arquivos Produzidos

### Configuração do projeto

| Arquivo | Descrição |
|---------|-----------|
| `requirements.txt` | Dependências: fastapi, uvicorn, sqlalchemy, pytest, httpx, anyio, pytest-asyncio |
| `pyproject.toml` | Configuração do pytest: testpaths, asyncio_mode, asyncio_default_fixture_loop_scope |

### Aplicação (`app/`)

| Arquivo | Descrição |
|---------|-----------|
| `app/__init__.py` | Pacote da aplicação |
| `app/main.py` | Instância FastAPI com lifespan (cria tabelas na startup), inclui routers de contas e transferências |
| `app/db/__init__.py` | Pacote de banco de dados |
| `app/db/database.py` | Engine SQLite (`sqlite:///./transferencias.db`), `Base`, `SessionLocal`, `get_db` (dependency) |
| `app/db/crud.py` | Funções de acesso a dados: `create_account`, `get_account`, `get_transactions`, `transfer` (com BEGIN IMMEDIATE, idempotência e validações) |
| `app/models/__init__.py` | Pacote de modelos |
| `app/models/account.py` | Modelo SQLAlchemy `Account` (id, owner, balance_cents INTEGER) |
| `app/models/transaction.py` | Modelo SQLAlchemy `Transaction` (id, idempotency_key UNIQUE, from_account_id FK, to_account_id FK, amount_cents, created_at) |
| `app/schemas/__init__.py` | Pacote de schemas |
| `app/schemas/account.py` | `AccountCreate` (owner, initial_balance_cents), `AccountResponse` (id, owner, balance_cents) |
| `app/schemas/transaction.py` | `TransferRequest` (amount_cents gt=0), `TransactionResponse` |
| `app/routers/__init__.py` | Pacote de routers |
| `app/routers/accounts.py` | POST /accounts/, GET /accounts/{id}, GET /accounts/{id}/transactions |
| `app/routers/transfers.py` | POST /transfers/ (201 novo, 200 idempotente) |

### Testes (`tests/`)

| Arquivo | Testes | Cobertura |
|---------|--------|-----------|
| `tests/__init__.py` | — | Pacote de testes |
| `tests/conftest.py` | — | Fixture `db` com SQLite in-memory, function-scoped |
| `tests/test_models.py` | 3 | Criação de Account, Transaction, constraint UNIQUE de idempotency_key |
| `tests/test_crud.py` | 7 | create_account, transfer (sucesso, saldo insuficiente, mesma conta, zero/negativo, idempotência, concorrência) |
| `tests/test_schemas.py` | 2 | AccountCreate válido, TransferRequest com amount_cents=0 rejeitado |
| `tests/test_api.py` | 7 | POST /accounts 201, GET /accounts saldo, POST /transfers 201/200 idempotente, GET /transactions, 422 insuficiente, 422 mesma conta |

**Total: 19 testes, todos passando.**

### Documentação

| Arquivo | Descrição |
|---------|-----------|
| `README.md` | Instalação, execução, tabela de endpoints, exemplos curl, decisões técnicas |

## Decisões de Implementação

### D-02 — Centavos como INTEGER
`balance_cents` e `amount_cents` são `INTEGER` em todos os modelos e schemas. Sem nenhum uso de `float`.

### D-03 — BEGIN IMMEDIATE
`crud.transfer()` executa `conn.exec_driver_sql("BEGIN IMMEDIATE")` via a conexão subjacente do SQLAlchemy, após validações de entrada (amount > 0, origem ≠ destino), para adquirir lock de escrita antes de ler saldos. Isso previne duplo débito em cenários multi-conexão.

### D-04 — Idempotência
`idempotency_key` tem `UNIQUE` constraint no banco. A função `transfer` verifica a existência da chave antes de executar; se já existe, retorna a transação original. O router retorna HTTP 200 para replays e HTTP 201 para novas transferências.

### D-08 — Saldo inicial no POST /accounts
Nenhum endpoint de depósito. O saldo é fornecido em `initial_balance_cents` na criação da conta.

### D-09 — Validações de transferência
- `amount_cents <= 0` → HTTPException 422 (antes do BEGIN IMMEDIATE)
- `from_id == to_id` → HTTPException 422 (antes do BEGIN IMMEDIATE)
- Conta não encontrada → HTTPException 404
- Saldo insuficiente → HTTPException 422

### Lifespan (FastAPI moderno)
`app.on_event("startup")` foi substituído por `@asynccontextmanager async def lifespan(app)` para seguir o padrão atual do FastAPI e evitar DeprecationWarning.

## Resultado dos Testes

```
19 passed in 0.97s
```

Banco de testes: SQLite `:memory:` para test_models, test_crud, test_schemas, test_api.
Exceção: `test_transfer_concurrent` usa arquivo temporário (SQLite in-memory é por-conexão; o teste precisa de duas conexões distintas).
