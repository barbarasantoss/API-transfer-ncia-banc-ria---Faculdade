# Code Generation Plan — API de Transferência entre Contas Bancárias

## Summary

- Builds: API RESTful com FastAPI, SQLite, SQLAlchemy — cadastro de contas, saldo, transferências (idempotência + BEGIN IMMEDIATE), histórico e README.md
- Touches: `app/`, `tests/`, `requirements.txt`, `README.md`, `pyproject.toml`
- Tests: 11 testes unitários/integração com Pytest (1 por requisito + concorrência, happy-path por componente)

---

## Testing Contract

```json
{
  "version": 1,
  "methodology": "test-after",
  "source": "org",
  "ordering": "implement each applicable testable layer, then write and run that layer's tests.",
  "scope": "express",
  "test_strategy": "minimal",
  "project_type": "greenfield",
  "applicable_notes": [
    {
      "layer": "org",
      "text": "We treat tests as a first-class deliverable in every Bolt. The specific\nmethodology (TDD, BDD, ATDD, or classic test-after) is affirmed at\npractices-discovery and recorded in `team.md` under this heading with explicit\n`Methodology` and `Ordering` fields; Code Generation resolves those fields\nindependently from coverage, tooling, and scope notes.\n\nWhen no posture has been affirmed, our default per scope is:\n- **Methodology**: test-after\n- **Ordering**: implement each applicable testable layer, then write and run\n  that layer's tests.\n- `mvp`, `enterprise`, `feature`, `infra` add an 80% line-coverage\n  floor and CI execution before merge.\n- `bugfix`, `security-patch` add a targeted regression for the specific\n  bug/vulnerability and require the existing suite to remain green.\n- `express` uses the Minimal strategy: requirement-driven unit tests (one per\n  requirement, with a happy-path floor per component); existing tests remain\n  green.\n- `poc`, `refactor`, `workshop`, `classic` add no extra new-test floor and require the\n  existing suite to remain green.\n\nThe active `Test Strategy` still applies in every scope and determines test\nvolume/types. Scope floors are additive; they never reduce or replace the\nselected strategy.\n\nBuild and Test verifies defined coverage floors and affirmed quality targets;\nthey may not be weakened to make a step pass.\n\nAffirm a stricter posture in `team.md` if the team commits to one."
    }
  ],
  "obligations": {
    "strategy": "minimal",
    "strategy_volume": [
      "One verifiable test per requirement at the narrowest effective level.",
      "At least one happy-path unit test per component.",
      "Unit tests are the default; a bugfix/security scope floor may require an integration or E2E regression when that is the narrowest level that reproduces the defect."
    ],
    "scope_floor": [
      "Keep the existing test suite green.",
      "This scope adds no extra new-test floor beyond the selected test strategy."
    ],
    "combination_rule": "Apply every selected-strategy obligation and every scope-floor obligation; neither replaces the other, and a targeted scope regression may add the narrowest necessary test type beyond the strategy default."
  },
  "plan_profile": {
    "methodology": "test-after",
    "runner_step": "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
    "runner_ready_before_first_test": true,
    "testable_layers": [
      "Data model / database behavior",
      "Repository / data access",
      "Business logic",
      "API / endpoint",
      "Frontend behavior"
    ],
    "steps": [
      "Project structure and production configuration skeleton.",
      "Bootstrap the minimal test runner/configuration and record the exact unit-scoped command.",
      "Data model / database behavior - implement.",
      "Data model / database behavior - write and run its tests after implementation.",
      "Repository / data access - implement.",
      "Repository / data access - write and run its tests after implementation.",
      "Business logic - implement.",
      "Business logic - write and run its tests after implementation.",
      "API / endpoint - implement.",
      "API / endpoint - write and run its tests after implementation.",
      "Frontend behavior - implement.",
      "Frontend behavior - write and run its tests after implementation.",
      "Environment/build configuration.",
      "Documentation and traceability."
    ]
  },
  "input_sha256": "sha256:ce2f02ea46044b6608f869d46a335f95f0cb02f9f57ff69f9bb9eec3eaffe578",
  "contract_sha256": "sha256:84a5a3e61887c7d1c1b47e52b3e4f07013bf47372f8d52d0a6cb13a845efc046"
}
```

