# Scope Document — API de Transferência entre Contas Bancárias

> Baseado em: [`intent-statement.md`](../intent-capture/intent-statement.md)

## In Scope

| Capacidade | Prioridade | Detalhe | Source |
|---|---|---|---|
| Cadastro de contas fictícias | Must-have | `POST /accounts` — cria conta com titular e saldo inicial em centavos (inteiro); saldo inicial é o único crédito disponível (sem endpoint de depósito) | [Q1][Q2][desc] |
| Consulta de saldo | Must-have | `GET /accounts/{id}` — retorna saldo atual em centavos | [Q1][Q2][Q3] |
| Transferência entre contas | Must-have | `POST /transfers` — debita origem, credita destino, valida: (1) saldo suficiente, (2) valor > 0, (3) conta origem ≠ conta destino; executa sob `BEGIN IMMEDIATE` | [Q1][Q2][Q3] |
| Idempotência de transferências | Must-have | Campo `idempotency_key` único por transferência; solicitação duplicada retorna o resultado original sem re-executar | [Q1][Q2] |
| Histórico de transações | Must-have | `GET /accounts/{id}/transactions` — lista transferências enviadas e recebidas | [Q1][Q2][Q3] |
| Testes automatizados (Pytest) | Must-have | Suite cobrindo happy-path e casos de erro de cada endpoint | [Q2] |
| README.md | Must-have | Instruções para instalar dependências, executar a API e rodar os testes | [Q1][Q2] |
| Valores em centavos (inteiros) | Must-have | Todos os valores monetários armazenados como `INTEGER` (centavos); sem ponto flutuante | [Q2][desc] |

## Out of Scope (Esta Versão)

| Item | Justificativa | Source |
|---|---|---|
| Integrações com bancos reais / gateways | Projeto acadêmico sem necessidade de integração externa | [Q4-intent-capture] |
| Front-end / interface gráfica | API pura; consumo via HTTP direto ou cliente REST | [Q4-intent-capture] |
| Autenticação e autorização de usuários | Fora do escopo acadêmico desta versão | [Q4-intent-capture] |
| Deploy em produção | Execução local apenas | [Q4-intent-capture] |
| Paginação do histórico de transações | Nice-to-have; possível melhoria futura | [Q2] |
| Soft-delete / desativação de contas | Nice-to-have; possível melhoria futura | [Q2] |
| Múltiplas moedas e tarifas | Fora do escopo | [Q4-intent-capture] |

## Stack Técnica

| Componente | Tecnologia | Source |
|---|---|---|
| Linguagem | Python 3.11+ | [Q1-intent-capture] |
| Framework web | FastAPI | [Q1-intent-capture] |
| Banco de dados | SQLite (arquivo local) | [Q1-intent-capture] |
| ORM | SQLAlchemy | [Q1-intent-capture] |
| Testes | Pytest | [Q1-intent-capture] |
| Controle de concorrência | `BEGIN IMMEDIATE` no SQLite | [Q2][desc] |
| Precisão monetária | Valores em centavos (`INTEGER`) | [Q2][desc] |

## Restrições e Decisões Técnicas

| Decisão | Justificativa | Source |
|---|---|---|
| Atomicidade via `BEGIN IMMEDIATE` | Garante que débito e crédito sejam aplicados juntos; evita leituras inconsistentes em acessos concorrentes | [Q2][desc] |
| Idempotência por `idempotency_key` | Chave única por transferência impede duplicatas em caso de retries | [Q1][Q2] |
| Valores em centavos (INTEGER) | Elimina erros de arredondamento de ponto flutuante em operações financeiras | [Q2][desc] |

## Assumptions & Open Questions

None.
