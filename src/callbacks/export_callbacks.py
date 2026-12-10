"""Callback de exportação do recorte filtrado em CSV (compatível com Excel pt-BR)."""

from __future__ import annotations

from dash import Dash, Input, Output, State, dcc, no_update

from src.config import END_YEAR, START_YEAR
from src.data import DataBundle, filter_datasets, prepare_export_dataframe


def register_export_callbacks(app: Dash, bundle: DataBundle) -> None:
    @app.callback(
        Output("download-filtered-csv", "data"),
        Input("btn-export-csv", "n_clicks"),
        State("filter-year-range", "value"),
        State("filter-regions", "value"),
        State("filter-ufs", "value"),
        State("filter-sector", "value"),
        prevent_initial_call=True,
    )
    def export_filtered_csv(
        n_clicks: int,
        year_range: list[int] | None,
        regions: list[str] | None,
        ufs: list[str] | None,
        sector: str | None,
    ):
        if not n_clicks:
            return no_update

        years = year_range or [START_YEAR, END_YEAR]
        filtered = filter_datasets(
            bundle.macro_df,
            bundle.annual_df,
            bundle.uf_df,
            bundle.sectors_df,
            year_range=years,
            regions=regions,
            ufs=ufs,
            sector=sector,
        )
        export_df = prepare_export_dataframe(filtered, sector=sector)
        filename = f"poder_de_compra_brasil_{years[0]}_{years[1]}.csv"

        return dcc.send_data_frame(
            export_df.to_csv,
            filename,
            index=False,
            sep=";",
            decimal=",",
            encoding="utf-8-sig",
        )
