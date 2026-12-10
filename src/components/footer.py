"""Rodapé minimalista em linha única."""

from __future__ import annotations

from dash import html

from src.config import AUTHOR_ID, AUTHOR_NAME, COURSE_NAME


def build_footer() -> html.Footer:
    return html.Footer(
        className="app-footer",
        children=[
            html.Div(
                className="footer-inner",
                children=[
                    html.Div(
                        [
                            html.Span(f"{AUTHOR_NAME} ", className="footer-author"),
                            html.Span(f"({AUTHOR_ID}) · {COURSE_NAME}"),
                        ]
                    ),
                    html.Div("Fontes oficiais: Banco Central (SGS) e IBGE (PNAD Contínua)"),
                ],
            )
        ],
    )
