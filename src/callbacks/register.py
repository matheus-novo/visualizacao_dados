"""Orquestrador central de registro dos callbacks da aplicação."""

from __future__ import annotations

from dash import Dash

from src.callbacks.dashboard_callbacks import register_dashboard_callbacks
from src.callbacks.export_callbacks import register_export_callbacks
from src.callbacks.filter_callbacks import register_filter_callbacks
from src.callbacks.theme_callbacks import register_theme_callbacks
from src.data import DataBundle


def register_all_callbacks(app: Dash, bundle: DataBundle) -> None:
    register_theme_callbacks(app)
    register_filter_callbacks(app)
    register_dashboard_callbacks(app, bundle)
    register_export_callbacks(app, bundle)
