"""Coleta de dados oficiais via APIs do Banco Central (SGS) e IBGE (SIDRA e Malhas)."""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd
import requests

from src.config import END_YEAR, SECTOR_CODE_TO_LABEL, START_YEAR, UF_METADATA

logger = logging.getLogger(__name__)

REQUEST_TIMEOUT = 25
HEADERS = {
    "User-Agent": "VisualizacaoDados-DashApp/1.0 (Academic Storytelling Project)",
    "Accept": "application/json",
}


def _get_json(url: str, timeout: int = REQUEST_TIMEOUT) -> Any:
    resp = requests.get(url, headers=HEADERS, timeout=timeout)
    resp.raise_for_status()
    return resp.json()


def fetch_bcb_sgs_series(
    series_id: int,
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
) -> pd.DataFrame:
    """Consulta série temporal mensal no SGS do Banco Central do Brasil."""
    url = (
        f"https://api.bcb.gov.br/dados/serie/bcdata.sgs.{series_id}/dados"
        f"?formato=json&dataInicial=01/01/{start_year}&dataFinal=31/12/{end_year}"
    )
    payload = _get_json(url)
    if not isinstance(payload, list) or not payload:
        raise ValueError(f"Série BCB {series_id} retornou payload vazio.")

    df = pd.DataFrame(payload)
    df["data"] = pd.to_datetime(df["data"], format="%d/%m/%Y")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    # Garante granularidade mensal (primeiro dia do mês)
    df["data"] = df["data"].dt.to_period("M").dt.to_timestamp()
    df = df.groupby("data", as_index=False)["valor"].mean()
    return df


def _quarter_periods(start_year: int, end_year: int) -> list[str]:
    return [f"{year}0{q}" for year in range(start_year, end_year + 1) for q in range(1, 5)]


def _parse_numeric_ibge(val: Any) -> float | None:
    if val is None:
        return None
    text = str(val).strip()
    if text in {"", "-", "...", "X", ".."}:
        return None
    try:
        return float(text.replace(",", "."))
    except ValueError:
        return None


