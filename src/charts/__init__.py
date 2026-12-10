"""Funções puras geradoras das visualizações Plotly."""

from src.charts.animated_bubbles import build_animated_bubbles
from src.charts.brazil_map import build_brazil_map
from src.charts.macro_timeline import build_macro_timeline
from src.charts.purchasing_power import build_purchasing_power_chart
from src.charts.sector_ranking import build_sector_ranking
from src.charts.theme import (
    build_empty_figure,
    fmt_brl,
    fmt_num,
    fmt_pct,
    fmt_usd,
)

__all__ = [
    "build_macro_timeline",
    "build_brazil_map",
    "build_sector_ranking",
    "build_animated_bubbles",
    "build_purchasing_power_chart",
    "build_empty_figure",
    "fmt_brl",
    "fmt_usd",
    "fmt_pct",
    "fmt_num",
]
