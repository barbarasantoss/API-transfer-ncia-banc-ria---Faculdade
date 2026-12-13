# API de Transferência entre Contas Bancárias

API RESTful para cadastro de contas bancárias, consulta de saldo e realização de transferências entre contas, com suporte a idempotência e proteção contra condições de corrida em SQLite.

## Pré-requisitos

- Python 3.11 ou superior

## Instalação

```bash
pip install -r requirements.txt
```

## Executando a API

```bash
uvicorn app.main:app --reload
```

A API estará disponível em `http://localhost:8000`.

Documentação interativa (Swagger UI): `http://localhost:8000/docs`

## Executando os testes

```bash
pytest tests/ -v
```

Os testes usam SQLite em memória — nenhum arquivo `transferencias.db` é criado durante os testes.

---

## Endpoints

| Método | Caminho | Descrição |
|--------|---------|-----------|
| `POST` | `/accounts/` | Cria uma nova conta com saldo inicial |
| `GET` | `/accounts/{id}` | Consulta dados e saldo de uma conta |
| `GET` | `/accounts/{id}/transactions` | Consulta o histórico de transferências de uma conta |
| `POST` | `/transfers/` | Realiza uma transferência entre contas |

---

## Exemplos com curl

### Criar uma conta

```bash
curl -X POST http://localhost:8000/accounts/ \
  -H "Content-Type: application/json" \
  -d '{"owner": "Alice", "initial_balance_cents": 10000}'
```

Resposta (HTTP 201):
```json
{"id": 1, "owner": "Alice", "balance_cents": 10000}
```

### Consultar saldo de uma conta

```bash
curl http://localhost:8000/accounts/1
```

Resposta (HTTP 200):
```json
{"id": 1, "owner": "Alice", "balance_cents": 10000}
```

### Realizar uma transferência

```bash
curl -X POST http://localhost:8000/transfers/ \
  -H "Content-Type: application/json" \
  -d '{
    "from_account_id": 1,
    "to_account_id": 2,
    "amount_cents": 3000,
    "idempotency_key": "pagamento-fatura-2024-01"
  }'
```

Resposta — nova transferência (HTTP 201):
```json
{
  "id": 1,
  "from_account_id": 1,
  "to_account_id": 2,
  "amount_cents": 3000,
  "created_at": "2024-01-15T10:30:00"
}
```

Resposta — replay idempotente com a mesma `idempotency_key` (HTTP 200, mesma resposta):
```json
{
  "id": 1,
  "from_account_id": 1,
  "to_account_id": 2,
  "amount_cents": 3000,
  "created_at": "2024-01-15T10:30:00"
}
```

### Consultar histórico de transferências

```bash
curl http://localhost:8000/accounts/1/transactions
```

Resposta (HTTP 200):
```json
[
  {
    "id": 1,
    "from_account_id": 1,
    "to_account_id": 2,
    "amount_cents": 3000,
    "created_at": "2024-01-15T10:30:00"
  }
]
```

---

## Decisões técnicas

### Valores monetários em centavos (INTEGER)

Todos os valores monetários (`balance_cents`, `amount_cents`) são armazenados como `INTEGER` representando centavos. Isso evita erros de arredondamento de ponto flutuante em operações financeiras. Exemplo: R$ 100,00 é armazenado como `10000`.

### BEGIN IMMEDIATE no SQLite

As transferências usam `BEGIN IMMEDIATE` antes de qualquer leitura ou escrita. Isso adquire um lock de escrita imediatamente, impedindo que duas transações concorrentes leiam o mesmo saldo e tentem debitá-lo ao mesmo tempo. Em uma conexão única, o SQLite com `autocommit=False` já oferece atomicidade; `BEGIN IMMEDIATE` protege o cenário multi-conexão (ex: múltiplos workers uvicorn apontando para o mesmo arquivo de banco).

### Idempotência via `idempotency_key`

O campo `idempotency_key` tem restrição `UNIQUE` no banco de dados. Ao submeter uma transferência, o cliente fornece uma chave única para a operação. Se a mesma chave for enviada novamente (ex: retry de rede), a API retorna a transação original com HTTP 200, sem debitar o saldo novamente. Isso torna as transferências seguras para retry.

### Sem endpoint de depósito

O saldo inicial é fornecido no momento do cadastro (`POST /accounts/`). Não existe endpoint de depósito — essa decisão simplifica o modelo de domínio para o escopo atual.
