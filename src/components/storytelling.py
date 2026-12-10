"""Blocos editoriais enxutos: Hero de 2 linhas, Insights ultra-curtos e Síntese."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import dcc, html

from src.charts.theme import fmt_brl, fmt_num, fmt_pct, fmt_usd
from src.config import APP_LEAD, APP_SUBTITLE


def build_hero_banner() -> html.Section:
    """Abertura limpa em 2 linhas curtas."""
    return html.Section(
        className="hero-section",
        children=[
            html.H2(APP_SUBTITLE, className="hero-headline"),
            html.P(APP_LEAD, className="hero-lead"),
        ],
    )


def build_chart_card(
    title: str,
    subtitle: str,
    graph_id: str,
) -> html.Div:
    """Card limpo de visualização: título curto, subtítulo de 1 linha e Plotly sem barra flutuante."""
    return html.Div(
        className="chart-card",
        children=[
            html.Div(
                className="chart-header",
                children=[
                    html.H4(title, className="chart-title"),
                    html.P(subtitle, className="chart-subtitle"),
                ],
            ),
            dcc.Loading(
                type="circle",
                color="#2563EB",
                children=dcc.Graph(
                    id=graph_id,
                    config={
                        "displayModeBar": False,
                        "responsive": True,
                    },
                ),
            ),
        ],
    )


def render_dynamic_insights(
    filtered: dict[str, Any],
    scope_label: str,
    sector: str | None,
) -> html.Div:
    """Exibe 3 bullet points ultra-curtos (1 linha cada) com os números-chave do filtro atual."""
    if filtered["is_empty"]:
        return html.Div(
            className="insights-strip",
            children=html.Ul(
                className="insights-list",
                children=[
                    html.Li("Nenhum dado encontrado para a combinação atual de filtros."),
                    html.Li("Clique em 'Limpar' para restaurar o período 2015–2025."),
                ],
            ),
        )

    macro = filtered["macro"].sort_values("data")
    uf = filtered["uf"]
    sec_all = filtered["sectors_all"]
    y_start, y_end = filtered["year_start"], filtered["year_end"]

    sm_real_var = ((float(macro["salario_minimo_real"].iloc[-1]) / float(macro["salario_minimo_real"].iloc[0])) - 1.0) * 100.0
    sm_usd_var = ((float(macro["salario_minimo_usd"].iloc[-1]) / float(macro["salario_minimo_usd"].iloc[0])) - 1.0) * 100.0
    ipca_var = ((float(macro["ipca_indice_base100"].iloc[-1]) / float(macro["ipca_indice_base100"].iloc[0])) - 1.0) * 100.0
    dolar_var = ((float(macro["dolar_ptax"].iloc[-1]) / float(macro["dolar_ptax"].iloc[0])) - 1.0) * 100.0

    uf_last = uf[uf["ano"] == int(uf["ano"].max())]
    top_uf = uf_last.loc[uf_last["renda_media_real"].idxmax()]
    low_uf = uf_last.loc[uf_last["renda_media_real"].idxmin()]
    ratio_uf = (
        float(top_uf["renda_media_real"]) / float(low_uf["renda_media_real"])
        if float(low_uf["renda_media_real"]) > 0
        else 1.0
    )

    sec_last = sec_all[sec_all["ano"] == int(sec_all["ano"].max())]
    sec_agg = sec_last.groupby("setor", as_index=False)["renda_media_real"].mean()
    top_sec = sec_agg.loc[sec_agg["renda_media_real"].idxmax()]
    low_sec = sec_agg.loc[sec_agg["renda_media_real"].idxmin()]

    bullet_1 = html.Li(
        [
            html.Strong(f"{y_start}–{y_end}: "),
            f"SM {fmt_pct(sm_real_var, 1)} sobre o IPCA ({fmt_pct(ipca_var, 0)}), "
            f"mas {fmt_pct(sm_usd_var, 1)} em dólar (câmbio {fmt_pct(dolar_var, 0)}).",
        ]
    )

    if len(uf_last) > 1:
        bullet_2 = html.Li(
            [
                html.Strong(f"Geografia ({int(uf_last['ano'].iloc[0])}): "),
                f"{top_uf['sigla']} ({fmt_brl(top_uf['renda_media_real'], 0)}) supera "
                f"{low_uf['sigla']} ({fmt_brl(low_uf['renda_media_real'], 0)}) em {fmt_num(ratio_uf, 1)}×.",
            ]
        )
    else:
        bullet_2 = html.Li(
            [
                html.Strong(f"{top_uf['uf_nome']} ({top_uf['sigla']}): "),
                f"{fmt_brl(top_uf['renda_media_real'], 0)} ({fmt_usd(top_uf['renda_media_usd'], 0)}) "
                f"e desocupação de {fmt_pct(top_uf['taxa_desocupacao'], 1, signed=False)}.",
            ]
        )

    if sector and sector != "TODOS":
        bullet_3 = html.Li(
            [
                html.Strong(f"Setor ({sector}): "),
                f"média de {fmt_brl(uf_last['renda_media_real'].mean(), 0)} em {scope_label}.",
            ]
        )
    else:
        bullet_3 = html.Li(
            [
                html.Strong("Setores: "),
                f"{top_sec['setor']} lidera ({fmt_brl(top_sec['renda_media_real'], 0)}); "
                f"{low_sec['setor']} fica em {fmt_brl(low_sec['renda_media_real'], 0)}.",
            ]
        )

    return html.Div(
        className="insights-strip",
        children=html.Ul(className="insights-list", children=[bullet_1, bullet_2, bullet_3]),
    )


def build_takeaways_row() -> dbc.Row:
    """3 cartões ultra-curtos de síntese (1 linha cada) para o encerramento da narrativa."""
    return dbc.Row(
        className="g-3 mt-3",
        children=[
            dbc.Col(
                md=4,
                xs=12,
                children=html.Div(
                    className="takeaway-card",
                    children=[
                        html.Div("01 · INFLAÇÃO (IPCA)", className="takeaway-kicker"),
                        html.P(
                            "O salário mínimo venceu o IPCA na década, retomando ganhos reais a partir de 2023.",
                            className="takeaway-text",
                        ),
                    ],
                ),
            ),
            dbc.Col(
                md=4,
                xs=12,
                children=html.Div(
                    className="takeaway-card",
                    children=[
                        html.Div("02 · DÓLAR (PTAX)", className="takeaway-kicker"),
                        html.P(
                            "O câmbio mais que dobrou e comprimiu o poder de compra internacional em dólares.",
                            className="takeaway-text",
                        ),
                    ],
                ),
            ),
            dbc.Col(
                md=4,
                xs=12,
                children=html.Div(
                    className="takeaway-card",
                    children=[
                        html.Div("03 · DESIGUALDADE", className="takeaway-kicker"),
                        html.P(
                            "O desemprego recuou em todo o país, mas o abismo regional e setorial segue acima de 2×.",
                            className="takeaway-text",
                        ),
                    ],
                ),
            ),
        ],
    )
