"""Streamlit dashboard consuming a completed governance snapshot."""
from __future__ import annotations

import json
import os
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
OUT = Path(os.environ.get("GOVERNANCE_OUTPUT", str(ROOT / "artifacts")))
PALETTE = ["#087E8B", "#153C57", "#E9A23B", "#CF5A51", "#77A8A6"]

st.set_page_config(page_title="Data Governance Command Center", page_icon="🔎", layout="wide")
st.title("Data Governance Command Center")
st.caption("Governança e qualidade de dados educacionais · ENAP | EV.G · laboratório independente")

if not (OUT / "summary.json").exists():
    st.error("Snapshot não encontrado. Execute o pipeline ou utilize os artefatos demonstrativos.")
    st.stop()

summary = json.loads((OUT / "summary.json").read_text())
metrics = pd.read_csv(OUT / "rule_metrics.csv")
schools = pd.read_csv(OUT / "mart_school.csv")
quarantine = pd.read_csv(OUT / "quarantine.csv")
violations = pd.read_csv(OUT / "violations.csv")
st.sidebar.header("Snapshot")
st.sidebar.caption(f"Referência: {summary['as_of']} · fonte sintética")
st.sidebar.code(summary["run_id"][:12], language=None)
st.sidebar.write("Avaliação de SLA", summary["quality_gate"])
st.sidebar.info("As anomalias são intencionais. A revisão dos SLAs é um resultado esperado, não uma falha de execução.")

overview, quality, lineage, maturity = st.tabs(["Visão executiva", "Qualidade & incidentes",
                                               "Catálogo & linhagem", "Maturidade"])

with overview:
    columns = st.columns(4)
    columns[0].metric("Linhas recebidas", f"{summary['raw_rows']:,}".replace(",", "."))
    columns[1].metric("Aceitas", f"{summary['accepted_rows']:,}".replace(",", "."), f"{summary['acceptance_pct']:.2f}%".replace(".", ","))
    columns[2].metric("Em quarentena", f"{summary['quarantined_rows']:,}".replace(",", "."))
    columns[3].metric("Score de qualidade", f"{summary['weighted_quality_pct']:.2f}%".replace(".", ","))
    if summary["quality_gate"] == "REVIEW":
        st.warning(f"{summary['rules_meeting_target']} de {summary['total_rules']} regras atingiram a meta. "
                   "Avalie as causas antes da publicação em produção.")
    else:
        st.success("Todas as regras atingiram suas metas.")
    left, right = st.columns(2)
    with left:
        st.subheader("Matrículas aceitas por escola")
        region = st.selectbox("Região", ["Todas", *sorted(schools.region.unique())])
        subset = schools if region == "Todas" else schools[schools.region == region]
        chart = px.bar(subset, x="accepted", y="school_name", orientation="h", color="region",
                       color_discrete_sequence=PALETTE, labels={"accepted": "Aceitas", "school_name": "Escola",
                                                              "region": "Região"})
        chart.update_layout(height=350, margin=dict(l=0, r=0, t=10, b=0), legend_title_text="")
        st.plotly_chart(chart, use_container_width=True)
    with right:
        st.subheader("Reconciliação de ingestão")
        chart = px.pie(names=["Aceitas", "Quarentena"],
                       values=[summary["accepted_rows"], summary["quarantined_rows"]],
                       hole=0.70, color_discrete_sequence=[PALETTE[0], PALETTE[3]])
        chart.update_layout(height=350, margin=dict(l=0, r=0, t=10, b=0))
        st.plotly_chart(chart, use_container_width=True)
    st.caption("Os indicadores operacionais se referem ao snapshot inteiro; o filtro regional afeta apenas o gráfico.")

with quality:
    st.subheader("Resultado por regra")
    rule_chart = px.bar(metrics, x="id", y="failed", color="severity",
                        color_discrete_map={"BLOCK": PALETTE[3], "WARN": PALETTE[2]},
                        hover_data=["name", "dimension", "pass_pct", "threshold_pct"],
                        labels={"id": "Regra", "failed": "Linhas inválidas", "severity": "Severidade"})
    rule_chart.update_layout(height=320, margin=dict(l=0, r=0, t=10, b=0))
    st.plotly_chart(rule_chart, use_container_width=True)
    st.dataframe(metrics[["id", "name", "dimension",
                         "severity", "failed", "pass_pct", "threshold_pct", "meets_target"]],
                 hide_index=True, use_container_width=True)
    st.subheader("Quarentena e triagem")
    selected = st.selectbox("Regra bloqueante", ["Todas", *metrics.loc[metrics.severity == "BLOCK", "id"]])
    filtered = quarantine if selected == "Todas" else quarantine[
        quarantine.row_id.isin(violations.loc[violations.rule_id == selected, "row_id"])]
    st.dataframe(filtered, hide_index=True, use_container_width=True)
    st.download_button("Exportar quarentena filtrada", filtered.to_csv(index=False), "quarentena.csv", "text/csv")
    st.caption(f"{summary['accepted_with_freshness_warning']} matrículas aceitas com alerta de atualidade.")

with lineage:
    st.subheader("Catálogo de ativos")
    catalog = pd.read_csv(ROOT / "governance/catalog.csv")
    layer = st.selectbox("Camada", ["Todas", *catalog.layer.unique()])
    st.dataframe(catalog if layer == "Todas" else catalog[catalog.layer == layer],
                 hide_index=True, use_container_width=True)
    st.subheader("Linhagem de dados")
    st.graphviz_chart("""
    digraph {
      rankdir=LR; node [shape=box, style=filled, fillcolor="#E3F3F3", color="#087E8B", fontname="Helvetica"];
      raw_enrollments -> assessment; dim_school -> assessment; dim_course -> assessment;
      assessment -> violations; assessment -> quarantine; violations -> quarantine;
      assessment -> fact_enrollment; violations -> fact_enrollment [label=" anti-join "];
      fact_enrollment -> mart_school; dim_school -> mart_school; mart_school -> mart_region;
    }
    """)
    st.dataframe(pd.read_csv(ROOT / "governance/lineage.csv"), hide_index=True, use_container_width=True)
    st.subheader("Glossário")
    st.dataframe(pd.read_csv(ROOT / "governance/glossary.csv"), hide_index=True, use_container_width=True)

with maturity:
    st.subheader("Diagnóstico de maturidade — exercício simulado")
    model = pd.read_csv(ROOT / "governance/maturity.csv")
    long = model.melt(id_vars="area", value_vars=["current", "target"], var_name="scenario", value_name="level")
    long["scenario"] = long["scenario"].map({"current": "Cenário atual", "target": "Meta"})
    chart = px.bar(long, x="level", y="area", color="scenario", barmode="group",
                   orientation="h", color_discrete_sequence=PALETTE,
                   labels={"level": "Nível (1–5)", "area": "", "scenario": ""})
    chart.update_xaxes(range=[0, 5])
    st.plotly_chart(chart, use_container_width=True)
    st.dataframe(model, hide_index=True, use_container_width=True)
    st.caption("Pontuação ilustrativa do laboratório, não diagnóstico auditado de uma instituição.")
