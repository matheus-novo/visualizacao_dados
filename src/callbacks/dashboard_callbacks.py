"""Callback principal que atualiza KPIs, Insights Dinâmicos e os 5 gráficos."""

from __future__ import annotations

from dash import Dash, Input, Output, html

from src.charts import (
    build_animated_bubbles,
    build_brazil_map,
    build_empty_figure,
    build_macro_timeline,
    build_purchasing_power_chart,
    build_sector_ranking,
)
from src.components import render_dynamic_insights, render_kpi_cards
from src.config import END_YEAR, SIGLA_TO_INFO, START_YEAR
from src.data import DataBundle, filter_datasets


def _build_scope_label(regions: list[str] | None, ufs: list[str] | None) -> str:
    if ufs:
        if len(ufs) == 1:
            info = SIGLA_TO_INFO.get(ufs[0])
            return f"{info['nome']} ({ufs[0]})" if info else ufs[0]
        if len(ufs) <= 3:
            return ", ".join(ufs)
        return f"{len(ufs)} estados"
    if regions:
        if len(regions) == 1:
            return f"Região {regions[0]}"
        return ", ".join(regions)
    return "Brasil"


def _build_crossfilter_status(
    regions: list[str] | None,
    ufs: list[str] | None,
    sector: str | None,
    is_empty: bool,
):
    active_parts: list[str] = []
    if regions:
        active_parts.append(f"Região: {', '.join(regions)}")
    if ufs:
        active_parts.append(f"UF: {', '.join(ufs)}")
    if sector and sector != "TODOS":
        active_parts.append(f"Setor: {sector}")

    if is_empty:
        return html.Div(
            className="crossfilter-bar",
            children=html.Span(
                "Sem dados para esta combinação. Clique em 'Limpar'.",
                className="crossfilter-pill warning",
            ),
        )

    if active_parts:
        return html.Div(
            className="crossfilter-bar",
            children=[
                html.Span(
                    f"Filtro ativo: {' · '.join(active_parts)}",
                    className="crossfilter-pill",
                ),
                html.Span("Clique novamente no gráfico ou em 'Limpar' para remover."),
            ],
        )

    return None


def register_dashboard_callbacks(app: Dash, bundle: DataBundle) -> None:
    @app.callback(
        Output("kpi-cards-container", "children"),
        Output("dynamic-insights-container", "children"),
        Output("crossfilter-status", "children"),
        Output("chart-macro-timeline", "figure"),
        Output("chart-brazil-map", "figure"),
        Output("chart-sector-ranking", "figure"),
        Output("chart-animated-bubbles", "figure"),
        Output("chart-purchasing-power", "figure"),
        Input("filter-year-range", "value"),
        Input("filter-regions", "value"),
        Input("filter-ufs", "value"),
        Input("filter-sector", "value"),
        Input("metric-mode-radio", "value"),
        Input("theme-store", "data"),
    )
    def update_dashboard(
        year_range: list[int] | None,
        regions: list[str] | None,
        ufs: list[str] | None,
        sector: str | None,
        metric_mode: str | None,
        theme: str | None,
    ):
        years = year_range or [START_YEAR, END_YEAR]
        mode = metric_mode or "base100"
        active_theme = theme or "light"
        active_sector = sector or "TODOS"

        filtered = filter_datasets(
            bundle.macro_df,
            bundle.annual_df,
            bundle.uf_df,
            bundle.sectors_df,
            year_range=years,
            regions=regions,
            ufs=ufs,
            sector=active_sector,
        )

        scope_label = _build_scope_label(regions, ufs)
        status_badge = _build_crossfilter_status(regions, ufs, active_sector, filtered["is_empty"])
        kpis = render_kpi_cards(filtered, scope_label=scope_label)
        insights = render_dynamic_insights(filtered, scope_label=scope_label, sector=active_sector)

        if filtered["is_empty"]:
            empty_msg = "A combinação selecionada de Região, Estado e Setor não possui registros."
            empty_fig = build_empty_figure(empty_msg, theme=active_theme, height=420)
            return (
                kpis,
                insights,
                status_badge,
                empty_fig,
                empty_fig,
                empty_fig,
                empty_fig,
                empty_fig,
            )

        y_end = filtered["year_end"]

        # Para o mapa e para as bolhas animadas, quando o usuário seleciona UFs específicas
        # (via clique ou dropdown), mantemos o contexto regional/nacional visível com destaque
        # visual nas UFs selecionadas — permitindo continuar clicando em outros estados!
        context_filtered = filter_datasets(
            bundle.macro_df,
            bundle.annual_df,
            bundle.uf_df,
            bundle.sectors_df,
            year_range=years,
            regions=regions,
            ufs=None,
            sector=active_sector,
        )

        fig_timeline = build_macro_timeline(
            filtered["macro"],
            filtered["uf"],
            metric_mode=mode,
            theme=active_theme,
            scope_label=scope_label,
        )
        fig_map = build_brazil_map(
            context_filtered["uf"],
            geojson=bundle.geojson,
            year_ref=y_end,
            metric_mode=mode,
            theme=active_theme,
            selected_ufs=ufs,
        )
        fig_sectors = build_sector_ranking(
            filtered["sectors_all"],
            year_ref=y_end,
            metric_mode=mode,
            theme=active_theme,
            selected_sector=active_sector,
        )
        fig_bubbles = build_animated_bubbles(
            context_filtered["uf"],
            metric_mode=mode,
            theme=active_theme,
            selected_ufs=ufs,
        )
        fig_purchasing = build_purchasing_power_chart(
            filtered["annual"],
            theme=active_theme,
        )

        return (
            kpis,
            insights,
            status_badge,
            fig_timeline,
            fig_map,
            fig_sectors,
            fig_bubbles,
            fig_purchasing,
        )
