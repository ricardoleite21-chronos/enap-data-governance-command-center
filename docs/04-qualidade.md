# 04 · Metadados e qualidade de dados

## Catálogo, glossário e lineage

- [Catálogo](../governance/catalog.csv): ativo, grão, chave, proprietário, steward, classificação e atualização.
- [Glossário](../governance/glossary.csv): definições de negócio e métricas.
- [Linhagem](../governance/lineage.csv): dependências e transformação entre tabelas.
- [Regras](../governance/rules.json): severidade, dimensão, peso, meta e responsável.

Linhagem em nível de tabelas (documentada e visualizada). Linhagem automática coluna a coluna
não faz parte do laboratório.

## Regras e tratamento

| ID | Dimensão | Critério | Severidade |
|---|---|---|---|
| R01 | Completude | Os oito campos de negócio não podem ser vazios | BLOCK |
| R02 | Unicidade | Somente a primeira ocorrência da matrícula por row_id ordenado | BLOCK |
| R03 | Validade | IDs de matrícula M e estudante S seguidos de seis dígitos | BLOCK |
| R04 | Integridade | Escola existe na dimensão | BLOCK |
| R05 | Integridade | Curso existe na dimensão | BLOCK |
| R06 | Validade | Status ACTIVE, COMPLETED ou WITHDRAWN | BLOCK |
| R07 | Consistência | Horas inteiras de 0 à carga do curso; conclusão exige carga total | BLOCK |
| R08 | Validade | Data ISO válida; matrícula ≤ atualização ≤ referência | BLOCK |
| R09 | Atualidade | Atualização de 0 a 30 dias antes da referência | WARN |

A ordem determinística da regra R02 é uma convenção didática: se a primeira ocorrência for
inválida, a posterior ainda será marcada duplicada. A área de origem deve corrigir e reenviar,
sem substituição silenciosa. Uma linha pode violar várias regras. Toda regra avalia todas as
linhas; quando um pré-requisito falha (ex.: curso não encontrado), a consistência também pode
falhar. O score não é evidência de exatidão sem fonte independente de verdade.

## Métricas

- Aceitação = linhas sem bloqueios / linhas recebidas × 100.
- Score ponderado = soma de aprovações por regra × peso / soma de avaliações por regra × peso × 100.
- Taxa por regra = aprovações / linhas avaliadas × 100.
- Meta = percentual mínimo definido em rules.json. O gate fica REVIEW se uma ou mais regras
  não atingem a meta. O CLI normal executa o relatório; `--enforce-gate` retorna código 2
  em REVIEW, de propósito.
- Taxa de conclusão = concluintes aceitos / matrículas aceitas × 100.
- Advertência de atualidade = registros aceitos com R09 inválida, diferente de total de violações R09.

## Runbook de tratamento

1. Identificar snapshot e regra no dashboard.
2. Conferir o registro de origem e o impacto na reconciliação.
3. Direcionar ao responsável do catálogo e registrar diagnóstico.
4. Corrigir na origem (não editar o fato nem apagar evidência).
5. Reprocessar em novo diretório de saída, comparar antes/depois e arquivar evidências.
6. Revisar reincidência e propor melhoria de contrato, comunicação ou monitoramento.

O pipeline não envia chamados nem altera sistemas externos automaticamente.
