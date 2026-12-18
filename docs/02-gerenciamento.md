# 02 · Gerenciamento de dados e riscos

## Ciclo de vida

| Estágio | Controle |
|---|---|
| Planejamento | Finalidade, contrato e responsáveis documentados |
| Coleta | CSV sintético, chaves de origem e hash do snapshot |
| Processamento | Tipagem tolerante, regras de qualidade, reconciliação |
| Disponibilização | Dados aceitos em fato dimensional; agregados para BI |
| Uso | Consulta de métricas e catálogo |
| Retenção e descarte | Proposta de revisão, classificação e eliminação autorizada |

Os dados e resultados deste laboratório são sintéticos. Em produção os prazos dependem da
finalidade, da política institucional e das obrigações aplicáveis, a validar com as áreas
responsáveis. Como exercício, propõe-se 30 dias para triagem de quarentena e revisão anual
do catálogo; não são obrigações legais.

## Matriz de riscos (exercício)

Escala qualitativa de probabilidade e impacto: baixa, média, alta.

| ID | Risco | P | I | Controle | Responsável |
|---|---|---|---|---|---|
| G01 | Matrícula duplicada | Alta | Alta | Chave de negócio + segregação | Engenharia |
| G02 | Escola ou curso desconhecido | Média | Alta | Referências controladas | Data Owner |
| G03 | Atualização vencida | Alta | Média | Indicador de atualidade e triagem | DataOps |
| G04 | Mudança inesperada de esquema | Média | Alta | Contrato; interromper carga | Engenharia |
| G05 | Exposição de dados pessoais | Média | Alta | Minimização, classificação, acesso por função (proposta) | Segurança |
| G06 | Indicador incorreto | Média | Alta | Reconciliação e regras versionadas | BI |
| G07 | Defeito recorrente sem dono | Média | Alta | Catálogo, RACI e revisão | Data Steward |

## Ética e privacidade

O gerador não utiliza dados reais, nomes de estudantes, CPF, contatos ou credenciais.
As chaves de estudante são fictícias e não resultam de anonimização de dados reais.
O dashboard publica agregados e identificadores fictícios de linhas rejeitadas. Uma implantação
real precisaria de análise de privacidade, controle de acesso, segregação, criptografia,
monitoramento e validação jurídica antes de tornar dados acessíveis. Nenhum controle de
identidade corporativa ou conformidade LGPD é certificado por este laboratório.

## Maturidade (autoavaliação simulada)

Escala própria: 1 ad hoc, 2 definido parcialmente, 3 padronizado, 4 monitorado, 5 melhoria
contínua. A matriz em [maturity.csv](../governance/maturity.csv) é um exercício de diagnóstico
que utiliza as evidências produzidas e metas propostas. Não mede uma organização real nem
constitui certificação oficial DAMA.
