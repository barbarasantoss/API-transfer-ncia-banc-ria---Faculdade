## Sources

- [desc] Initial description: "Construir uma API de transferência entre contas bancárias."
- [scope] Workflow-selected scope: `express`.

---

## Q1. [Produto] Qual problema de negócio estamos resolvendo?

Qual é o objetivo central deste projeto e o contexto em que ele se insere?

A. Projeto acadêmico para demonstrar uma API RESTful completa com Python/FastAPI, incluindo operações financeiras básicas (cadastro de contas, consulta de saldo, transferências e histórico) com controle de concorrência em SQLite.
B. Sistema de pagamentos para produção com usuários reais.
C. Prova de conceito de integração com sistemas externos.
D. Outro contexto.
X. Other (please specify)

[Answer]: A

---

## Q2. [Produto] Quem é o usuário/cliente desta API?

A. Uso acadêmico / avaliação — o usuário final é um avaliador ou professor que executa a API localmente.
B. Desenvolvedores internos de uma equipe.
C. Usuários finais de um produto de consumo.
D. Não identificado.
X. Other (please specify)

[Answer]: A

---

## Q3. [Produto] Quais são as funcionalidades essenciais desta primeira versão?

A. Cadastro de contas fictícias, consulta de saldo, transferências entre contas com validação de saldo suficiente, chave de idempotência para evitar transferências duplicadas e histórico de transações.
B. Apenas transferências simples, sem histórico.
C. Apenas consulta de saldo.
X. Other (please specify)

[Answer]: A

---

## Q4. [Produto] O que esta primeira versão explicitamente deixa de fora?

A. Integrações externas (bancos reais, gateways de pagamento), front-end, autenticação de usuários, deploy em produção, múltiplas moedas, tarifas.
B. Nenhum item está fora do escopo.
X. Other (please specify)

[Answer]: A

---

## Consolidated Summary Confirmation

- Problema: projeto acadêmico para demonstrar API RESTful com operações financeiras (cadastro de contas, saldo, transferências com chave de idempotência, histórico).
- Usuário/cliente: avaliador ou professor que executa a API localmente.
- Funcionalidades da v1: cadastro de contas fictícias, consulta de saldo, transferências com validação de saldo suficiente, chave de idempotência única para evitar duplicatas, histórico de transações.
- Requisitos técnicos: Python, FastAPI, SQLite, SQLAlchemy, Pytest; atomicidade e idempotência com `BEGIN IMMEDIATE` no SQLite; sem concorrência externa.
- Entregável adicional: README.md com instruções de execução da API e dos testes.
- Fora do escopo: integrações externas, front-end, autenticação de usuários, deploy em produção.
- Escopo selecionado: `express` (plano personalizado `api-transferencias-academico`).

[Answer]: Looks correct
