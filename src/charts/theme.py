"""Tema minimalista Plotly (Claro/Escuro), formatação pt-BR e estado vazio."""

from __future__ import annotations

import plotly.graph_objects as go

from src.config import (
    PALETTE_DARK,
    PALETTE_LIGHT,
    REGION_COLORS_DARK,
    REGION_COLORS_LIGHT,
)


def get_palette(theme: str = "light") -> dict[str, str]:
    return PALETTE_DARK if theme == "dark" else PALETTE_LIGHT


def get_region_colors(theme: str = "light") -> dict[str, str]:
    return REGION_COLORS_DARK if theme == "dark" else REGION_COLORS_LIGHT


def fmt_num(value: float | int | None, decimals: int = 1) -> str:
    """Formata número com separador brasileiro (ponto milhar, vírgula decimal)."""
    if value is None or value != value:
        return "—"
    formatted = f"{float(value):,.{decimals}f}"
    return formatted.replace(",", "X").replace(".", ",").replace("X", ".")


def fmt_brl(value: float | int | None, decimals: int = 0) -> str:
    if value is None or value != value:
        return "—"
    return f"R$ {fmt_num(value, decimals)}"


def fmt_usd(value: float | int | None, decimals: int = 0) -> str:
    if value is None or value != value:
        return "—"
    return f"US$ {fmt_num(value, decimals)}"


def fmt_pct(value: float | int | None, decimals: int = 1, signed: bool = True) -> str:
    if value is None or value != value:
        return "—"
    val = float(value)
    prefix = "+" if (signed and val > 0) else ""
    return f"{prefix}{fmt_num(val, decimals)}%"


def apply_chart_theme(
    fig: go.Figure,
    theme: str = "light",
    height: int = 390,
    margin: dict[str, int] | None = None,
    show_legend: bool = True,
) -> go.Figure:
    """Aplica estilo editorial de alto Data-Ink Ratio (fundo transparente, grades sutis)."""
    pal = get_palette(theme)
    default_margin = dict(l=48, r=18, t=34, b=38)
    if margin:
        default_margin.update(margin)

    fig.update_layout(
        title=None,
        height=height,
        margin=default_margin,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(
            family="Inter, -apple-system, BlinkMacSystemFont, Segoe UI, sans-serif",
            size=11.5,
            color=pal["text"],
        ),
        showlegend=show_legend,
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="left",
            x=0,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=pal["text_muted"]),
            itemclick="toggleothers",
        ),
        hoverlabel=dict(
            bgcolor=pal["surface"],
            bordercolor=pal["border"],
            font=dict(family="Inter, sans-serif", size=12, color=pal["text"]),
        ),
        separators=",.",
    )

    fig.update_xaxes(
        showgrid=False,
        showline=False,
        tickfont=dict(color=pal["text_muted"], size=11),
        title_font=dict(color=pal["text_muted"], size=11.5),
        zeroline=False,
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=pal["grid"],
        gridwidth=1,
        showline=False,
        tickfont=dict(color=pal["text_muted"], size=11),
        title_font=dict(color=pal["text_muted"], size=11.5),
        zeroline=False,
    )
    return fig


def build_empty_figure(
    message: str = "Nenhum dado para a combinação atual de filtros.",
    theme: str = "light",
    height: int = 360,
) -> go.Figure:
    """Estado vazio limpo e integrado ao tema do card."""
    pal = get_palette(theme)
    fig = go.Figure()
    fig.add_annotation(
        text=f"<b>Sem dados neste recorte</b><br><span style='font-size:12px'>{message}</span>",
        xref="paper",
        yref="paper",
        x=0.5,
        y=0.5,
        showarrow=False,
        align="center",
        font=dict(size=13, color=pal["text_muted"]),
    )
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        xaxis=dict(visible=False),
        yaxis=dict(visible=False),
        margin=dict(l=16, r=16, t=16, b=16),
    )
    return fig
