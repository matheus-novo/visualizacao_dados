"""Barra superior minimalista e modal 'Sobre os dados' (Progressive Disclosure)."""

from __future__ import annotations

import dash_bootstrap_components as dbc
from dash import html

from src.config import APP_TITLE, END_YEAR, START_YEAR


def build_navbar() -> html.Header:
    """Cabeçalho limpo em linha única com seletor de métrica, modal de dados e tema."""
    return html.Header(
        className="editorial-header",
        children=[
            html.Div(
                className="editorial-header-inner",
                children=[
                    html.Div(
                        className="brand-group",
                        children=[
                            html.Div("R$", className="brand-mark"),
                            html.H1(APP_TITLE, className="brand-title"),
                            html.Span(f"{START_YEAR}–{END_YEAR}", className="brand-period"),
                        ],
                    ),
                    html.Div(
                        className="header-controls",
                        children=[
                            html.Div(
                                className="metric-toggle-group",
                                id="metric-toggle-wrapper",
                                children=[
                                    dbc.RadioItems(
                                        id="metric-mode-radio",
                                        className="btn-group",
                                        inputClassName="btn-check",
                                        labelClassName="btn",
                                        labelCheckedClassName="active",
                                        options=[
                                            {"label": "Base 100", "value": "base100"},
                                            {"label": "R$ Reais", "value": "brl"},
                                            {"label": "US$ Dólar", "value": "usd"},
                                        ],
                                        value="base100",
                                        inline=True,
                                    )
                                ],
                            ),
                            dbc.Tooltip(
                                "Alterna a unidade dos gráficos entre índice acumulado, R$ reais e US$.",
                                target="metric-toggle-wrapper",
                                placement="bottom",
                            ),
                            dbc.Button(
                                "Sobre os dados",
                                id="btn-open-about",
                                className="btn-ghost",
                                n_clicks=0,
                            ),
                            dbc.Button(
                                id="theme-toggle-btn",
                                children="☾ Escuro",
                                className="btn-ghost",
                                n_clicks=0,
                            ),
                        ],
                    ),
                ],
            )
        ],
    )


def build_about_modal(source_label: str, updated_at: str) -> dbc.Modal:
    """Modal discreto com fontes oficiais, metodologia de deflacionamento e dicas."""
    return dbc.Modal(
        id="about-modal",
        is_open=False,
        centered=True,
        size="lg",
        children=[
            dbc.ModalHeader(dbc.ModalTitle("Sobre os dados e metodologia")),
            dbc.ModalBody(
                [
                    html.P(
                        f"Status do cache: {source_label} · Atualizado em {updated_at}.",
                        style={"fontSize": "0.84rem", "opacity": "0.78"},
                    ),
                    html.H6("Fontes oficiais utilizadas", className="modal-section-title"),
                    html.Ul(
                        className="modal-list",
                        children=[
                            html.Li(
                                "Banco Central do Brasil (API SGS): Salário Mínimo nominal (1619), "
                                "IPCA mensal (433), Dólar PTAX venda mensal (3698) e Desocupação nacional (24369)."
                            ),
                            html.Li(
                                "IBGE (API SIDRA — PNAD Contínua): Rendimento médio mensal real por UF e por "
                                "10 grupamentos de atividade (Tabela 5442, var. 5932) e Taxa de desocupação por UF (Tabela 4099)."
                            ),
                            html.Li(
                                "IBGE (API de Malhas v3): Polígonos GeoJSON oficiais das 27 Unidades da Federação."
                            ),
                        ],
                    ),
                    html.H6("Metodologia de cálculo", className="modal-section-title"),
                    html.Ul(
                        className="modal-list",
                        children=[
                            html.Li(
                                "Deflacionamento: o Salário Mínimo Real é atualizado pelo IPCA acumulado "
                                "para preços constantes de dez/2025."
                            ),
                            html.Li(
                                "Poder de compra em Dólar: valores nominais de cada período divididos pela "
                                "cotação média do Dólar PTAX do mesmo mês/ano."
                            ),
                            html.Li(
                                "Persistência resiliente: os dados ficam em cache local SQLite (TTL 24h) com "
                                "fallback automático em CSV caso alguma API externa fique indisponível."
                            ),
                        ],
                    ),
                    html.H6("Interatividade", className="modal-section-title"),
                    html.P(
                        "Clique em qualquer estado no mapa, barra no ranking setorial ou bolha na animação "
                        "para cruzar filtros em todo o dashboard. Clique novamente para remover a seleção.",
                        style={"fontSize": "0.85rem", "marginBottom": "0"},
                    ),
                ]
            ),
            dbc.ModalFooter(
                dbc.Button(
                    "Fechar",
                    id="btn-close-about",
                    className="btn-primary-clean",
                    n_clicks=0,
                )
            ),
        ],
    )
