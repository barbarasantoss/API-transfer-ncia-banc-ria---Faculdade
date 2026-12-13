# Initiative Brief — API de Transferência entre Contas Bancárias

> Upstream: [`intent-statement`](../intent-capture/intent-statement.md) | [`stakeholder-map`](../intent-capture/stakeholder-map.md) | [`scope-document`](../scope-definition/scope-document.md) | [`intent-backlog`](../scope-definition/intent-backlog.md)

---

## Problema e Oportunidade

Construir uma API RESTful de transferências bancárias fictícias como projeto acadêmico, demonstrando boas práticas com Python/FastAPI/SQLite. O projeto deve evidenciar controle de concorrência, atomicidade de transações e idempotência em um serviço financeiro simplificado. [Q1-ic][desc]

## Cliente-Alvo

Avaliador ou professor que executa a API localmente para fins de avaliação acadêmica. [Q2-ic]

## Métricas de Sucesso

- API executável localmente com um único comando. [Q1-sd]
- Todos os testes Pytest passando sem erros. [Q2-sd]
- Transferências atômicas (sem inconsistência de saldo) e idempotentes. [Q3-ic]
- README.md com instruções claras de execução e testes. [Q1-sd]

## Escopo desta Versão

**Dentro do escopo (must-have):** [Q2-sd]
- `POST /accounts` — cadastro de conta fictícia (saldo em centavos, INTEGER)
- `GET /accounts/{id}` — consulta de saldo
- `POST /transfers` — transferência com validação de saldo, `BEGIN IMMEDIATE`, `idempotency_key`
- `GET /accounts/{id}/transactions` — histórico de transações
- Suite de testes Pytest (happy-path + casos de erro)
- README.md com instruções

**Fora do escopo:** integrações externas, front-end, autenticação, deploy em produção. [Q4-ic]

## Riscos e Mitigações

| Risco | Mitigação | Source |
|---|---|---|
| Transferências duplicadas por retry | `idempotency_key` único por transferência; solicitação duplicada retorna resultado original | [Q3-ic][Q2-sd] |
| Leitura inconsistente de saldo em acesso concorrente | `BEGIN IMMEDIATE` garante exclusividade da transação no SQLite | [Q2-sd][Q2] |
| Erros de arredondamento em valores monetários | Todos os valores armazenados em centavos (`INTEGER`); sem ponto flutuante | [Q2-sd][desc] |

## Stack Técnica

Python 3.11+, FastAPI, SQLite (arquivo local), SQLAlchemy, Pytest. [Q1-ic]

## Plano de Entrega

Sequência única de implementação (projeto solo, sem mobs): [Q3-sd]

1. Modelo de dados (`accounts`, `transactions`)
2. Endpoint cadastro de contas
3. Endpoint consulta de saldo
4. Endpoint transferência (idempotência + `BEGIN IMMEDIATE`)
5. Endpoint histórico de transações
6. Suite Pytest
7. README.md

## Recomendação Go/No-Go

**GO** — Escopo claro, stack definida, riscos mitigados, sem dependências externas. Pronto para Construction. [Q1][Q2]

## Assumptions & Open Questions

None.
