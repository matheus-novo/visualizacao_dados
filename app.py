"""Ponto de entrada da aplicação Dash — Poder de Compra no Brasil (2015–2025).

Expõe `app` e `server = app.server` para compatibilidade direta com Plotly Cloud e Gunicorn.
"""

from __future__ import annotations

import logging
import os

import dash_bootstrap_components as dbc
from dash import Dash, dcc, html

from src.callbacks import register_all_callbacks
from src.components import (
    build_about_modal,
    build_chart_card,
    build_filter_panel,
    build_footer,
    build_hero_banner,
    build_navbar,
    build_takeaways_row,
)
from src.config import APP_TITLE
from src.data import load_dataset

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

DATA_BUNDLE = load_dataset()

GOOGLE_FONTS_URL = (
    "https://fonts.googleapis.com/css2?"
    "family=Inter:wght@400;500;600;700&"
    "family=JetBrains+Mono:wght@500;600&"
    "family=Plus+Jakarta+Sans:wght@700;800&display=swap"
)

app = Dash(
    __name__,
    title=APP_TITLE,
    external_stylesheets=[dbc.themes.BOOTSTRAP, GOOGLE_FONTS_URL],
    meta_tags=[
        {"name": "viewport", "content": "width=device-width, initial-scale=1.0"},
        {
            "name": "description",
            "content": "Storytelling com Dados em Plotly Dash: Salário mínimo, renda média, IPCA e dólar no Brasil (2015–2025).",
        },
    ],
)

server = app.server

app.layout = html.Div(
    id="app-root",
    className="app-root",
    **{"data-theme": "light"},
    children=[
        dcc.Store(id="theme-store", data="light"),
        html.Div(id="tab-resize-sink", style={"display": "none"}),
        build_navbar(),
        build_about_modal(
            source_label=DATA_BUNDLE.source_label,
            updated_at=DATA_BUNDLE.updated_at,
        ),
        html.Main(
            className="main-container",
            children=[
                build_hero_banner(),
                build_filter_panel(),
                html.Div(id="kpi-cards-container"),
                html.Div(id="dynamic-insights-container"),
                html.Div(
                    className="editorial-tabs",
                    children=[
                        dbc.Tabs(
                            id="main-tabs",
                            active_tab="tab-overview",
                            children=[
                                dbc.Tab(
                                    label="Visão Geral",
                                    tab_id="tab-overview",
                                    children=[
                                        dbc.Row(
                                            className="g-4",
                                            children=[
                                                dbc.Col(
                                                    xs=12,
                                                    children=build_chart_card(
                                                        title="Evolução: Salário Mínimo, Renda, IPCA e Dólar",
                                                        subtitle="O dólar descolou dos rendimentos e da inflação a partir de 2020.",
                                                        graph_id="chart-macro-timeline",
                                                    ),
                                                ),
                                                dbc.Col(
                                                    xs=12,
                                                    children=build_chart_card(
                                                        title="Ganho Real Anual sobre o IPCA vs. Salário em Dólar",
                                                        subtitle="Superar a inflação interna não impediu a perda de poder de compra em US$.",
                                                        graph_id="chart-purchasing-power",
                                                    ),
                                                ),
                                            ],
                                        )
                                    ],
                                ),
                                dbc.Tab(
                                    label="Estados e Setores",
                                    tab_id="tab-compare",
                                    children=[
                                        dbc.Row(
                                            className="g-4",
                                            children=[
                                                dbc.Col(
                                                    lg=6,
                                                    xs=12,
                                                    children=build_chart_card(
                                                        title="Renda Média nas 27 UFs",
                                                        subtitle="Clique em um estado no mapa para filtrar o painel.",
                                                        graph_id="chart-brazil-map",
                                                    ),
                                                ),
                                                dbc.Col(
                                                    lg=6,
                                                    xs=12,
                                                    children=build_chart_card(
                                                        title="Rendimento por Setor de Atividade",
                                                        subtitle="Clique em uma barra para isolar o setor frente ao salário mínimo.",
                                                        graph_id="chart-sector-ranking",
                                                    ),
                                                ),
                                            ],
                                        )
                                    ],
                                ),
                                dbc.Tab(
                                    label="Emprego vs. Renda",
                                    tab_id="tab-animation",
                                    children=[
                                        dbc.Row(
                                            className="g-4",
                                            children=[
                                                dbc.Col(
                                                    xs=12,
                                                    children=build_chart_card(
                                                        title="Trajetória dos Estados (2015–2025)",
                                                        subtitle="Aperte Reproduzir para acompanhar a queda do desemprego e a alta da renda.",
                                                        graph_id="chart-animated-bubbles",
                                                    ),
                                                )
                                            ],
                                        ),
                                        build_takeaways_row(),
                                    ],
                                ),
                            ],
                        )
                    ],
                ),
            ],
        ),
        build_footer(),
    ],
)

register_all_callbacks(app, DATA_BUNDLE)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "8050"))
    debug = os.environ.get("DASH_DEBUG", "false").lower() == "true"
    app.run(host="127.0.0.1", port=port, debug=debug)
