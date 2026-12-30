# Data Governance & Quality Command Center | ENAP

[![ENAP](https://img.shields.io/badge/ENAP-Governança%20de%20Dados-204A75?style=flat-square)](https://www.escolavirtual.gov.br/cursos/governanca-de-dados)
[![Certificado](https://img.shields.io/badge/Certificado-30h%20%7C%2097.22%25-198754?style=flat-square)](docs/evidencias/certificado-enap.pdf)
[![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)](https://www.python.org/)
[![DuckDB](https://img.shields.io/badge/DuckDB-1.5.0-FFF000?style=flat-square&logo=duckdb&logoColor=black)](https://duckdb.org/)
[![Apache Spark](https://img.shields.io/badge/Spark-4.0.1%20%7C%20paridade-E25A1C?style=flat-square&logo=apachespark&logoColor=white)](docs/evidencias/spark-parity.json)
[![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B?style=flat-square&logo=streamlit&logoColor=white)](app.py)
[![Testes locais](https://img.shields.io/badge/Testes%20locais-27%20aprovados-198754?style=flat-square)](docs/evidencias/pytest-2026-12-30.txt)
[![Coverage](https://img.shields.io/badge/Cobertura-100%25-198754?style=flat-square)](docs/evidencias/pytest-2026-12-30.txt)
[![Ruff](https://img.shields.io/badge/Ruff-lint%20aprovado-198754?style=flat-square)](docs/evidencias/ruff.txt)
[![Docker Compose](https://img.shields.io/badge/Docker%20Compose-config%20validada-2496ED?style=flat-square&logo=docker&logoColor=white)](docs/evidencias/compose-config.txt)
[![Hadolint](https://img.shields.io/badge/Dockerfile-lint%20aprovado-198754?style=flat-square)](docs/evidencias/hadolint.txt)
[![Actionlint](https://img.shields.io/badge/Workflow-lint%20aprovado-198754?style=flat-square&logo=githubactions&logoColor=white)](docs/evidencias/actionlint.txt)
[![CI local](https://img.shields.io/badge/CI%20local-validação%20funcional-198754?style=flat-square)](docs/evidencias/ci-local.txt)
[![Licença](https://img.shields.io/badge/License-MIT-1D6F42?style=flat-square)](LICENSE)

Laboratório independente de **governança, qualidade e observabilidade de dados educacionais**,
inspirado nos quatro módulos do curso Governança de Dados da ENAP e em conceitos do
DAMA-DMBOK. Integra políticas e responsabilidades, modelagem dimensional, ETL, catálogo,
linhagem, controles de qualidade e painel de indicadores; inclui validação independente
com PySpark e evidências de reprodução.

**Autor:** Ricardo Oliveira Junqueira Leite

**Versão 1.1.0** — validação nativa do Compose, Dockerfile e workflow.

[Certificado](#certificado) · [Arquitetura](#arquitetura) · [Resultados](#resultados-do-laboratório) ·
[Como executar](#como-executar) · [Validação](#evidências-de-validação)

![Relatório de qualidade gerado com dados do pipeline](docs/assets/quality-report.png)

> Prévia estática gerada a partir dos resultados reais da execução sobre dados sintéticos.
> O dashboard interativo está em `app.py`.

## Caso de negócio

Uma rede fictícia de seis escolas precisa confiar em matrículas provenientes de diferentes
origens. Dados duplicados, referências inexistentes, datas inválidas e registros desatualizados
comprometem os indicadores de conclusão. O laboratório propõe:

- Definir donos, stewards, regras, contrato, classificação e critérios de avaliação.
- Validar e segregar registros inválidos sem modificar silenciosamente os dados originais.
- Reconciliar o que foi recebido, aceito e colocado em quarentena.
- Rastrear ativos e dependências até os indicadores.
- Consolidar evidências técnicas e apoiar a priorização de correções.

A aplicação é um estudo posterior de portfólio; não reproduz um ambiente real da ENAP,
Databricks ou Informatica PowerCenter. Todos os registros de negócio são fictícios.

## Certificado

| Informação | Detalhes |
|---|---|
| Instituição | Escola Nacional de Administração Pública (ENAP) / EV.G |
| Curso | Governança de Dados — Turma OUT/2026 |
| Carga horária | 30 horas |
| Período | 11/10/2026 a 21/11/2026 |
| Emissão | 03/12/2026 |
| Aproveitamento | 97,22% |
| Registro | `c1b5e7b9-08c8-47fc-ab98-81a640f69c1a` |

- [Certificado original e histórico (PDF)](docs/evidencias/certificado-enap.pdf)
- [Validar documento na Escola Virtual de Governo](https://www.escolavirtual.gov.br/documentos/validacao)
- [Curso oficial](https://www.escolavirtual.gov.br/cursos/governanca-de-dados)
- [Material didático oficial](https://repositorio.enap.gov.br/items/90e81fd6-7be9-46a6-b330-6cdc383c4eb1)

### Matriz de aderência à formação

| Módulo | Evidência do laboratório |
|---|---|
| 1. Contexto da Governança de Dados na Administração Pública | [Política de governança, comitê e RACI](docs/01-governanca.md) |
| 2. Princípios, importância e desafios do Gerenciamento de Dados | [Ciclo de vida, riscos, ética e maturidade](docs/02-gerenciamento.md) |
| 3. Gestão inteligente de Dados | [ETL, arquitetura e modelo dimensional](docs/03-arquitetura.md) |
| 4. Gerenciamento de Metadados e da Qualidade dos Dados | [Regras, catálogo, lineage, runbook](docs/04-qualidade.md) |

As tecnologias são aplicações complementares aos conceitos do curso, não necessariamente
ferramentas ministradas pela ENAP. Veja as [referências e apostilas por módulo](docs/referencias.md).

## Arquitetura

```mermaid
flowchart LR
    A[CSV sintéticos] --> B[Contrato de entrada]
    B --> C[Staging e 9 regras]
    C --> Q[Quarentena]
    C --> D[Fato e dimensões]
    D --> E[Marts BI]
    C --> F[Violações e métricas]
    E --> H[Streamlit]
    Q --> H
    F --> H
    A --> S[PySpark local]
    S --> V[Comparação independente]
    F --> V
```

- **Ingestão e transformação:** Python, Pandas e SQL em DuckDB.
- **Data Quality:** nove regras configuráveis, pesos, metas, severidade e segregação.
- **Modelo dimensional:** fato de matrículas, dimensões de escolas/cursos e marts.
- **Data Governance:** [catálogo](governance/catalog.csv), [glossário](governance/glossary.csv),
  [linhagem](governance/lineage.csv), [maturidade](governance/maturity.csv).
- **Validação cruzada:** Spark nativo local compara violações por identificador e regra.
- **BI:** Streamlit e Plotly, filtros e exportação de quarentena.
- **Engenharia:** Pytest, Ruff, Dockerfile e workflow de CI.

## Resultados do laboratório

Snapshot sintético de referência 15/01/2026, seed 42, com defeitos injetados intencionalmente.

| Indicador | Resultado |
|---|---:|
| Linhas recebidas | 1.515 |
| Linhas aceitas | 1.335 |
| Linhas em quarentena | 180 |
| Taxa de aceitação | 88,12% |
| Violações (podem coexistir na mesma linha) | 294 |
| Matrículas aceitas com advertência de atualidade | 38 |
| Score de qualidade ponderado | 97,98% |
| Regras atingindo a meta | 1 de 9 |
| Gate de qualidade | REVIEW |

A reconciliação **1.515 = 1.335 + 180** confirma a segregação integral do snapshot.
O score é diferente da taxa de aceitação: cada linha tem nove oportunidades de validação,
ponderadas por criticidade. REVIEW é o resultado correto diante de metas não atingidas;
não é um erro técnico nem se confunde com o aproveitamento de 97,22% no curso.

![Dados calculados são disponibilizados em artifacts](https://img.shields.io/badge/Snapshot-sintético-153C57?style=flat-square)

### Insights operacionais

- R09 (atualidade) concentra 57 violações; 38 delas estão em registros aceitos.
- R07 (consistência de carga horária) apresenta 41 violações; inclui situações em que
  o curso não é conhecido e impede avaliar adequadamente a carga.
- R08 (validade de datas) registra 40 violações.
- A estratégia é corrigir na fonte, revisar os responsáveis e reprocessar; não
  simplesmente excluir problemas do indicador.

Consulte o [resumo JSON](artifacts/summary.json), as [métricas por regra](artifacts/rule_metrics.csv)
e a [quarentena](artifacts/quarantine.csv).

## Como executar

Requisitos: Python 3.11–3.13 (validado em 3.12), acesso aos pacotes Python durante a instalação.
Java 17/21 é necessário apenas para a validação Spark (validado em Java 21).

```bash
git clone https://github.com/ricardoleite21-chronos/enap-data-governance-command-center.git
cd enap-data-governance-command-center
python -m venv .venv
source .venv/bin/activate
pip install -r requirements-dev.txt
export PYTHONPATH=src
```

No Windows PowerShell, a ativação e variável de ambiente são:

```powershell
.\.venv\Scripts\Activate.ps1
$env:PYTHONPATH = "src"
```

### 1. Gerar e processar

```bash
python -m command_center.cli --generate --out output
python scripts/verify_snapshot.py
```

O banco `output/governance.duckdb` é materializado localmente, junto aos CSVs e ao JSON
de métricas. O banco não é distribuído no Git para manter o projeto leve.
A verificação compara os relatórios versionados com uma execução nova, byte a byte.

### 2. Dashboard interativo

```bash
python -m streamlit run app.py
```

Acesse http://localhost:8501. O painel abre com os relatórios versionados em `artifacts/`.
Para apontar ao último snapshot local:

```bash
GOVERNANCE_OUTPUT=output python -m streamlit run app.py
```

PowerShell: `$env:GOVERNANCE_OUTPUT = "output"; python -m streamlit run app.py`.

### 3. Validação Spark

```bash
pip install -r requirements-spark.txt
python -m command_center.spark_check
```

O resultado `output/spark_parity.json` compara a quantidade de registros, aceitos,
identificadores de quarentena, violações por linha e regra e advertências aceitas.
O motor Spark é nativo em modo local, não uma simulação com Pandas.

### 4. Testes e lint

```bash
python -m pytest --cov=command_center --cov=app --cov-report=term-missing --cov-fail-under=100
python -m ruff check .
python scripts/render_report.py
```

O teste Spark é incluído se Java e PySpark estiverem instalados; caso contrário, fica
explicitamente marcado como ignorado. Use `--enforce-gate` no CLI para falhar com código 2
quando as metas de qualidade do snapshot não forem alcançadas.

### 5. Docker (dashboard)

```bash
docker compose up --build
```

Acesse http://localhost:8501. O Compose expõe apenas o dashboard com os artefatos
versionados; a execução do pipeline e a paridade Spark são realizadas no host ou na CI.

Para executar a mesma rotina de smoke test usada pelo workflow (porta 18765, build,
inicialização, verificação HTTP e remoção do contêiner), use:

```bash
bash scripts/smoke_compose.sh
```

O script requer Docker Engine/ Desktop iniciado e o plugin Compose. No Windows,
execute pelo Git Bash ou WSL. O nome do projeto e a porta podem ser configurados
pelas variáveis GOVERNANCE_COMPOSE_PROJECT e GOVERNANCE_PORT.

### 6. CI local e remota

```bash
pip install -r requirements-dev.txt -r requirements-spark.txt
bash scripts/ci_local.sh
```

O resultado local foi validado integralmente, incluindo PySpark nativo. O workflow
[Governance CI](.github/workflows/ci.yml) roda a mesma rotina e, no runner hospedado,
executa adicionalmente o smoke test real do Docker Compose. Após publicar na branch
padrão com Actions habilitado, acompanhe os jobs na aba Actions do GitHub.
Também é possível acioná-los manualmente por Run workflow.

## Evidências de validação

| Componente | Estado | Evidência |
|---|---|---|
| Pipeline Python / Pandas / DuckDB | Executado | [Resumo](docs/evidencias/pipeline.json) |
| PySpark 4.0.1 / Java 21 | Executado nativamente, paridade aprovada | [Comparação](docs/evidencias/spark-parity.json) |
| Testes unitários, integração, Spark e dashboard | 27 aprovados (100%) | [Pytest](docs/evidencias/pytest-2026-12-30.txt) |
| Cobertura | 100% (315/315 instruções Python) | [Pytest](docs/evidencias/pytest-2026-12-30.txt) |
| Dashboard Streamlit | AppTest e servidor local verificados | [Health check](docs/evidencias/streamlit.txt) |
| Reprodutibilidade dos CSVs e JSON | Igualdade verificada | [Comparação](docs/evidencias/reproducibilidade.txt) |
| Lint Python | Aprovado | [Ruff](docs/evidencias/ruff.txt) |
| Docker Compose 2.40.3 | Configuração validada pela CLI nativa | [Compose config](docs/evidencias/compose-config.txt) |
| Dockerfile | Hadolint 2.14.0 aprovado | [Lint](docs/evidencias/hadolint.txt) |
| GitHub Actions — workflow | Actionlint 1.7.7 aprovado | [Validação](docs/evidencias/actionlint.txt) |
| CI funcional local | Executada na versão original: lint, ETL, reprodução, Spark e 20 testes | [Log completo](docs/evidencias/ci-local.txt) |
| Docker — contêiner | Tentativa de execução bloqueada pelo daemon indisponível | [Log da tentativa](docs/evidencias/docker-runtime.txt) |
| GitHub Actions — runner remoto | Workflow restaurado com limiar de 100%; execução remota pendente | [Workflow](.github/workflows/ci.yml) |

A rotina funcional de CI foi executada localmente. A CI remota também executará build e smoke test
do contêiner por meio do Docker Compose. Os badges estáticos referem-se somente às verificações
com evidências locais, não ao status do runner remoto. As falhas de qualidade são defeitos intencionais e não alteram
a avaliação dos testes.

## Estrutura

```text
.
├── .github/workflows/     # CI e smoke test
├── app.py                 # Dashboard de governança
├── artifacts/             # Snapshot reproduzível e relatórios
├── data/                  # CSVs fictícios e dicionário
├── docs/                  # Quatro módulos, fontes, evidências e prévia
├── governance/            # Regras, catálogo, glossário, lineage e maturidade
├── scripts/               # CI local, smoke test, comparação e relatório
├── sql/                   # Validação, modelo dimensional e consultas
├── src/command_center/     # Gerador, pipeline, CLI e Spark
├── tests/                 # Testes automatizados
├── Dockerfile
├── compose.yaml
└── requirements*.txt
```

## Limitações e próximos passos

- Dados inteiramente sintéticos; não são utilizados dados, credenciais ou logs corporativos.
- A avaliação de maturidade é uma proposta didática, não auditoria oficial.
- Não há autenticação corporativa, orquestração em Databricks nem integração com PowerCenter.
- Lineage em nível de tabelas, baseado em dependências documentadas.
- Um único escritor por diretório de saída; não é sistema transacional multiusuário.
- Não há validação de exatidão dos dados contra fonte externa real.
- Em produção: gestão de identidade, controle de acesso, monitoramento histórico e aprovação
  das regras de negócio seriam necessários.

## Licença

Código e documentação autoral sob [MIT](LICENSE). Consulte [NOTICE](NOTICE.md) para
direitos sobre material institucional e certificado.
