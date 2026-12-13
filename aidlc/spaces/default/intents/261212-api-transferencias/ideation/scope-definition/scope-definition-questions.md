## Sources

- [desc] Initial description: "Construir uma API de transferência entre contas bancárias."
- [scope] Workflow-selected scope: `express`.
- [Q1] intent-capture Q1: Projeto acadêmico com Python/FastAPI/SQLite/SQLAlchemy/Pytest.
- [Q3] intent-capture Q3: Funcionalidades essenciais confirmadas.
- [Q4] intent-capture Q4: Fora do escopo confirmado.

---

## Q1. [Produto] Qual é o escopo mínimo que entrega valor?

Quais funcionalidades são indispensáveis para que a API seja avaliada como completa?

A. Cadastro de contas, consulta de saldo, transferência com validação de saldo, chave de idempotência para evitar duplicatas, histórico de transações e README.md com instruções.
B. Apenas transferência e consulta de saldo.
C. Apenas endpoints CRUD de contas.
X. Other (please specify)

[Answer]: A

---

## Q2. [Produto] Quais capacidades são must-have vs. nice-to-have?

A. Must-have: todos os 5 endpoints funcionais (cadastro, saldo, transferência, histórico, idempotência), controle de concorrência com BEGIN IMMEDIATE, suite de testes Pytest, README.md. Nice-to-have: paginação do histórico, soft-delete de contas.
B. Apenas transferência é must-have; o resto é nice-to-have.
X. Other (please specify)

[Answer]: A

---

## Q3. [Produto] Qual é a sequência de implementação preferida?

A. Dependência-first: modelo de dados e banco → contas → saldo → transferência (com idempotência e BEGIN IMMEDIATE) → histórico → testes → README.md.
B. Valor-first: transferência primeiro.
C. Risco-first: controle de concorrência primeiro.
X. Other (please specify)

[Answer]: A

---

## Consolidated Summary Confirmation

- Escopo mínimo: cadastro de contas fictícias, consulta de saldo, transferência com validação de saldo suficiente e chave de idempotência, histórico de transações, README.md.
- Must-have: todos os 5 endpoints, `BEGIN IMMEDIATE` para atomicidade/concorrência, suite Pytest, README.md.
- Nice-to-have (fora desta versão): paginação do histórico, soft-delete de contas.
- Sequência: modelo de dados → contas → saldo → transferência (idempotência + `BEGIN IMMEDIATE`) → histórico → testes → README.md.
- Fora do escopo: integrações externas, front-end, autenticação, deploy em produção.
- Stack: Python, FastAPI, SQLite, SQLAlchemy, Pytest.
- Valores monetários armazenados em centavos (inteiros) para evitar problemas de precisão com ponto flutuante.

[Answer]: Looks correct
