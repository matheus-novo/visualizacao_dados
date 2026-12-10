"""Barra horizontal compacta de filtros globais, reset e exportação CSV."""

from __future__ import annotations

import dash_bootstrap_components as dbc
from dash import dcc, html

from src.config import (
    END_YEAR,
    REGIOES_ORDEM,
    SECTOR_CODE_TO_LABEL,
    START_YEAR,
    UF_METADATA,
)


def build_filter_panel() -> html.Section:
    """Toolbar horizontal enxuta em linha única para todos os filtros globais."""
    uf_options = sorted(
        [
            {"label": f"{info['sigla']} — {info['nome']}", "value": info["sigla"]}
            for info in UF_METADATA.values()
        ],
        key=lambda item: item["label"],
    )
    region_options = [{"label": r, "value": r} for r in REGIOES_ORDEM]
    sector_options = [{"label": "Todos os setores", "value": "TODOS"}] + [
        {"label": label, "value": label}
        for label in sorted(SECTOR_CODE_TO_LABEL.values())
    ]

    marks = {START_YEAR: str(START_YEAR), 2020: "2020", END_YEAR: str(END_YEAR)}

    return html.Section(
        className="filter-toolbar",
        children=[
            dbc.Row(
                className="g-3 align-items-end",
                children=[
                    dbc.Col(
                        lg=3,
                        md=6,
                        xs=12,
                        children=[
                            html.Label("Período", htmlFor="filter-year-range", className="filter-label"),
                            html.Div(
                                style={"padding": "4px 8px 0"},
                                children=[
                                    dcc.RangeSlider(
                                        id="filter-year-range",
                                        min=START_YEAR,
                                        max=END_YEAR,
                                        step=1,
                                        value=[START_YEAR, END_YEAR],
                                        marks=marks,
                                        tooltip={"placement": "top", "always_visible": False},
                                        allowCross=False,
                                    )
                                ],
                            ),
                        ],
                    ),
                    dbc.Col(
                        lg=2,
                        md=6,
                        xs=12,
                        children=[
                            html.Label("Região", htmlFor="filter-regions", className="filter-label"),
                            dcc.Dropdown(
                                id="filter-regions",
                                options=region_options,
                                value=[],
                                multi=True,
                                placeholder="Todas",
                                clearable=True,
                            ),
                        ],
                    ),
                    dbc.Col(
                        lg=2,
                        md=6,
                        xs=12,
                        children=[
                            html.Label("Estado (UF)", htmlFor="filter-ufs", className="filter-label"),
                            dcc.Dropdown(
                                id="filter-ufs",
                                options=uf_options,
                                value=[],
                                multi=True,
                                placeholder="Todos (27)",
                                clearable=True,
                            ),
                        ],
                    ),
                    dbc.Col(
                        lg=3,
                        md=6,
                        xs=12,
                        children=[
                            html.Label("Setor", htmlFor="filter-sector", className="filter-label"),
                            dcc.Dropdown(
                                id="filter-sector",
                                options=sector_options,
                                value="TODOS",
                                multi=False,
                                clearable=False,
                            ),
                        ],
                    ),
                    dbc.Col(
                        lg=2,
                        md=12,
                        xs=12,
                        className="filter-actions-col",
                        children=[
                            dbc.Button(
                                "Limpar",
                                id="btn-reset-filters",
                                className="btn-ghost",
                                n_clicks=0,
                            ),
                            dbc.Button(
                                "↓ CSV",
                                id="btn-export-csv",
                                className="btn-primary-clean",
                                n_clicks=0,
                            ),
                            dcc.Download(id="download-filtered-csv"),
                        ],
                    ),
                ],
            ),
            # Só exibe conteúdo quando há filtro/cross-filter ativo ou estado vazio
            html.Div(id="crossfilter-status"),
        ],
    )
