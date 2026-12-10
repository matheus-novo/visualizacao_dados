"""Camada de coleta, cache SQLite, fallback local e processamento de dados."""

from src.data.cache import DataBundle, load_dataset
from src.data.processor import (
    compute_annual_macro_summary,
    filter_datasets,
    prepare_export_dataframe,
)

__all__ = [
    "DataBundle",
    "load_dataset",
    "compute_annual_macro_summary",
    "filter_datasets",
    "prepare_export_dataframe",
]