## Plano de Implementação

### Passo 1: Estrutura do projeto e configuração

- [x] Criar estrutura de diretórios: `app/`, `app/models/`, `app/routers/`, `app/schemas/`, `app/db/`, `tests/`
- [x] Criar `requirements.txt` com: `fastapi`, `uvicorn[standard]`, `sqlalchemy`, `pytest`, `httpx`, `pytest-asyncio`
- [x] Criar `pyproject.toml` com configuração do Pytest (`asyncio_mode = auto`, `testpaths = ["tests"]`)
- [x] Criar `app/__init__.py`, `app/main.py` (instância FastAPI, inclusão de routers, criação das tabelas na inicialização)

### Passo 2: Bootstrap do runner de testes e comando exato

- [x] Verificar que `pytest tests/` é executável a partir da raiz do workspace (antes do primeiro teste)
- [x] Registrar o comando exato em `unit-test-instructions.md`

### Passo 3: Modelo de dados / comportamento do banco — implementar

- [x] Criar `app/db/database.py` com engine SQLite (`sqlite:///./transferencias.db`), `SessionLocal`, `get_db` (dependency injection), `Base`
- [x] Criar `app/models/account.py`: tabela `accounts` com colunas `id` (INTEGER PK), `owner` (TEXT), `balance_cents` (INTEGER ≥ 0)
- [x] Criar `app/models/transaction.py`: tabela `transactions` com colunas `id` (INTEGER PK), `idempotency_key` (TEXT UNIQUE), `from_account_id` (FK), `to_account_id` (FK), `amount_cents` (INTEGER > 0), `created_at` (DATETIME)

**Decisão de modelo:** `balance_cents` e `amount_cents` em `INTEGER` (centavos) conforme decisão D-02. `idempotency_key` com restrição `UNIQUE` conforme decisão D-04.

### Passo 4: Modelo de dados — escrever e executar seus testes

- [x] Criar `tests/test_models.py`:
  - `test_create_account` — cria conta, verifica campos (FR: BL-02)
  - `test_create_transaction` — cria transação, verifica campos (FR: BL-04)
  - `test_idempotency_key_unique` — tenta inserir dois registros com mesmo `idempotency_key`; espera `IntegrityError` (FR: D-04)
- [x] Executar `pytest tests/test_models.py` — todos devem passar

### Passo 5: Repositório / acesso a dados — implementar

- [x] Criar `app/db/crud.py` com funções:
  - `create_account(db, owner, initial_balance_cents)` → `Account`
  - `get_account(db, account_id)` → `Account | None`
  - `transfer(db, from_id, to_id, amount_cents, idempotency_key)` → `Transaction` com `BEGIN IMMEDIATE` e validações:
    - `amount_cents > 0` (D-09)
    - `from_id != to_id` (D-09)
    - `from_account.balance_cents >= amount_cents` (BL-04)
    - Idempotência: se `idempotency_key` já existe, retorna a transação existente sem re-executar (D-04)
  - `get_transactions(db, account_id)` → lista de `Transaction`

### Passo 6: Repositório / acesso a dados — escrever e executar seus testes

- [x] Criar `tests/test_crud.py`:
  - `test_create_account_success` — conta criada com saldo correto (BL-02)
  - `test_transfer_success` — transferência válida debita e credita corretamente (BL-04)
  - `test_transfer_insufficient_balance` — levanta `HTTPException 422` (BL-04)
  - `test_transfer_same_account` — levanta `HTTPException 422` (D-09)
  - `test_transfer_zero_or_negative` — levanta `HTTPException 422` (D-09)
  - `test_transfer_idempotent` — segunda chamada com mesmo `idempotency_key` retorna transação original sem re-executar (D-04)
  - `test_transfer_concurrent` — simula duas threads tentando debitar o mesmo saldo simultaneamente; `BEGIN IMMEDIATE` garante que apenas uma vence e a segunda recebe erro de saldo insuficiente, sem inconsistência (D-03)
- [x] Executar `pytest tests/test_crud.py` — todos devem passar

### Passo 7: Lógica de negócio / schemas — implementar

