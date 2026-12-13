# Decision Log — Fase de Ideation

> Upstream: [`intent-statement`](../intent-capture/intent-statement.md) | [`stakeholder-map`](../intent-capture/stakeholder-map.md) | [`scope-document`](../scope-definition/scope-document.md) | [`intent-backlog`](../scope-definition/intent-backlog.md)

## Decisões Registradas

| ID | Decisão | Justificativa | Etapa | Source |
|---|---|---|---|---|
| D-01 | Stack: Python + FastAPI + SQLite + SQLAlchemy + Pytest | Definida pelo usuário; atende ao requisito acadêmico | Intent Capture | [Q1-ic][desc] |
| D-02 | Valores monetários armazenados em centavos (INTEGER) | Elimina erros de arredondamento de ponto flutuante | Scope Definition | [Q2-sd][desc] |
| D-03 | Controle de concorrência com `BEGIN IMMEDIATE` | Garante atomicidade de débito+crédito em SQLite; evita leituras inconsistentes | Scope Definition | [Q2-sd][Q2] |
| D-04 | Idempotência via `idempotency_key` único por transferência | Impede criação de transferências duplicadas em caso de retries | Intent Capture / Scope Definition | [Q3-ic][Q2-sd] |
| D-05 | Sem autenticação, sem front-end, sem deploy em produção | Projeto acadêmico de escopo limitado; fora dos objetivos | Intent Capture | [Q4-ic] |
| D-06 | README.md como entregável obrigatório | Exigido explicitamente; necessário para execução e avaliação | Intent Capture / Scope Definition | [Q3-ic][Q1-sd] |
| D-07 | Plano personalizado `api-transferencias-academico` baseado em `express` (5 etapas) | Prazo curto; escopo bem definido; sem revisores externos | Composição do plano | [scope][desc] |
| D-08 | Saldo inicial fornecido na criação da conta (`POST /accounts`); sem endpoint de depósito | Sem depósito separado, o saldo inicial é o único crédito disponível; simplifica o modelo acadêmico | Approval & Handoff | [desc] |
| D-09 | Validações obrigatórias na transferência: valor > 0 e conta origem diferente da conta destino | Impede operações semanticamente inválidas antes de qualquer lógica de banco de dados | Approval & Handoff | [desc] |

## Assumptions & Open Questions

None.
