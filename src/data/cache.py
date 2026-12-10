"""Persistência em cache SQLite com atualização via API oficial e fallback local seguro."""

from __future__ import annotations

import json
import logging
import sqlite3
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from typing import Any

import pandas as pd

from src.config import (
    CACHE_DB_PATH,
    CACHE_TTL_HOURS,
    DATA_DIR,
    FALLBACK_MACRO_PATH,
    FALLBACK_SECTORS_PATH,
    FALLBACK_UF_PATH,
    GEOJSON_PATH,
)
from src.data.collector import (
    collect_brazil_geojson,
    collect_macro_and_br_income,
    collect_sector_data,
    collect_uf_data,
)
from src.data.processor import enrich_all_datasets

logger = logging.getLogger(__name__)


@dataclass
class DataBundle:
    """Conjunto de dados enriquecidos e metadados de origem para a aplicação."""

    macro_df: pd.DataFrame
    annual_df: pd.DataFrame
    uf_df: pd.DataFrame
    sectors_df: pd.DataFrame
    geojson: dict[str, Any]
    source_label: str
    updated_at: str


def _ensure_data_dir() -> None:
    DATA_DIR.mkdir(parents=True, exist_ok=True)


def _read_sqlite_cache() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, dict[str, str]] | None:
    if not CACHE_DB_PATH.exists():
        return None
    try:
        with sqlite3.connect(CACHE_DB_PATH) as conn:
            meta_df = pd.read_sql_query("SELECT key, value FROM metadata", conn)
            meta = dict(zip(meta_df["key"], meta_df["value"]))
            updated_str = meta.get("updated_at")
            if not updated_str:
                return None

            updated_dt = datetime.fromisoformat(updated_str)
            if datetime.now(timezone.utc) - updated_dt > timedelta(hours=CACHE_TTL_HOURS):
                return None

            macro_df = pd.read_sql_query("SELECT * FROM macro", conn)
            uf_df = pd.read_sql_query("SELECT * FROM uf", conn)
            sectors_df = pd.read_sql_query("SELECT * FROM setores", conn)

            if macro_df.empty or uf_df.empty or sectors_df.empty:
                return None
            return macro_df, uf_df, sectors_df, meta
    except Exception as exc:
        logger.warning("Cache SQLite inválido ou incompleto (%s). Recriando...", exc)
        return None


def _write_sqlite_cache(
    macro_df: pd.DataFrame,
    uf_df: pd.DataFrame,
    sectors_df: pd.DataFrame,
    origin: str,
) -> str:
    _ensure_data_dir()
    now_iso = datetime.now(timezone.utc).isoformat()
    with sqlite3.connect(CACHE_DB_PATH) as conn:
        macro_df.to_sql("macro", conn, if_exists="replace", index=False)
        uf_df.to_sql("uf", conn, if_exists="replace", index=False)
        sectors_df.to_sql("setores", conn, if_exists="replace", index=False)
        meta_df = pd.DataFrame(
            [
                {"key": "updated_at", "value": now_iso},
                {"key": "origin", "value": origin},
            ]
        )
        meta_df.to_sql("metadata", conn, if_exists="replace", index=False)
    return now_iso


def _save_fallback_csvs(
    macro_df: pd.DataFrame,
    uf_df: pd.DataFrame,
    sectors_df: pd.DataFrame,
) -> None:
    _ensure_data_dir()
    macro_df.to_csv(FALLBACK_MACRO_PATH, index=False)
    uf_df.to_csv(FALLBACK_UF_PATH, index=False)
    sectors_df.to_csv(FALLBACK_SECTORS_PATH, index=False)


def _load_fallback_csvs() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    macro_df = pd.read_csv(FALLBACK_MACRO_PATH)
    uf_df = pd.read_csv(FALLBACK_UF_PATH, dtype={"cod_ibge": str})
    sectors_df = pd.read_csv(FALLBACK_SECTORS_PATH, dtype={"cod_ibge": str})
    return macro_df, uf_df, sectors_df


def _load_or_fetch_geojson(force_refresh: bool = False) -> dict[str, Any]:
    _ensure_data_dir()
    if GEOJSON_PATH.exists() and not force_refresh:
        with GEOJSON_PATH.open("r", encoding="utf-8") as fp:
            return json.load(fp)
    try:
        geojson = collect_brazil_geojson()
        with GEOJSON_PATH.open("w", encoding="utf-8") as fp:
            json.dump(geojson, fp, ensure_ascii=False)
        return geojson
    except Exception as exc:
        logger.warning("Falha ao atualizar GeoJSON via IBGE (%s).", exc)
        if GEOJSON_PATH.exists():
            with GEOJSON_PATH.open("r", encoding="utf-8") as fp:
                return json.load(fp)
        raise


def load_dataset(force_refresh: bool = False, write_fallback: bool = False) -> DataBundle:
    """Carrega dados com pipeline resiliente: Cache SQLite -> APIs Oficiais -> Fallback CSV."""
    _ensure_data_dir()
    geojson = _load_or_fetch_geojson(force_refresh=force_refresh)

    # 1. Tenta cache SQLite válido
    if not force_refresh:
        cached = _read_sqlite_cache()
        if cached is not None:
            macro_raw, uf_raw, sectors_raw, meta = cached
            macro_df, annual_df, uf_df, sectors_df = enrich_all_datasets(
                macro_raw, uf_raw, sectors_raw
            )
            origin = meta.get("origin", "api")
            label = (
                "Cache SQLite (BCB + IBGE)"
                if origin == "api"
                else "Cache SQLite (Fallback Local)"
            )
            return DataBundle(
                macro_df=macro_df,
                annual_df=annual_df,
                uf_df=uf_df,
                sectors_df=sectors_df,
                geojson=geojson,
                source_label=label,
                updated_at=meta.get("updated_at", "")[:10],
            )

    # 2. Tenta coleta ao vivo das APIs oficiais (BCB SGS + IBGE SIDRA)
    try:
        macro_raw = collect_macro_and_br_income()
        uf_raw = collect_uf_data()
        sectors_raw = collect_sector_data()

        updated_iso = _write_sqlite_cache(macro_raw, uf_raw, sectors_raw, origin="api")
        if write_fallback or not (
            FALLBACK_MACRO_PATH.exists()
            and FALLBACK_UF_PATH.exists()
            and FALLBACK_SECTORS_PATH.exists()
        ):
            _save_fallback_csvs(macro_raw, uf_raw, sectors_raw)

        macro_df, annual_df, uf_df, sectors_df = enrich_all_datasets(
            macro_raw, uf_raw, sectors_raw
        )
        return DataBundle(
            macro_df=macro_df,
            annual_df=annual_df,
            uf_df=uf_df,
            sectors_df=sectors_df,
            geojson=geojson,
            source_label="APIs Oficiais BCB + IBGE (Cache SQLite)",
            updated_at=updated_iso[:10],
        )
    except Exception as exc:
        logger.warning("APIs indisponíveis (%s). Ativando fallback local em data/.", exc)

    # 3. Fallback local garantido
    macro_raw, uf_raw, sectors_raw = _load_fallback_csvs()
    updated_iso = _write_sqlite_cache(macro_raw, uf_raw, sectors_raw, origin="fallback")
    macro_df, annual_df, uf_df, sectors_df = enrich_all_datasets(
        macro_raw, uf_raw, sectors_raw
    )
    return DataBundle(
        macro_df=macro_df,
        annual_df=annual_df,
        uf_df=uf_df,
        sectors_df=sectors_df,
        geojson=geojson,
        source_label="Fallback Local (BCB + IBGE)",
        updated_at=updated_iso[:10],
    )
