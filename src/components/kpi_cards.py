"""Cards de KPI minimalistas: rótulo curto, número grande e variação percentual."""

from __future__ import annotations

from typing import Any

import dash_bootstrap_components as dbc
from dash import html

from src.charts.theme import fmt_brl, fmt_num, fmt_pct, fmt_usd


def _kpi_card(
    label: str,
    value: str,
    delta_text: str,
    delta_kind: str,
    tooltip: str = "",
) -> dbc.Col:
    return dbc.Col(
        xl=3,
        md=6,
        xs=12,
        children=[
            html.Div(
                className="kpi-card",
                title=tooltip,
                children=[
                    html.Div(label, className="kpi-label"),
                    html.Div(value, className="kpi-value"),
                    html.Span(delta_text, className=f"kpi-delta {delta_kind}"),
                ],
            )
        ],
    )


def render_kpi_cards(
    filtered: dict[str, Any],
    scope_label: str,
) -> dbc.Row:
    """Renderiza 4 KPIs enxutos na mesma linha sem poluição visual."""
    if filtered["is_empty"]:
        return dbc.Row(
            className="g-3",
            children=[
                _kpi_card("Salário Mínimo Real", "—", "Sem dados", "neutral"),
                _kpi_card("Renda Média Real", "—", "Sem dados", "neutral"),
                _kpi_card("Salário Mínimo (US$)", "—", "Sem dados", "neutral"),
                _kpi_card("Dólar PTAX", "—", "Sem dados", "neutral"),
            ],
        )

    macro = filtered["macro"].sort_values("data")
    uf = filtered["uf"]
    y_start, y_end = filtered["year_start"], filtered["year_end"]

    # 1. Salário Mínimo Real
    sm_real_ini = float(macro["salario_minimo_real"].iloc[0])
    sm_real_fim = float(macro["salario_minimo_real"].iloc[-1])
    sm_nom_fim = float(macro["salario_minimo"].iloc[-1])
    sm_real_var = ((sm_real_fim / sm_real_ini) - 1.0) * 100.0 if sm_real_ini > 0 else 0.0
    sm_kind = "positive" if sm_real_var >= 0.5 else ("negative" if sm_real_var <= -0.5 else "neutral")

    # 2. Renda Média Real no Recorte
    uf_ini = uf[uf["ano"] == int(uf["ano"].min())]
    uf_fim = uf[uf["ano"] == int(uf["ano"].max())]
    renda_ini = float(uf_ini["renda_media_real"].mean())
    renda_fim = float(uf_fim["renda_media_real"].mean())
    mult_fim = float(uf_fim["multiplos_sm"].mean())
    renda_var = ((renda_fim / renda_ini) - 1.0) * 100.0 if renda_ini > 0 else 0.0
    renda_kind = "positive" if renda_var >= 0.5 else ("negative" if renda_var <= -0.5 else "neutral")

    # 3. Salário Mínimo em Dólar
    sm_usd_ini = float(macro["salario_minimo_usd"].iloc[0])
    sm_usd_fim = float(macro["salario_minimo_usd"].iloc[-1])
    sm_usd_var = ((sm_usd_fim / sm_usd_ini) - 1.0) * 100.0 if sm_usd_ini > 0 else 0.0
    usd_kind = "positive" if sm_usd_var >= 0.5 else ("negative" if sm_usd_var <= -0.5 else "neutral")

    # 4. Dólar PTAX vs. IPCA
    ipca_acum = (
        (float(macro["ipca_indice_base100"].iloc[-1]) / float(macro["ipca_indice_base100"].iloc[0]))
        - 1.0
    ) * 100.0
    dolar_ini = float(macro["dolar_ptax"].iloc[0])
    dolar_fim = float(macro["dolar_ptax"].iloc[-1])
    dolar_var = ((dolar_fim / dolar_ini) - 1.0) * 100.0 if dolar_ini > 0 else 0.0

    return dbc.Row(
        className="g-3",
        children=[
            _kpi_card(
                label=f"Salário Mínimo Real ({y_end})",
                value=fmt_brl(sm_real_fim, 0),
                delta_text=f"{fmt_pct(sm_real_var, 1)} vs. IPCA",
                delta_kind=sm_kind,
                tooltip=f"Nominal em dez/{y_end}: {fmt_brl(sm_nom_fim, 0)} (deflacionado pelo IPCA).",
            ),
            _kpi_card(
                label=f"Renda Média · {scope_label}",
                value=fmt_brl(renda_fim, 0),
                delta_text=f"{fmt_pct(renda_var, 1)} · {fmt_num(mult_fim, 1)}× SM",
                delta_kind=renda_kind,
                tooltip=f"Rendimento médio real no recorte ({y_start}–{y_end}).",
            ),
            _kpi_card(
                label=f"Salário Mínimo em US$ ({y_end})",
                value=fmt_usd(sm_usd_fim, 0),
                delta_text=f"{fmt_pct(sm_usd_var, 1)} em dólar",
                delta_kind=usd_kind,
                tooltip=f"Era {fmt_usd(sm_usd_ini, 0)} no início de {y_start}.",
            ),
            _kpi_card(
                label=f"Dólar PTAX ({y_end})",
                value=f"R$ {fmt_num(dolar_fim, 2)}",
                delta_text=f"{fmt_pct(dolar_var, 1)} · IPCA {fmt_pct(ipca_acum, 1)}",
                delta_kind="negative" if dolar_var > ipca_acum else "neutral",
                tooltip=f"Câmbio subiu de R$ {fmt_num(dolar_ini, 2)} para R$ {fmt_num(dolar_fim, 2)}.",
            ),
        ],
    )
