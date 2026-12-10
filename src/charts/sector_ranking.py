"""Gráfico 3: Ranking horizontal enxuto por grupamento de atividade (IBGE 5442)."""

from __future__ import annotations

import pandas as pd
import plotly.graph_objects as go

from src.charts.theme import (
    apply_chart_theme,
    build_empty_figure,
    fmt_brl,
    fmt_num,
    fmt_usd,
    get_palette,
)


def build_sector_ranking(
    sectors_all_df: pd.DataFrame,
    year_ref: int,
    metric_mode: str = "base100",
    theme: str = "light",
    selected_sector: str | None = None,
) -> go.Figure:
    """Barras horizontais monocromáticas com destaque único na cor principal."""
    if sectors_all_df.empty:
        return build_empty_figure("Sem dados setoriais para o recorte atual.", theme=theme, height=430)

    pal = get_palette(theme)
    df_year = sectors_all_df[sectors_all_df["ano"] == year_ref]
    if df_year.empty:
        year_ref = int(sectors_all_df["ano"].max())
        df_year = sectors_all_df[sectors_all_df["ano"] == year_ref]

    agg = (
        df_year.groupby("setor", as_index=False)
        .agg(
            renda_media_real=("renda_media_real", "mean"),
            renda_media_usd=("renda_media_usd", "mean"),
            multiplos_sm=("multiplos_sm", "mean"),
            sm_real=("sm_real", "mean"),
            sm_usd=("sm_usd", "mean"),
        )
        .reset_index(drop=True)
    )

    if metric_mode == "usd":
        val_col = "renda_media_usd"
        sm_ref = float(agg["sm_usd"].iloc[0])
        text_labels = agg[val_col].map(lambda v: fmt_usd(v, 0))
        sm_label = f"SM ({fmt_usd(sm_ref, 0)})"
    elif metric_mode == "base100":
        val_col = "multiplos_sm"
        sm_ref = 1.0
        text_labels = agg[val_col].map(lambda v: f"{fmt_num(v, 1)}×")
        sm_label = "1,0× SM"
    else:
        val_col = "renda_media_real"
        sm_ref = float(agg["sm_real"].iloc[0])
        text_labels = agg[val_col].map(lambda v: fmt_brl(v, 0))
        sm_label = f"SM ({fmt_brl(sm_ref, 0)})"

    agg["text_label"] = text_labels
    agg = agg.sort_values(val_col, ascending=True).reset_index(drop=True)

    neutral_bar = "#CBD5E1" if theme == "light" else "#334155"
    muted_bar = "#E5E7EB" if theme == "light" else "#1F2937"

    colors: list[str] = []
    for idx, row in agg.iterrows():
        if selected_sector and selected_sector != "TODOS":
            colors.append(pal["accent"] if row["setor"] == selected_sector else muted_bar)
        else:
            if row["multiplos_sm"] < 1.15:
                colors.append(pal["negative"])
            elif idx == len(agg) - 1:
                colors.append(pal["accent"])
            else:
                colors.append(neutral_bar)

    customdata = [
        [
            row["setor"],
            fmt_brl(row["renda_media_real"], 0),
            fmt_usd(row["renda_media_usd"], 0),
            f"{fmt_num(row['multiplos_sm'], 2)}× SM",
            str(year_ref),
        ]
        for _, row in agg.iterrows()
    ]

    fig = go.Figure(
        go.Bar(
            x=agg[val_col],
            y=agg["setor"],
            orientation="h",
            width=0.62,
            marker=dict(color=colors, line=dict(width=0)),
            text=agg["text_label"],
            textposition="outside",
            textfont=dict(size=10.5, color=pal["text_muted"]),
            customdata=customdata,
            hovertemplate=(
                "<b>%{customdata[0]}</b> (%{customdata[4]})<br>"
                "Renda Real: <b>%{customdata[1]}</b> · %{customdata[2]}<br>"
                "Relação: <b>%{customdata[3]}</b>"
                "<extra></extra>"
            ),
            cliponaxis=False,
        )
    )

    fig.add_vline(
        x=sm_ref,
        line_dash="dot",
        line_color=pal["text_muted"],
        line_width=1.3,
        annotation_text=sm_label,
        annotation_position="top right",
        annotation_font=dict(size=10, color=pal["text_muted"]),
    )

    max_val = float(agg[val_col].max()) if not agg.empty else 1.0
    apply_chart_theme(
        fig,
        theme=theme,
        height=430,
        margin=dict(l=165, r=56, t=28, b=24),
        show_legend=False,
    )
    fig.update_xaxes(
        title_text="",
        range=[0, max_val * 1.22],
        showgrid=False,
        showticklabels=False,
    )
    fig.update_yaxes(showgrid=False, tickfont=dict(size=11, color=pal["text"]))
    fig.update_layout(clickmode="event+select")
    return fig
