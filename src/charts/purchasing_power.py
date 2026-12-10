"""Gráfico 5: Ganho Real Anual sobre o IPCA (%) vs. Salário Mínimo em US$."""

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


def build_purchasing_power_chart(
    annual_df: pd.DataFrame,
    theme: str = "light",
) -> go.Figure:
    """Gráfico combinado minimalista: barras semânticas + linha em dólares."""
    if annual_df.empty:
        return build_empty_figure("Sem dados anuais para o período selecionado.", theme=theme, height=370)

    pal = get_palette(theme)
    df = annual_df.sort_values("ano").copy()

    bar_colors = [pal["positive"] if v >= 0 else pal["negative"] for v in df["sm_var_real_pct"]]

    bar_custom = [
        [
            str(int(r["ano"])),
            fmt_pct(r["sm_var_real_pct"], 1),
            fmt_pct(r["ipca_ano_pct"], 2, signed=False),
            fmt_brl(r["sm_nominal"], 0),
            fmt_brl(r["sm_real"], 0),
        ]
        for _, r in df.iterrows()
    ]

    usd_custom = [
        [
            str(int(r["ano"])),
            fmt_usd(r["sm_usd"], 0),
            f"R$ {fmt_num(r['dolar_medio'], 2)}",
            fmt_usd(r["renda_media_usd_br"], 0),
        ]
        for _, r in df.iterrows()
    ]

    fig = make_subplots(specs=[[{"secondary_y": True}]])

    fig.add_trace(
        go.Bar(
            x=df["ano"].astype(str),
            y=df["sm_var_real_pct"],
            name="Variação Real do SM (% sobre IPCA)",
            width=0.52,
            marker=dict(color=bar_colors, opacity=0.82),
            customdata=bar_custom,
            hovertemplate=(
                "<b>%{customdata[0]}</b> · Variação Real: <b>%{customdata[1]}</b><br>"
                "IPCA do ano: %{customdata[2]} · SM Nominal: %{customdata[3]} (Real: %{customdata[4]})"
                "<extra></extra>"
            ),
        ),
        secondary_y=False,
    )

    fig.add_trace(
        go.Scatter(
            x=df["ano"].astype(str),
            y=df["sm_usd"],
            name="Salário Mínimo em Dólar (US$)",
            mode="lines+markers",
            line=dict(color=pal["accent"], width=2.6),
            marker=dict(size=6.5, color=pal["surface"], line=dict(width=2, color=pal["accent"])),
            customdata=usd_custom,
            hovertemplate=(
                "<b>%{customdata[0]}</b> · Salário Mínimo: <b>%{customdata[1]}</b><br>"
                "Dólar PTAX médio: %{customdata[2]} · Renda Média BR: %{customdata[3]}"
                "<extra></extra>"
            ),
        ),
        secondary_y=True,
    )

    fig.add_hline(y=0, line_width=1, line_color=pal["border"], secondary_y=False)

    apply_chart_theme(
        fig,
        theme=theme,
        height=370,
        margin=dict(l=48, r=52, t=34, b=34),
        show_legend=True,
    )

    max_abs = max(abs(float(df["sm_var_real_pct"].min())), abs(float(df["sm_var_real_pct"].max())), 4.0)
    fig.update_yaxes(
        title_text="Ganho Real (%)",
        ticksuffix="%",
        range=[-max_abs * 1.35, max_abs * 1.35],
        secondary_y=False,
    )
    fig.update_yaxes(
        title_text="Salário Mínimo (US$)",
        tickprefix="US$ ",
        range=[0, max(float(df["sm_usd"].max()) * 1.25, 350)],
        showgrid=False,
        secondary_y=True,
    )
    fig.update_layout(hovermode="x unified")
    return fig
