"""Configurações globais, metadados geográficos e paletas acessíveis da aplicação."""

from __future__ import annotations

from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"

CACHE_DB_PATH = DATA_DIR / "cache.db"
GEOJSON_PATH = DATA_DIR / "br_uf_geojson.json"
FALLBACK_MACRO_PATH = DATA_DIR / "fallback_macro.csv"
FALLBACK_UF_PATH = DATA_DIR / "fallback_uf.csv"
FALLBACK_SECTORS_PATH = DATA_DIR / "fallback_setores.csv"

CACHE_TTL_HOURS = 24
START_YEAR = 2015
END_YEAR = 2025

APP_TITLE = "Poder de Compra no Brasil"
APP_SUBTITLE = "Salário e renda acompanharam a inflação e o dólar?"
APP_LEAD = "Uma década de dados oficiais (BCB e IBGE) sobre inflação, câmbio e trabalho."
AUTHOR_NAME = "Matheus Novo"
AUTHOR_ID = "23.1.001127"
COURSE_NAME = "Visualização de Dados"

# Mapeamento oficial IBGE (código de 2 dígitos -> sigla, nome e Grande Região)
UF_METADATA: dict[str, dict[str, str]] = {
    "11": {"sigla": "RO", "nome": "Rondônia", "regiao": "Norte"},
    "12": {"sigla": "AC", "nome": "Acre", "regiao": "Norte"},
    "13": {"sigla": "AM", "nome": "Amazonas", "regiao": "Norte"},
    "14": {"sigla": "RR", "nome": "Roraima", "regiao": "Norte"},
    "15": {"sigla": "PA", "nome": "Pará", "regiao": "Norte"},
    "16": {"sigla": "AP", "nome": "Amapá", "regiao": "Norte"},
    "17": {"sigla": "TO", "nome": "Tocantins", "regiao": "Norte"},
    "21": {"sigla": "MA", "nome": "Maranhão", "regiao": "Nordeste"},
    "22": {"sigla": "PI", "nome": "Piauí", "regiao": "Nordeste"},
    "23": {"sigla": "CE", "nome": "Ceará", "regiao": "Nordeste"},
    "24": {"sigla": "RN", "nome": "Rio Grande do Norte", "regiao": "Nordeste"},
    "25": {"sigla": "PB", "nome": "Paraíba", "regiao": "Nordeste"},
    "26": {"sigla": "PE", "nome": "Pernambuco", "regiao": "Nordeste"},
    "27": {"sigla": "AL", "nome": "Alagoas", "regiao": "Nordeste"},
    "28": {"sigla": "SE", "nome": "Sergipe", "regiao": "Nordeste"},
    "29": {"sigla": "BA", "nome": "Bahia", "regiao": "Nordeste"},
    "31": {"sigla": "MG", "nome": "Minas Gerais", "regiao": "Sudeste"},
    "32": {"sigla": "ES", "nome": "Espírito Santo", "regiao": "Sudeste"},
    "33": {"sigla": "RJ", "nome": "Rio de Janeiro", "regiao": "Sudeste"},
    "35": {"sigla": "SP", "nome": "São Paulo", "regiao": "Sudeste"},
    "41": {"sigla": "PR", "nome": "Paraná", "regiao": "Sul"},
    "42": {"sigla": "SC", "nome": "Santa Catarina", "regiao": "Sul"},
    "43": {"sigla": "RS", "nome": "Rio Grande do Sul", "regiao": "Sul"},
    "50": {"sigla": "MS", "nome": "Mato Grosso do Sul", "regiao": "Centro-Oeste"},
    "51": {"sigla": "MT", "nome": "Mato Grosso", "regiao": "Centro-Oeste"},
    "52": {"sigla": "GO", "nome": "Goiás", "regiao": "Centro-Oeste"},
    "53": {"sigla": "DF", "nome": "Distrito Federal", "regiao": "Centro-Oeste"},
}

SIGLA_TO_COD: dict[str, str] = {v["sigla"]: k for k, v in UF_METADATA.items()}
SIGLA_TO_INFO: dict[str, dict[str, str]] = {
    v["sigla"]: {"cod_ibge": k, **v} for k, v in UF_METADATA.items()
}

REGIOES_ORDEM: list[str] = ["Norte", "Nordeste", "Centro-Oeste", "Sudeste", "Sul"]

# Mapeamento limpo das categorias de Grupamentos de Atividade (IBGE SIDRA 5442 / Classificação 888)
SECTOR_CODE_TO_LABEL: dict[str, str] = {
    "47947": "Agropecuária",
    "47948": "Indústria Geral",
    "47949": "Construção",
    "47950": "Comércio e Reparação",
    "56622": "Transporte e Logística",
    "56623": "Alojamento e Alimentação",
    "56624": "Informação e Finanças",
    "60032": "Adm. Pública, Saúde e Educação",
    "56627": "Outros Serviços",
    "56628": "Serviços Domésticos",
}

# Paleta editorial minimalista (1 cor principal + neutros + semântica verde/vermelho)
PALETTE_LIGHT: dict[str, str] = {
    "bg": "#F9FAFB",
    "surface": "#FFFFFF",
    "surface_alt": "#F3F4F6",
    "text": "#111827",
    "text_muted": "#6B7280",
    "grid": "rgba(15, 23, 42, 0.07)",
    "border": "#E5E7EB",
    "sm": "#2563EB",        # Cor principal de destaque (Azul editorial)
    "renda": "#0F172A",     # Neutro forte (Grafite)
    "ipca": "#64748B",      # Neutro médio (Ardósia)
    "dolar": "#DC2626",     # Semântica negativa / pressão cambial
    "accent": "#2563EB",    # Cor principal única
    "positive": "#059669",  # Verde semântico (ganho real)
    "negative": "#DC2626",  # Vermelho semântico (perda real)
    "neutral": "#9CA3AF",
}

PALETTE_DARK: dict[str, str] = {
    "bg": "#0B0F19",
    "surface": "#111827",
    "surface_alt": "#1F2937",
    "text": "#F9FAFB",
    "text_muted": "#9CA3AF",
    "grid": "rgba(255, 255, 255, 0.08)",
    "border": "#1F2937",
    "sm": "#60A5FA",        # Cor principal luminosa
    "renda": "#E5E7EB",     # Neutro claro
    "ipca": "#94A3B8",      # Neutro médio
    "dolar": "#F87171",     # Semântica negativa suave
    "accent": "#60A5FA",    # Cor principal única
    "positive": "#34D399",  # Verde semântico suave
    "negative": "#F87171",  # Vermelho semântico suave
    "neutral": "#6B7280",
}

REGION_COLORS_LIGHT: dict[str, str] = {
    "Sudeste": "#2563EB",
    "Sul": "#0F766E",
    "Centro-Oeste": "#64748B",
    "Norte": "#059669",
    "Nordeste": "#D97706",
}

REGION_COLORS_DARK: dict[str, str] = {
    "Sudeste": "#60A5FA",
    "Sul": "#2DD4BF",
    "Centro-Oeste": "#94A3B8",
    "Norte": "#34D399",
    "Nordeste": "#FBBF24",
}

# Marcos históricos curtos e discretos para a série temporal
HISTORICAL_MILESTONES: list[dict[str, str | int]] = [
    {"date": "2020-04-01", "year": 2020, "label": "Pandemia"},
    {"date": "2021-12-01", "year": 2021, "label": "Choque IPCA"},
]