- [x] Criar `app/schemas/account.py`: `AccountCreate` (owner, initial_balance_cents), `AccountResponse` (id, owner, balance_cents)
- [x] Criar `app/schemas/transaction.py`: `TransferRequest` (from_account_id, to_account_id, amount_cents, idempotency_key), `TransactionResponse` (id, from_account_id, to_account_id, amount_cents, created_at)

### Passo 8: Lógica de negócio — escrever e executar seus testes

- [x] Criar `tests/test_schemas.py`:
  - `test_account_create_valid` — schema válido aceito (BL-02)
  - `test_transfer_request_invalid_amount` — `amount_cents <= 0` rejeitado por validação Pydantic (D-09)
- [x] Executar `pytest tests/test_schemas.py` — todos devem passar

### Passo 9: API / endpoint — implementar

- [x] Criar `app/routers/accounts.py`:
  - `POST /accounts` — cria conta com `owner` e `initial_balance_cents`; retorna `AccountResponse` 201
  - `GET /accounts/{account_id}` — retorna `AccountResponse` ou 404
- [x] Criar `app/routers/transfers.py`:
  - `POST /transfers` — executa transferência; retorna `TransactionResponse` 201 (ou 200 em caso de idempotência)
  - `GET /accounts/{account_id}/transactions` — retorna lista de `TransactionResponse`
- [x] Registrar routers em `app/main.py`

### Passo 10: API / endpoint — escrever e executar seus testes

- [x] Criar `tests/test_api.py` usando `TestClient` de `httpx`:
  - `test_post_accounts_success` — POST `/accounts` retorna 201 (BL-02)
  - `test_get_account_balance` — GET `/accounts/{id}` retorna saldo correto (BL-03)
  - `test_post_transfer_success` — POST `/transfers` retorna 201 (BL-04)
  - `test_post_transfer_idempotent` — segunda chamada com mesmo key retorna 200 (D-04)
  - `test_get_transactions` — GET `/accounts/{id}/transactions` retorna histórico (BL-05)
  - `test_post_transfer_insufficient` — retorna 422 (BL-04)
  - `test_post_transfer_same_account` — retorna 422 (D-09)
- [x] Executar `pytest tests/test_api.py` — todos devem passar

### Passo 11: Suite completa e configuração

- [x] Executar `pytest tests/` — toda a suite deve passar
- [x] Verificar que banco de teste usa SQLite em memória (`:memory:`) para isolamento

### Passo 12: README.md

- [x] Criar `README.md` na raiz com:
  - Descrição do projeto
  - Pré-requisitos (Python 3.11+)
  - Instalação (`pip install -r requirements.txt`)
  - Execução da API (`uvicorn app.main:app --reload`)
  - Execução dos testes (`pytest tests/`)
  - Endpoints disponíveis (tabela resumida)
  - Exemplos de uso com `curl`
  - Decisões técnicas (centavos, BEGIN IMMEDIATE, idempotência)

### Passo 13: Documentação inline e traceabilidade

- [x] Revisar docstrings e comentários nos módulos principais
- [x] Gerar `code-summary.md` e `traceability.json`

---

## Rastreabilidade (Backlog → Plano)

| Item | Passos do Plano |
|---|---|
| BL-01 Modelo de dados | Passos 3, 7 |
| BL-02 POST /accounts | Passos 3, 4, 7, 8, 9, 10 |
| BL-03 GET /accounts/{id} | Passos 9, 10 |
| BL-04 POST /transfers | Passos 5, 6, 9, 10 |
| BL-05 GET /accounts/{id}/transactions | Passos 9, 10 |
| BL-06 Suite Pytest | Passos 4, 6, 8, 10, 11 |
| BL-07 README.md | Passo 12 |
| D-02 Centavos INTEGER | Passos 3, 7 |
| D-03 BEGIN IMMEDIATE | Passo 5 |
| D-04 idempotency_key | Passos 3, 4, 5, 6, 9, 10 |
| D-08 Saldo inicial no POST /accounts | Passos 3, 7, 9 |
| D-09 Validações (valor > 0, origem != destino) | Passos 5, 6, 7, 10 |
