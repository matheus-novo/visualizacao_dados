"""Gráfico 2: Mapa coroplético minimalista das 27 UFs (IBGE GeoJSON)."""

from __future__ import annotations

from typing import Any

import pandas as pd
import plotly.graph_objects as go

from src.charts.theme import (
    apply_chart_theme,
    build_empty_figure,
    fmt_brl,
    fmt_num,
    fmt_pct,
    fmt_usd,
    get_palette,
)


def build_brazil_map(
    uf_df: pd.DataFrame,
    geojson: dict[str, Any],
    year_ref: int,
    metric_mode: str = "base100",
    theme: str = "light",
    selected_ufs: list[str] | None = None,
) -> go.Figure:
    """Mapa coroplético monocromático acessível (alta luminância) com cross-filtering."""
    if uf_df.empty:
        return build_empty_figure("Nenhum estado corresponde aos filtros atuais.", theme=theme, height=430)

    pal = get_palette(theme)
    df_year = uf_df[uf_df["ano"] == year_ref].copy()
    if df_year.empty:
        year_ref = int(uf_df["ano"].max())
        df_year = uf_df[uf_df["ano"] == year_ref].copy()

    if metric_mode == "usd":
        z_col = "renda_media_usd"
        cbar_title = "US$"
        cbar_prefix = ""
    elif metric_mode == "base100":
        z_col = "multiplos_sm"
        cbar_title = "× SM"
        cbar_prefix = ""
    else:
        z_col = "renda_media_real"
        cbar_title = "R$"
        cbar_prefix = ""

    # Escala sequencial de luminância uniforme (amigável para daltonismo e fiel à 1 cor principal)
    colorscale = (
        [[0.0, "#1E293B"], [0.35, "#1E40AF"], [0.7, "#3B82F6"], [1.0, "#93C5FD"]]
        if theme == "dark"
        else [[0.0, "#EFF6FF"], [0.35, "#BFDBFE"], [0.7, "#3B82F6"], [1.0, "#1E3A8A"]]
    )

    df_year = df_year.sort_values("cod_ibge").reset_index(drop=True)
    customdata = [
        [
            row["sigla"],
            row["uf_nome"],
            row["regiao"],
            fmt_brl(row["renda_media_real"], 0),
            fmt_usd(row["renda_media_usd"], 0),
            f"{fmt_num(row['multiplos_sm'], 2)}× SM",
            fmt_pct(row["taxa_desocupacao"], 1, signed=False),
            str(year_ref),
        ]
        for _, row in df_year.iterrows()
    ]

    if selected_ufs:
        line_widths = [2.4 if s in selected_ufs else 0.6 for s in df_year["sigla"]]
        line_colors = [pal["text"] if s in selected_ufs else pal["surface"] for s in df_year["sigla"]]
    else:
        line_widths = 0.75
        line_colors = pal["surface"]

    fig = go.Figure(
        go.Choropleth(
            geojson=geojson,
            locations=df_year["cod_ibge"],
            z=df_year[z_col],
            featureidkey="properties.codarea",
            colorscale=colorscale,
            marker_line_width=line_widths,
            marker_line_color=line_colors,
            customdata=customdata,
            hovertemplate=(
                "<b>%{customdata[1]} (%{customdata[0]})</b> · %{customdata[2]} (%{customdata[7]})<br>"
                "Renda Real: <b>%{customdata[3]}</b> · %{customdata[4]}<br>"
                "Relação: <b>%{customdata[5]}</b> · Desocupação: %{customdata[6]}"
                "<extra></extra>"
            ),
            colorbar=dict(
                title=dict(text=cbar_title, font=dict(size=10.5, color=pal["text_muted"])),
                tickprefix=cbar_prefix,
                tickfont=dict(size=10, color=pal["text_muted"]),
                thickness=9,
                len=0.62,
                x=0.98,
                outlinewidth=0,
                bgcolor="rgba(0,0,0,0)",
            ),
        )
    )

    fig.update_geos(fitbounds="locations", visible=False, bgcolor="rgba(0,0,0,0)")
    apply_chart_theme(
        fig,
        theme=theme,
        height=430,
        margin=dict(l=0, r=0, t=8, b=4),
        show_legend=False,
    )
    fig.update_layout(clickmode="event+select")
    return fig
