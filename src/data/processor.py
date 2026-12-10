"""Limpeza, enriquecimento econômico (deflacionamento IPCA e câmbio) e filtragem segura."""

from __future__ import annotations

from typing import Any

import pandas as pd


def enrich_all_datasets(
    macro_raw: pd.DataFrame,
    uf_raw: pd.DataFrame,
    sectors_raw: pd.DataFrame,
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Aplica deflacionamento pelo IPCA e conversão cambial PTAX em todas as tabelas."""
    macro = macro_raw.copy()
    macro["data"] = pd.to_datetime(macro["data"])
    macro = macro.sort_values("data").reset_index(drop=True)

    # Constrói índice acumulado do IPCA (base 100 no primeiro mês da série)
    # e fator deflator para trazer valores nominais a preços constantes do último mês (dez/2025)
    fator_acum = (1.0 + macro["ipca_mensal"] / 100.0).cumprod()
    macro["ipca_indice_base100"] = (fator_acum / fator_acum.iloc[0]) * 100.0
    deflator_para_atual = fator_acum.iloc[-1] / fator_acum
    macro["deflator_ipca"] = deflator_para_atual

    # Salário mínimo real (a preços constantes do mês mais recente) e em dólares
    macro["salario_minimo_real"] = (macro["salario_minimo"] * deflator_para_atual).round(2)
    macro["salario_minimo_usd"] = (macro["salario_minimo"] / macro["dolar_ptax"]).round(2)

    # Renda média Brasil: IBGE 5436 já é real (a preços constantes); convertemos para nominal do mês
    # para dividir pelo dólar PTAX daquele mesmo mês (poder de compra internacional real da época)
    macro["renda_media_nominal_br"] = (
        macro["renda_media_real_br"] / deflator_para_atual
    ).round(2)
    macro["renda_media_usd_br"] = (
        macro["renda_media_nominal_br"] / macro["dolar_ptax"]
    ).round(2)

    annual_df = compute_annual_macro_summary(macro)

    # Enriquecimento por UF
    uf = uf_raw.copy()
    uf["cod_ibge"] = uf["cod_ibge"].astype(str).str.zfill(2)
    uf["ano"] = uf["ano"].astype(int)
    uf = uf.merge(
        annual_df[
            [
                "ano",
                "dolar_medio",
                "deflator_medio",
                "sm_nominal",
                "sm_real",
                "sm_usd",
            ]
        ],
        on="ano",
        how="left",
    )
    uf["renda_media_nominal"] = (uf["renda_media_real"] / uf["deflator_medio"]).round(2)
    uf["renda_media_usd"] = (uf["renda_media_nominal"] / uf["dolar_medio"]).round(2)
    uf["multiplos_sm"] = (uf["renda_media_real"] / uf["sm_real"]).round(2)

    # Enriquecimento por Setor e UF
    sectors = sectors_raw.copy()
    sectors["cod_ibge"] = sectors["cod_ibge"].astype(str).str.zfill(2)
    sectors["ano"] = sectors["ano"].astype(int)
    sectors = sectors.merge(
        annual_df[["ano", "dolar_medio", "deflator_medio", "sm_real", "sm_usd"]],
        on="ano",
        how="left",
    )
    sectors["renda_media_nominal"] = (
        sectors["renda_media_real"] / sectors["deflator_medio"]
    ).round(2)
    sectors["renda_media_usd"] = (
        sectors["renda_media_nominal"] / sectors["dolar_medio"]
    ).round(2)
    sectors["multiplos_sm"] = (sectors["renda_media_real"] / sectors["sm_real"]).round(2)

    return macro, annual_df, uf, sectors


def compute_annual_macro_summary(macro_df: pd.DataFrame) -> pd.DataFrame:
    """Agrega indicadores macroeconômicos por ano com ganho real anual sobre o IPCA."""
    rows: list[dict[str, Any]] = []
    for ano, grp in macro_df.groupby("ano", sort=True):
        ipca_ano = ((1.0 + grp["ipca_mensal"] / 100.0).prod() - 1.0) * 100.0
        rows.append(
            {
                "ano": int(ano),
                "sm_nominal": round(float(grp["salario_minimo"].mean()), 2),
                "sm_nominal_dez": round(float(grp["salario_minimo"].iloc[-1]), 2),
                "sm_real": round(float(grp["salario_minimo_real"].mean()), 2),
                "sm_usd": round(float(grp["salario_minimo_usd"].mean()), 2),
                "dolar_medio": round(float(grp["dolar_ptax"].mean()), 2),
                "deflator_medio": float(grp["deflator_ipca"].mean()),
                "ipca_ano_pct": round(float(ipca_ano), 2),
                "renda_media_real_br": round(float(grp["renda_media_real_br"].mean()), 2),
                "renda_media_usd_br": round(float(grp["renda_media_usd_br"].mean()), 2),
                "desocupacao_br": round(float(grp["desocupacao_br"].mean()), 2),
            }
        )

    annual = pd.DataFrame(rows).sort_values("ano").reset_index(drop=True)
    # Reajuste nominal do SM vs IPCA do ano anterior (ou variação média real ano a ano)
    annual["sm_var_real_pct"] = (annual["sm_real"].pct_change() * 100.0).round(2)
    annual["sm_var_usd_pct"] = (annual["sm_usd"].pct_change() * 100.0).round(2)
    annual["renda_var_real_pct"] = (
        annual["renda_media_real_br"].pct_change() * 100.0
    ).round(2)
    # Primeiro ano da série usa variação intra-ano (jan vs dez) para não ficar vazio
    first_year = int(annual["ano"].iloc[0])
    g0 = macro_df[macro_df["ano"] == first_year]
    if not g0.empty:
        intra_real = ((g0["salario_minimo_real"].iloc[-1] / g0["salario_minimo_real"].iloc[0]) - 1.0) * 100.0
        annual.loc[0, "sm_var_real_pct"] = round(float(intra_real), 2)
        annual.loc[0, "sm_var_usd_pct"] = round(
            float(((g0["salario_minimo_usd"].iloc[-1] / g0["salario_minimo_usd"].iloc[0]) - 1.0) * 100.0),
            2,
        )
        annual.loc[0, "renda_var_real_pct"] = 0.0

    return annual


def filter_datasets(
    macro_df: pd.DataFrame,
    annual_df: pd.DataFrame,
    uf_df: pd.DataFrame,
    sectors_df: pd.DataFrame,
    year_range: list[int] | tuple[int, int],
    regions: list[str] | None = None,
    ufs: list[str] | None = None,
    sector: str | None = None,
) -> dict[str, Any]:
    """Filtra todas as tabelas de acordo com filtros globais e seleções cruzadas."""
    y_start, y_end = int(year_range[0]), int(year_range[1])

    f_macro = macro_df[(macro_df["ano"] >= y_start) & (macro_df["ano"] <= y_end)].copy()
    f_annual = annual_df[(annual_df["ano"] >= y_start) & (annual_df["ano"] <= y_end)].copy()
    f_uf = uf_df[(uf_df["ano"] >= y_start) & (uf_df["ano"] <= y_end)].copy()
    f_sec = sectors_df[(sectors_df["ano"] >= y_start) & (sectors_df["ano"] <= y_end)].copy()

    if regions:
        f_uf = f_uf[f_uf["regiao"].isin(regions)]
        f_sec = f_sec[f_sec["regiao"].isin(regions)]

    if ufs:
        f_uf = f_uf[f_uf["sigla"].isin(ufs)]
        f_sec = f_sec[f_sec["sigla"].isin(ufs)]

    # Mantemos também a tabela setorial sem filtrar o próprio setor para permitir
    # destacar o setor selecionado no ranking comparativo
    f_sec_all = f_sec.copy()
    if sector and sector != "TODOS":
        f_sec_selected = f_sec[f_sec["setor"] == sector].copy()
    else:
        f_sec_selected = f_sec.copy()

    # Se um setor específico está selecionado, sobrepomos a renda da UF pela renda daquele setor
    # para que mapa, KPIs e bolhas reajam de forma genuína ao filtro setorial!
    if sector and sector != "TODOS":
        if not f_sec_selected.empty and not f_uf.empty:
            f_uf = f_uf.drop(
                columns=["renda_media_real", "renda_media_nominal", "renda_media_usd", "multiplos_sm"]
            ).merge(
                f_sec_selected[
                    [
                        "ano",
                        "cod_ibge",
                        "renda_media_real",
                        "renda_media_nominal",
                        "renda_media_usd",
                        "multiplos_sm",
                    ]
                ],
                on=["ano", "cod_ibge"],
                how="inner",
            )
        else:
            f_uf = f_uf.iloc[0:0].copy()

    is_empty = f_macro.empty or f_uf.empty or f_sec_selected.empty

    return {
        "macro": f_macro,
        "annual": f_annual,
        "uf": f_uf,
        "sectors_all": f_sec_all,
        "sectors_selected": f_sec_selected,
        "year_start": y_start,
        "year_end": y_end,
        "is_empty": is_empty,
    }


def prepare_export_dataframe(filtered: dict[str, Any], sector: str | None = None) -> pd.DataFrame:
    """Prepara tabela limpa e pronta para exportação CSV pelo usuário."""
    uf = filtered["uf"]
    if uf.empty:
        return pd.DataFrame(
            columns=[
                "ano",
                "regiao",
                "uf_sigla",
                "uf_nome",
                "setor",
                "renda_media_real_brl",
                "renda_media_usd",
                "salario_minimo_real_brl",
                "salario_minimo_usd",
                "multiplos_sm",
                "taxa_desocupacao_pct",
                "dolar_ptax_medio",
            ]
        )

    out = uf[
        [
            "ano",
            "regiao",
            "sigla",
            "uf_nome",
            "renda_media_real",
            "renda_media_usd",
            "sm_real",
            "sm_usd",
            "multiplos_sm",
            "taxa_desocupacao",
            "dolar_medio",
        ]
    ].copy()
    out.insert(4, "setor", sector if (sector and sector != "TODOS") else "Todos os setores")
    out.columns = [
        "ano",
        "regiao",
        "uf_sigla",
        "uf_nome",
        "setor",
        "renda_media_real_brl",
        "renda_media_usd",
        "salario_minimo_real_brl",
        "salario_minimo_usd",
        "multiplos_sm",
        "taxa_desocupacao_pct",
        "dolar_ptax_medio",
    ]
    return out.sort_values(["ano", "regiao", "uf_sigla"]).reset_index(drop=True)
