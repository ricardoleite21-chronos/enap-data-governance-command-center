# 01 · Contexto da governança de dados

## Escopo do programa

A organização fictícia Rede Escolas Horizonte recebe dados de matrícula de seis escolas.
O propósito do programa é permitir análises confiáveis de matrículas e conclusões, com
responsabilidade clara sobre dados e rastreabilidade de problemas. O laboratório é uma
aplicação autoral de portfólio inspirada no curso ENAP; não representa a ENAP nem uma
instituição ou ambiente real.

## Política proposta

1. Todo ativo crítico possui responsável de negócio, steward, finalidade e classificação.
2. O contrato de dados é acordado com a área produtora antes de mudar o esquema.
3. Dados brutos são preservados no snapshot; registros inválidos são segregados e não alimentam indicadores.
4. Advertências não bloqueantes são registradas e encaminhadas para revisão.
5. As alterações de regras precisam de revisão técnica e do dono do dado, versionamento e testes.
6. Relatórios externos são agregados; acesso a dados identificáveis requer autorização, minimização e auditoria.
7. Revisão mensal dos indicadores e trimestral da política, conforme proposta fictícia.

## RACI (proposta)

R executa, A responde pela decisão, C é consultado, I recebe informação. Cada atividade tem um A.

| Atividade | Data Owner | Data Steward | Engenharia | DataOps | Segurança | BI |
|---|---|---|---|---|---|---|
| Aprovar finalidade e SLA | A | R | C | C | C | C |
| Definir glossário e contrato | A | R | C | I | C | C |
| Implementar ETL e regras | C | A | R | C | C | I |
| Monitorar execução e alertas | I | C | C | A/R | I | I |
| Resolver defeito na origem | A | R | C | C | I | I |
| Aprovar acesso e classificação | A | C | I | I | R | I |
| Publicar indicadores | A | C | C | C | I | R |

## Comitê de governança (simulado)

Proposta de rito mensal: revisar qualidade, incidentes recorrentes, mudanças de contrato,
necessidade de acesso, riscos em aberto, responsáveis e prazos. Registrar decisões com
evidências no repositório. Não existe comitê real associado ao projeto.
