"""Gráfico 1: Série temporal limpa — Salário Mínimo, Renda Média, IPCA e Dólar."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from src.charts.theme import (
    apply_chart_theme,
    build_empty_figure,
    fmt_brl,
    fmt_num,
    fmt_pct,
    fmt_usd,
    get_palette,
)
from src.config import HISTORICAL_MILESTONES


def build_macro_timeline(
    macro_df: pd.DataFrame,
    uf_df: pd.DataFrame,
    metric_mode: str = "base100",
    theme: str = "light",
    scope_label: str = "Brasil",
) -> go.Figure:
    """Série temporal com visual limpo e detalhes no hover."""
    if macro_df.empty or uf_df.empty:
        return build_empty_figure(
            "Ajuste o período ou clique em 'Limpar'.",
            theme=theme,
            height=380,
        )

    pal = get_palette(theme)
    df = macro_df.sort_values("data").copy()

    uf_annual = (
        uf_df.groupby("ano", as_index=False)
        .agg(
            renda_recorte_real=("renda_media_real", "mean"),
            renda_recorte_nominal=("renda_media_nominal", "mean"),
            renda_recorte_usd=("renda_media_usd", "mean"),
        )
        .sort_values("ano")
    )
    df = df.merge(uf_annual, on="ano", how="left")
    for col in ["renda_recorte_real", "renda_recorte_nominal", "renda_recorte_usd"]:
        df[col] = df[col].ffill().bfill()

    if metric_mode == "brl":
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        fig.add_trace(
            go.Scatter(
                x=df["data"],
                y=df["renda_recorte_real"],
                name=f"Renda Média ({scope_label})",
                mode="lines",
                line=dict(color=pal["renda"], width=2.4),
                customdata=df["renda_recorte_real"].map(lambda v: fmt_brl(v, 0)),
                hovertemplate="<b>Renda Média Real:</b> %{customdata}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(
                x=df["data"],
                y=df["salario_minimo_real"],
                name="Salário Mínimo Real",
                mode="lines",
                line=dict(color=pal["sm"], width=2.6),
                customdata=df["salario_minimo_real"].map(lambda v: fmt_brl(v, 0)),
                hovertemplate="<b>Salário Mínimo Real:</b> %{customdata}<extra></extra>",
            ),
            secondary_y=False,
        )
        fig.add_trace(
            go.Scatter(
                x=df["data"],
                y=df["dolar_ptax"],
                name="Dólar PTAX (eixo dir.)",
                mode="lines",
                line=dict(color=pal["dolar"], width=2.0, dash="dash"),
                customdata=df["dolar_ptax"].map(lambda v: f"R$ {fmt_num(v, 2)}"),
                hovertemplate="<b>Dólar PTAX:</b> %{customdata}<extra></extra>",
            ),
            secondary_y=True,
        )

        apply_chart_theme(fig, theme=theme, height=380, margin=dict(l=54, r=52, t=34, b=34))
        fig.update_yaxes(title_text="R$ constantes", tickprefix="R$ ", secondary_y=False)
        fig.update_yaxes(title_text="R$/US$", tickprefix="R$ ", showgrid=False, secondary_y=True)

    elif metric_mode == "usd":
        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=df["data"],
                y=df["renda_recorte_usd"],
                name=f"Renda Média ({scope_label})",
                mode="lines",
                line=dict(color=pal["renda"], width=2.4),
                customdata=df["renda_recorte_usd"].map(lambda v: fmt_usd(v, 0)),
                hovertemplate="<b>Renda Média:</b> %{customdata}<extra></extra>",
            )
        )
        fig.add_trace(
            go.Scatter(
                x=df["data"],
                y=df["salario_minimo_usd"],
                name="Salário Mínimo",
                mode="lines",
                line=dict(color=pal["sm"], width=2.6),
                customdata=df["salario_minimo_usd"].map(lambda v: fmt_usd(v, 0)),
                hovertemplate="<b>Salário Mínimo:</b> %{customdata}<extra></extra>",
            )
        )
        apply_chart_theme(fig, theme=theme, height=380, margin=dict(l=54, r=18, t=34, b=34))
        fig.update_yaxes(title_text="Equivalente em US$", tickprefix="US$ ")

    else:
        sm_idx = (df["salario_minimo"] / df["salario_minimo"].iloc[0]) * 100.0
        ipca_idx = (df["ipca_indice_base100"] / df["ipca_indice_base100"].iloc[0]) * 100.0
        usd_idx = (df["dolar_ptax"] / df["dolar_ptax"].iloc[0]) * 100.0
        renda_idx = (df["renda_recorte_nominal"] / df["renda_recorte_nominal"].iloc[0]) * 100.0

        fig = go.Figure()
        fig.add_hline(y=100, line_dash="dot", line_color=pal["neutral"], line_width=1, opacity=0.45)

        series_specs = [
            (
                "Dólar PTAX",
                usd_idx,
                pal["dolar"],
                2.4,
                "dash",
                [f"{fmt_num(i, 1)} ({fmt_pct(i - 100, 1)}) · R$ {fmt_num(v, 2)}" for i, v in zip(usd_idx, df["dolar_ptax"])],
            ),
            (
                "Salário Mínimo",
                sm_idx,
                pal["sm"],
                2.8,
                "solid",
                [f"{fmt_num(i, 1)} ({fmt_pct(i - 100, 1)}) · {fmt_brl(v, 0)}" for i, v in zip(sm_idx, df["salario_minimo"])],
            ),
            (
                f"Renda Média ({scope_label})",
                renda_idx,
                pal["renda"],
                2.3,
                "solid",
                [f"{fmt_num(i, 1)} ({fmt_pct(i - 100, 1)}) · {fmt_brl(v, 0)}" for i, v in zip(renda_idx, df["renda_recorte_nominal"])],
            ),
            (
                "IPCA Acumulado",
                ipca_idx,
                pal["ipca"],
                2.0,
                "dot",
                [f"{fmt_num(i, 1)} ({fmt_pct(i - 100, 1)})" for i in ipca_idx],
            ),
        ]

        for label, values, color, width, dash, custom in series_specs:
            fig.add_trace(
                go.Scatter(
                    x=df["data"],
                    y=values,
                    name=label,
                    mode="lines",
                    line=dict(color=color, width=width, dash=dash),
                    customdata=custom,
                    hovertemplate=f"<b>{label}:</b> %{{customdata}}<extra></extra>",
                )
            )

        apply_chart_theme(fig, theme=theme, height=380, margin=dict(l=48, r=18, t=34, b=34))
        fig.update_yaxes(title_text="Índice (início = 100)")

    # Apenas 2 marcos discretos e sem caixas pesadas
    min_dt, max_dt = df["data"].min(), df["data"].max()
    for ms in HISTORICAL_MILESTONES:
        ms_dt = pd.Timestamp(str(ms["date"]))
        if min_dt < ms_dt < max_dt:
            fig.add_shape(
                type="line",
                x0=ms_dt,
                x1=ms_dt,
                y0=0,
                y1=0.92,
                xref="x",
                yref="paper",
                line=dict(width=1, dash="dot", color=pal["border"]),
            )
            fig.add_annotation(
                x=ms_dt,
                y=0.97,
                yref="paper",
                text=str(ms["label"]),
                showarrow=False,
                font=dict(size=10, color=pal["text_muted"]),
            )

    fig.update_layout(
        hovermode="x unified",
        xaxis=dict(title_text="", hoverformat="%b/%Y"),
    )
    return fig
