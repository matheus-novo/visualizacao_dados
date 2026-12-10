"""Gráfico 4: Visualização ANIMADA (Play/Pause) — Renda vs. Desocupação por Estado."""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go

from src.charts.theme import (
    apply_chart_theme,
    build_empty_figure,
    fmt_brl,
    fmt_num,
    fmt_pct,
    fmt_usd,
    get_palette,
    get_region_colors,
)
from src.config import REGIOES_ORDEM


def build_animated_bubbles(
    uf_df: pd.DataFrame,
    metric_mode: str = "base100",
    theme: str = "light",
    selected_ufs: list[str] | None = None,
) -> go.Figure:
    """Bolhas animadas limpas (2015–2025) mostrando trajetória de emprego e renda por UF."""
    if uf_df.empty:
        return build_empty_figure("Sem estados disponíveis para os filtros atuais.", theme=theme, height=460)

    pal = get_palette(theme)
    reg_colors = get_region_colors(theme)

    df = uf_df.sort_values(["ano", "regiao", "sigla"]).copy()
    df["ano_str"] = df["ano"].astype(str)

    if metric_mode == "usd":
        y_col = "renda_media_usd"
        y_title = "Renda Média (US$)"
        y_prefix = "US$ "
    else:
        y_col = "renda_media_real"
        y_title = "Renda Média Real (R$)"
        y_prefix = "R$ "

    df["renda_brl_fmt"] = df["renda_media_real"].map(lambda v: fmt_brl(v, 0))
    df["renda_usd_fmt"] = df["renda_media_usd"].map(lambda v: fmt_usd(v, 0))
    df["mult_fmt"] = df["multiplos_sm"].map(lambda v: f"{fmt_num(v, 2)}× SM")
    df["desoc_fmt"] = df["taxa_desocupacao"].map(lambda v: fmt_pct(v, 1, signed=False))
    df["bubble_size"] = df["multiplos_sm"].clip(lower=0.6)

    x_min = max(0.0, float(df["taxa_desocupacao"].min()) - 1.4)
    x_max = float(df["taxa_desocupacao"].max()) + 1.6
    y_min = max(0.0, float(df[y_col].min()) * 0.85)
    y_max = float(df[y_col].max()) * 1.1

    unique_years = sorted(df["ano"].unique())
    use_animation = len(unique_years) > 1

    scatter_kwargs = dict(
        data_frame=df,
        x="taxa_desocupacao",
        y=y_col,
        size="bubble_size",
        size_max=30,
        color="regiao",
        color_discrete_map=reg_colors,
        category_orders={"regiao": REGIOES_ORDEM, "ano_str": [str(y) for y in unique_years]},
        text="sigla",
        custom_data=["sigla", "uf_nome", "regiao", "renda_brl_fmt", "renda_usd_fmt", "mult_fmt", "desoc_fmt", "ano_str"],
        range_x=[x_min, x_max],
        range_y=[y_min, y_max],
    )
    if use_animation:
        scatter_kwargs["animation_frame"] = "ano_str"
        scatter_kwargs["animation_group"] = "sigla"

    fig = px.scatter(**scatter_kwargs)

    hover_tpl = (
        "<b>%{customdata[1]} (%{customdata[0]})</b> · %{customdata[2]} (%{customdata[7]})<br>"
        "Renda Real: <b>%{customdata[3]}</b> · %{customdata[4]}<br>"
        "Relação: <b>%{customdata[5]}</b> · Desocupação: <b>%{customdata[6]}</b>"
        "<extra></extra>"
    )

    def _style_trace(trace: go.Scatter) -> None:
        trace.hovertemplate = hover_tpl
        trace.textposition = "top center"
        trace.textfont = dict(size=9.5, color=pal["text_muted"])
        trace.marker.line = dict(width=1, color=pal["surface"])
        if selected_ufs and trace.customdata is not None:
            siglas = [row[0] for row in trace.customdata]
            trace.marker.opacity = [0.95 if s in selected_ufs else 0.22 for s in siglas]
        else:
            trace.marker.opacity = 0.82

    for tr in fig.data:
        _style_trace(tr)
    for frame in fig.frames:
        for tr in frame.data:
            _style_trace(tr)

    apply_chart_theme(
        fig,
        theme=theme,
        height=470,
        margin=dict(l=56, r=18, t=34, b=82 if use_animation else 42),
        show_legend=True,
    )

    fig.update_xaxes(title_text="Taxa de Desocupação (%)", ticksuffix="%", showgrid=False)
    fig.update_yaxes(title_text=y_title, tickprefix=y_prefix, showgrid=True, gridcolor=pal["grid"])

    if use_animation and fig.layout.updatemenus:
        menu = fig.layout.updatemenus[0]
        if len(menu.buttons) >= 2:
            menu.buttons[0].label = "▶ Reproduzir"
            menu.buttons[1].label = "⏸ Pausar"
            if menu.buttons[0].args and len(menu.buttons[0].args) > 1 and isinstance(menu.buttons[0].args[1], dict):
                play_cfg = menu.buttons[0].args[1]
                if "frame" in play_cfg:
                    play_cfg["frame"]["duration"] = 900
                if "transition" in play_cfg:
                    play_cfg["transition"]["duration"] = 450
        menu.font = dict(size=11, color=pal["text"])
        menu.bgcolor = pal["surface_alt"]
        menu.bordercolor = pal["border"]
        menu.pad = dict(r=12, t=34)

    if use_animation and fig.layout.sliders:
        fig.layout.sliders[0].currentvalue = dict(
            prefix="Ano: ",
            font=dict(size=12, color=pal["text"]),
            visible=True,
            xanchor="left",
        )
        fig.layout.sliders[0].font = dict(size=10, color=pal["text_muted"])
        fig.layout.sliders[0].bgcolor = pal["surface_alt"]
        fig.layout.sliders[0].activebgcolor = pal["accent"]
        fig.layout.sliders[0].bordercolor = pal["border"]
        fig.layout.sliders[0].pad = dict(t=28)

    fig.update_layout(clickmode="event+select")
    return fig
