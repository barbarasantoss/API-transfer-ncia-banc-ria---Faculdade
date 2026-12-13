# Intent Backlog — API de Transferência entre Contas Bancárias

## Priorização MoSCoW

Todos os itens abaixo são **Must-have** para esta versão. [Q2]

## Itens do Backlog (Sequência de Implementação)

| ID | Capacidade | Prioridade | Depende de | Source |
|---|---|---|---|---|
| BL-01 | Modelo de dados: tabelas `accounts` e `transactions` com SQLAlchemy (saldos em centavos, INTEGER) | Must-have | — | [Q2][Q3] |
| BL-02 | `POST /accounts` — Cadastro de conta fictícia com saldo inicial | Must-have | BL-01 | [Q1][Q3] |
| BL-03 | `GET /accounts/{id}` — Consulta de saldo em centavos | Must-have | BL-02 | [Q1][Q3] |
| BL-04 | `POST /transfers` — Transferência com validação de saldo, `BEGIN IMMEDIATE`, chave de idempotência | Must-have | BL-02, BL-03 | [Q1][Q2][Q3] |
| BL-05 | `GET /accounts/{id}/transactions` — Histórico de transações | Must-have | BL-04 | [Q1][Q3] |
| BL-06 | Suite de testes Pytest (happy-path + casos de erro de cada endpoint) | Must-have | BL-02..BL-05 | [Q2] |
| BL-07 | README.md com instruções de instalação, execução e testes | Must-have | BL-06 | [Q1][Q2] |

## Dependências

```
BL-01 (modelo de dados)
  └── BL-02 (cadastro de contas)
        ├── BL-03 (consulta de saldo)
        └── BL-04 (transferência + idempotência + BEGIN IMMEDIATE)
              └── BL-05 (histórico de transações)
                    └── BL-06 (testes Pytest)
                          └── BL-07 (README.md)
```

## Itens Fora desta Versão (Won't Have)

| Item | Notas |
|---|---|
| Paginação do histórico | Nice-to-have futuro |
| Soft-delete de contas | Nice-to-have futuro |
| Autenticação JWT | Fora do escopo acadêmico |
| Deploy em produção | Fora do escopo |

## Assumptions & Open Questions

None.
