# Intent Statement — API de Transferência entre Contas Bancárias

## Problem Statement

Construir uma API RESTful de transferência entre contas bancárias fictícias como projeto acadêmico, demonstrando boas práticas de desenvolvimento com Python e FastAPI, incluindo controle de concorrência, atomicidade de transações e idempotência. [desc][Q1]

## Target Customer

Avaliador ou professor que executa a API localmente para fins de avaliação acadêmica. [Q2]

## Success Metrics

- API executável localmente com um único comando. [Q1][Q3]
- Todos os endpoints cobertos por testes automatizados com Pytest passando sem erros. [Q1][Q3]
- Transferências são atômicas (sem inconsistência de saldo) e idempotentes (chave de idempotência impede duplicatas). [Q3]
- README.md com instruções claras para executar a API e os testes. [Q3]

## Initiative Trigger

Requisito de projeto acadêmico com prazo curto, focado em demonstrar competência técnica em desenvolvimento de APIs com Python/FastAPI/SQLite. [Q1][desc]

## Initial Scope Signal

- **Escopo do workflow (workflow-selected):** `express`, plano personalizado `api-transferencias-academico`. [scope]
- **Limite do produto confirmado:** esta primeira versão não inclui integrações com bancos reais, front-end, autenticação de usuários, deploy em produção, múltiplas moedas ou tarifas. [Q4]

## Assumptions & Open Questions

None.