def collect_macro_and_br_income(
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
) -> pd.DataFrame:
    """Coleta séries mensais do BCB (SM, IPCA, Dólar, Desocupação) + Renda BR (IBGE 5436)."""
    logger.info("Coletando séries macroeconômicas do BCB SGS (%s-%s)...", start_year, end_year)
    sm = fetch_bcb_sgs_series(1619, start_year, end_year).rename(columns={"valor": "salario_minimo"})
    ipca = fetch_bcb_sgs_series(433, start_year, end_year).rename(columns={"valor": "ipca_mensal"})
    usd = fetch_bcb_sgs_series(3698, start_year, end_year).rename(columns={"valor": "dolar_ptax"})
    desoc = fetch_bcb_sgs_series(24369, start_year, end_year).rename(columns={"valor": "desocupacao_br"})

    df = sm.merge(ipca, on="data", how="outer")
    df = df.merge(usd, on="data", how="outer")
    df = df.merge(desoc, on="data", how="outer")
    df = df.sort_values("data").reset_index(drop=True)

    df["ano"] = df["data"].dt.year.astype(int)
    df["mes"] = df["data"].dt.month.astype(int)
    df["trimestre_cod"] = df["ano"].astype(str) + "0" + (((df["mes"] - 1) // 3) + 1).astype(str)

    # Coleta rendimento médio real trimestral do Brasil (IBGE SIDRA 5442, N1, Total=47946)
    periods_str = "|".join(_quarter_periods(start_year, end_year))
    url_br = (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/5442/periodos/{periods_str}"
        "/variaveis/5932?localidades=N1[all]&classificacao=888[47946]"
    )
    br_payload = _get_json(url_br)
    br_series = br_payload[0]["resultados"][0]["series"][0]["serie"]
    br_rows = [
        {"trimestre_cod": str(k), "renda_media_real_br": _parse_numeric_ibge(v)}
        for k, v in br_series.items()
    ]
    br_df = pd.DataFrame(br_rows)

    df = df.merge(br_df, on="trimestre_cod", how="left")
    df = df.drop(columns=["trimestre_cod"])

    for col in ["salario_minimo", "ipca_mensal", "dolar_ptax", "desocupacao_br", "renda_media_real_br"]:
        df[col] = df[col].ffill().bfill()

    df["data"] = df["data"].dt.strftime("%Y-%m-%d")
    return df[
        [
            "data",
            "ano",
            "mes",
            "salario_minimo",
            "ipca_mensal",
            "dolar_ptax",
            "desocupacao_br",
            "renda_media_real_br",
        ]
    ]


def collect_uf_data(
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
) -> pd.DataFrame:
    """Coleta rendimento médio real (5442 Total) e taxa de desocupação (4099) por UF no IBGE SIDRA."""
    logger.info("Coletando dados estaduais da PNAD Contínua no IBGE SIDRA...")
    periods_str = "|".join(_quarter_periods(start_year, end_year))

    url_income = (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/5442/periodos/{periods_str}"
        "/variaveis/5932?localidades=N3[all]&classificacao=888[47946]"
    )
    url_unemp = (
        f"https://servicodados.ibge.gov.br/api/v3/agregados/4099/periodos/{periods_str}"
        "/variaveis/4099?localidades=N3[all]"
    )

    inc_json = _get_json(url_income)
    unemp_json = _get_json(url_unemp)

    inc_records: list[dict[str, Any]] = []
    for item in inc_json[0]["resultados"][0]["series"]:
        cod = str(item["localidade"]["id"])
        if cod not in UF_METADATA:
            continue
        for periodo, val in item["serie"].items():
            num = _parse_numeric_ibge(val)
            if num is not None:
                inc_records.append(
                    {"cod_ibge": cod, "ano": int(str(periodo)[:4]), "renda_media_real": num}
                )

    unemp_records: list[dict[str, Any]] = []
    for item in unemp_json[0]["resultados"][0]["series"]:
        cod = str(item["localidade"]["id"])
        if cod not in UF_METADATA:
            continue
        for periodo, val in item["serie"].items():
            num = _parse_numeric_ibge(val)
            if num is not None:
                unemp_records.append(
                    {"cod_ibge": cod, "ano": int(str(periodo)[:4]), "taxa_desocupacao": num}
                )

    inc_df = (
        pd.DataFrame(inc_records)
        .groupby(["cod_ibge", "ano"], as_index=False)["renda_media_real"]
        .mean()
    )
    unemp_df = (
        pd.DataFrame(unemp_records)
        .groupby(["cod_ibge", "ano"], as_index=False)["taxa_desocupacao"]
        .mean()
    )

    uf_df = inc_df.merge(unemp_df, on=["cod_ibge", "ano"], how="inner")
    uf_df["sigla"] = uf_df["cod_ibge"].map(lambda c: UF_METADATA[c]["sigla"])
    uf_df["uf_nome"] = uf_df["cod_ibge"].map(lambda c: UF_METADATA[c]["nome"])
    uf_df["regiao"] = uf_df["cod_ibge"].map(lambda c: UF_METADATA[c]["regiao"])
    uf_df["renda_media_real"] = uf_df["renda_media_real"].round(2)
    uf_df["taxa_desocupacao"] = uf_df["taxa_desocupacao"].round(2)

    return uf_df[
        ["ano", "cod_ibge", "sigla", "uf_nome", "regiao", "renda_media_real", "taxa_desocupacao"]
    ].sort_values(["ano", "cod_ibge"]).reset_index(drop=True)


def collect_sector_data(
    start_year: int = START_YEAR,
    end_year: int = END_YEAR,
) -> pd.DataFrame:
    """Coleta rendimento médio real por grupamento de atividade e UF (IBGE SIDRA 5442)."""
    logger.info("Coletando rendimento por setor de atividade e UF no IBGE SIDRA (5442)...")
    sector_codes = ",".join(SECTOR_CODE_TO_LABEL.keys())
    all_periods = _quarter_periods(start_year, end_year)

    # Divide em dois blocos para resposta rápida e leve no SIDRA
    mid = len(all_periods) // 2
    batches = [all_periods[:mid], all_periods[mid:]]

    records: list[dict[str, Any]] = []
    for batch in batches:
        if not batch:
            continue
        periods_str = "|".join(batch)
        url = (
            f"https://servicodados.ibge.gov.br/api/v3/agregados/5442/periodos/{periods_str}"
            f"/variaveis/5932?localidades=N3[all]&classificacao=888[{sector_codes}]"
        )
        payload = _get_json(url, timeout=35)
        for resultado in payload[0]["resultados"]:
            cat_dict = resultado["classificacoes"][0]["categoria"]
            cat_id = str(next(iter(cat_dict.keys())))
            setor_label = SECTOR_CODE_TO_LABEL.get(cat_id, next(iter(cat_dict.values())))
            for item in resultado["series"]:
                cod = str(item["localidade"]["id"])
                if cod not in UF_METADATA:
                    continue
                for periodo, val in item["serie"].items():
                    num = _parse_numeric_ibge(val)
                    if num is not None:
                        records.append(
                            {
                                "ano": int(str(periodo)[:4]),
                                "cod_ibge": cod,
                                "setor": setor_label,
                                "renda_media_real": num,
                            }
                        )

    df = (
        pd.DataFrame(records)
        .groupby(["ano", "cod_ibge", "setor"], as_index=False)["renda_media_real"]
        .mean()
    )
    df["sigla"] = df["cod_ibge"].map(lambda c: UF_METADATA[c]["sigla"])
    df["uf_nome"] = df["cod_ibge"].map(lambda c: UF_METADATA[c]["nome"])
    df["regiao"] = df["cod_ibge"].map(lambda c: UF_METADATA[c]["regiao"])
    df["renda_media_real"] = df["renda_media_real"].round(2)

    return df[
        ["ano", "cod_ibge", "sigla", "uf_nome", "regiao", "setor", "renda_media_real"]
    ].sort_values(["ano", "cod_ibge", "setor"]).reset_index(drop=True)


def collect_brazil_geojson() -> dict[str, Any]:
    """Baixa a malha oficial simplificada das 27 UFs da API de Malhas do IBGE."""
    logger.info("Coletando malha GeoJSON oficial das 27 UFs (IBGE Malhas v3)...")
    url = (
        "https://servicodados.ibge.gov.br/api/v3/malhas/paises/BR"
        "?intrarregiao=UF&qualidade=minima&formato=application/vnd.geo+json"
    )
    geojson = _get_json(url, timeout=25)
    for feat in geojson.get("features", []):
        cod = str(feat.get("properties", {}).get("codarea", ""))
        if cod in UF_METADATA:
            feat["properties"]["sigla"] = UF_METADATA[cod]["sigla"]
            feat["properties"]["nome"] = UF_METADATA[cod]["nome"]
            feat["properties"]["regiao"] = UF_METADATA[cod]["regiao"]
    return geojson
