"""Componentes minimalistas de interface, narrativa e modal metodológico."""

from src.components.filters import build_filter_panel
from src.components.footer import build_footer
from src.components.kpi_cards import render_kpi_cards
from src.components.navbar import build_about_modal, build_navbar
from src.components.storytelling import (
    build_chart_card,
    build_hero_banner,
    build_takeaways_row,
    render_dynamic_insights,
)

__all__ = [
    "build_navbar",
    "build_about_modal",
    "build_filter_panel",
    "render_kpi_cards",
    "build_hero_banner",
    "build_chart_card",
    "render_dynamic_insights",
    "build_takeaways_row",
    "build_footer",
]
