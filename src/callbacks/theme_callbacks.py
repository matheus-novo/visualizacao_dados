"""Callbacks de Tema Claro/Escuro, Modal 'Sobre os dados' e resize de gráficos em abas."""

from __future__ import annotations

from dash import Dash, Input, Output, State, ctx, no_update


def register_theme_callbacks(app: Dash) -> None:
    @app.callback(
        Output("theme-store", "data"),
        Output("app-root", "data-theme"),
        Output("theme-toggle-btn", "children"),
        Output("about-modal", "className"),
        Input("theme-toggle-btn", "n_clicks"),
        State("theme-store", "data"),
        prevent_initial_call=True,
    )
    def toggle_theme(n_clicks: int, current_theme: str):
        if not n_clicks:
            return no_update, no_update, no_update, no_update
        new_theme = "dark" if current_theme != "dark" else "light"
        btn_label = "☀ Claro" if new_theme == "dark" else "☾ Escuro"
        modal_cls = "app-modal-dark" if new_theme == "dark" else ""
        return new_theme, new_theme, btn_label, modal_cls

    @app.callback(
        Output("about-modal", "is_open"),
        Input("btn-open-about", "n_clicks"),
        Input("btn-close-about", "n_clicks"),
        State("about-modal", "is_open"),
        prevent_initial_call=True,
    )
    def toggle_about_modal(open_clicks: int, close_clicks: int, is_open: bool):
        trigger = ctx.triggered_id
        if trigger == "btn-open-about" and open_clicks:
            return True
        if trigger == "btn-close-about" and close_clicks:
            return False
        return is_open

    # Garante que gráficos Plotly dentro de abas Bootstrap redimensionem ao 100% da largura
    app.clientside_callback(
        """
        function(activeTab) {
            setTimeout(function() {
                window.dispatchEvent(new Event('resize'));
            }, 60);
            return '';
        }
        """,
        Output("tab-resize-sink", "children"),
        Input("main-tabs", "active_tab"),
    )
