# 03 · Gestão inteligente e arquitetura

## Fluxo de dados

```mermaid
flowchart LR
    A[CSV sintéticos] --> B[Contrato de entrada]
    B --> C[DuckDB: staging e 9 regras]
    C --> D[Quarentena]
    C --> E[Fato de matrículas]
    E --> F[Dimensões e marts]
    C --> G[Violações e métricas]
    F --> H[Streamlit]
    G --> H
    D --> H
    A --> J[PySpark local: verificação independente]
    J --> K[Paridade linha e regra]
    G --> K
```

## Modelo dimensional

```mermaid
erDiagram
    DIM_SCHOOL ||--o{ FACT_ENROLLMENT : school_id
    DIM_COURSE ||--o{ FACT_ENROLLMENT : course_id
    DIM_SCHOOL {
        string school_id PK
        string school_name
        string region
    }
    DIM_COURSE {
        string course_id PK
        string course_name
        int workload_hours
    }
    FACT_ENROLLMENT {
        string enrollment_id PK
        string student_id
        string school_id FK
        string course_id FK
        date enrolled_at
        date updated_at
        string status
        int hours_completed
        boolean freshness_warning
    }
```

As chaves são restrições lógicas verificadas na ingestão e na reconciliação, não
constraints físicas de um banco transacional. A unidade de análise do fato é matrícula,
não estudante. As tabelas de referência funcionam como dimensões; master data corporativo e
interoperabilidade em uma rede de instituições são extrapolações planejadas, não serviços operados.

## Contratos e integração

- Entrada CSV com cabeçalho exato conforme [dicionário](../data/README.md).
- Chave de origem única e não vazia; chaves dimensionais únicas e atributos obrigatórios.
- Conversões inválidas não derrubam o pipeline de matrícula; viram violações.
- A identidade do snapshot combina dados, regras, SQL e data de referência por SHA-256.
- Cada execução recompõe o banco e os relatórios; não acumula registros de snapshots anteriores.
- O resumo é publicado por último. O laboratório pressupõe um único escritor e leitura após
  conclusão da carga; não promete publicação transacional multi-arquivo ou concorrência.
- PySpark faz validação independente local e compara o conjunto de violações e os IDs
  rejeitados com DuckDB. Não é um cluster Databricks de produção.

## Segurança e interoperabilidade

Execução local sem serviços externos, token, credencial ou dados corporativos. A imagem Docker
proposta é não-root e a porta do Compose é ligada ao loopback. O dashboard não implementa
autenticação: não deve ser exposto à internet. Em produção: IAM, TLS, endpoints privados,
sistemas de auditoria, políticas de acesso e retenção.
