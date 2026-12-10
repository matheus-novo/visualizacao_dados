"""Callbacks de filtros encadeados, cross-filtering entre gráficos e reset global."""

from __future__ import annotations

from typing import Any

from dash import Dash, Input, Output, State, ctx, no_update

from src.config import END_YEAR, SIGLA_TO_INFO, START_YEAR, UF_METADATA


def register_filter_callbacks(app: Dash) -> None:
    @app.callback(
        Output("filter-ufs", "options"),
        Input("filter-regions", "value"),
    )
    def sync_uf_options(selected_regions: list[str] | None):
        items = UF_METADATA.values()
        if selected_regions:
            items = [info for info in items if info["regiao"] in selected_regions]
        return sorted(
            [
                {"label": f"{info['sigla']} — {info['nome']}", "value": info["sigla"]}
                for info in items
            ],
            key=lambda opt: opt["label"],
        )

    @app.callback(
        Output("filter-year-range", "value"),
        Output("filter-regions", "value"),
        Output("filter-ufs", "value"),
        Output("filter-sector", "value"),
        Output("metric-mode-radio", "value"),
        Input("btn-reset-filters", "n_clicks"),
        Input("chart-brazil-map", "clickData"),
        Input("chart-animated-bubbles", "clickData"),
        Input("chart-sector-ranking", "clickData"),
        State("filter-regions", "value"),
        State("filter-ufs", "value"),
        State("filter-sector", "value"),
        prevent_initial_call=True,
    )
    def handle_crossfilter_and_reset(
        _reset_clicks: int,
        map_click: dict[str, Any] | None,
        bubble_click: dict[str, Any] | None,
        sector_click: dict[str, Any] | None,
        current_regions: list[str] | None,
        current_ufs: list[str] | None,
        current_sector: str | None,
    ):
        trigger = ctx.triggered_id

        # Reset completo de todos os filtros
        if trigger == "btn-reset-filters":
            return [START_YEAR, END_YEAR], [], [], "TODOS", "base100"

        # Clique no mapa coroplético ou no gráfico de bolhas -> seleciona/alterna a UF
        if trigger in {"chart-brazil-map", "chart-animated-bubbles"}:
            click_payload = map_click if trigger == "chart-brazil-map" else bubble_click
            if not click_payload or not click_payload.get("points"):
                return no_update, no_update, no_update, no_update, no_update

            point = click_payload["points"][0]
            custom = point.get("customdata")
            if not custom or not isinstance(custom, list):
                return no_update, no_update, no_update, no_update, no_update

            clicked_sigla = str(custom[0])
            if clicked_sigla not in SIGLA_TO_INFO:
                return no_update, no_update, no_update, no_update, no_update

            existing_ufs = list(current_ufs or [])
            if existing_ufs == [clicked_sigla]:
                new_ufs: list[str] = []
                new_regions: Any = no_update
            else:
                new_ufs = [clicked_sigla]
                uf_region = SIGLA_TO_INFO[clicked_sigla]["regiao"]
                if current_regions and uf_region not in current_regions:
                    new_regions = []
                else:
                    new_regions = no_update

            return no_update, new_regions, new_ufs, no_update, no_update

        # Clique em uma barra do ranking setorial -> seleciona/alterna o setor
        if trigger == "chart-sector-ranking":
            if not sector_click or not sector_click.get("points"):
                return no_update, no_update, no_update, no_update, no_update

            clicked_sector = str(sector_click["points"][0].get("y", "")).strip()
            if not clicked_sector:
                return no_update, no_update, no_update, no_update, no_update

            new_sector = "TODOS" if current_sector == clicked_sector else clicked_sector
            return no_update, no_update, no_update, new_sector, no_update

        return no_update, no_update, no_update, no_update, no_update
