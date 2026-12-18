# Dados sintéticos

Gerados deterministicamente com seed 42 e 1.500 matrículas base. Duplicatas extras e
defeitos sobrepostos são adicionados propositalmente. Não existe dado de empresa, escola
ou aluno real. Escolas, cursos e identificadores são fictícios para o laboratório.

| Arquivo | Grão | Chave |
|---|---|---|
| enrollments.csv | Linha recebida | row_id (fonte); enrollment_id (negócio) |
| schools.csv | Escola fictícia | school_id |
| courses.csv | Curso fictício | course_id |

## Dicionário de matrículas

| Campo | Tipo lógico | Observação |
|---|---|---|
| row_id | Texto | Identificador único de linha |
| enrollment_id | Texto | Chave lógica da matrícula |
| student_id | Texto | Identificador fictício, sem PII real |
| school_id | Texto | Referência a schools.csv |
| course_id | Texto | Referência a courses.csv |
| enrolled_at | Data ISO | Pode apresentar defeitos injetados |
| updated_at | Data ISO | Pode conter atualização fora do prazo |
| status | Enum | ACTIVE, COMPLETED, WITHDRAWN |
| hours_completed | Inteiro | Horas concluídas entre zero e workload_hours |

Escolas: school_id, school_name, region. Cursos: course_id, course_name, workload_hours.
`python -m command_center.cli --generate` regenera os três arquivos e executa a carga.
