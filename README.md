# Poder de Compra no Brasil (2015–2025) — Storytelling com Dados

Aplicação web interativa de **Data Storytelling** construída em **Python + Plotly Dash** para a disciplina de **Visualização de Dados**, investigando a pergunta central:

> **O salário mínimo e a renda média do brasileiro realmente acompanharam a inflação e a alta do dólar nos últimos 10 anos?**

---

## 1. Contextualização e Arquitetura da Narrativa

Ao longo da década de **2015 a 2025**, o trabalhador brasileiro atravessou a recessão de 2015–2016, a pandemia de COVID-19, o choque inflacionário de 2021–2022 e uma forte desvalorização cambial. Esta aplicação organiza dados oficiais do **Banco Central do Brasil (BCB)** e do **IBGE (PNAD Contínua)** em uma interface editorial minimalista (*progressive disclosure*), estruturada em **3 abas limpas** (máximo de 2 gráficos por aba) com barra de filtros compacta em linha única, 4 KPIs enxutos, 3 insights dinâmicos curtos e modal **"Sobre os dados"**:

1. **Aba `Visão Geral`:**
   - **Série Temporal Mensal (2015–2025):** Salário Mínimo, Renda Média, IPCA Acumulado e Dólar PTAX em **Base 100**, **R$ Reais** ou **US$ Dólar**.
   - **Ganho Real Anual vs. Salário Mínimo em US$:** gráfico combinado contrastando variação real sobre o IPCA (barras semânticas) e poder de compra internacional (linha em dólar).
2. **Aba `Estados e Setores`:**
   - **Mapa Coroplético Interativo das 27 UFs** (GeoJSON oficial do IBGE) com *cross-filtering* por clique.
   - **Ranking Horizontal por Setor de Atividade** (10 grupamentos da PNAD Contínua frente ao piso nacional) com *cross-filtering* por clique.
3. **Aba `Emprego vs. Renda`:**
   - **Visualização Animada (Play/Pause):** trajetória anual de **Taxa de Desocupação (%) vs. Renda Média** para todos os 27 estados (2015–2025), acompanhada de 3 cartões enxutos de síntese.

---

## 2. Fontes de Dados Oficiais e Estratégia de Cache/Fallback

| Fonte Oficial | Série / Tabela | Indicador | Periodicidade |
| :--- | :--- | :--- | :--- |
| **Banco Central (API SGS)** | Série `1619` | Salário Mínimo Nominal (R$) | Mensal (2015–2025) |
| **Banco Central (API SGS)** | Série `433` | IPCA — Variação Mensal (%) | Mensal (2015–2025) |
| **Banco Central (API SGS)** | Série `3698` | Taxa de Câmbio — Dólar Venda (Média mensal) | Mensal (2015–2025) |
| **Banco Central (API SGS)** | Série `24369` | Taxa de Desocupação Nacional (%) | Mensal (2015–2025) |
| **IBGE (API SIDRA / PNAD Contínua)** | Tabela `5442` (var `5932`, Total e 10 setores) | Rendimento médio mensal real por UF, Brasil e Grupamento de Atividade | Trimestral → Anual |
| **IBGE (API SIDRA / PNAD Contínua)** | Tabela `4099` (var `4099`) | Taxa de desocupação por UF e Brasil | Trimestral → Anual |
| **IBGE (API de Malhas v3)** | `malhas/paises/BR` (`UF`) | Polígonos GeoJSON simplificados das 27 UFs | Estático / Cacheado |

### Pipeline Resiliente (`src/data/`)
1. **Cache Local em SQLite (`data/cache.db`):** na primeira execução, os dados oficiais são coletados, limpos e persistidos localmente com TTL de 24 horas, garantindo carregamento rápido nas visitas seguintes.
2. **Fallback Local Garantido (`data/fallback_*.csv` + `data/br_uf_geojson.json`):** caso alguma API governamental esteja fora do ar ou o ambiente esteja sem internet, o painel ativa automaticamente os arquivos locais (gerados a partir dos mesmos dados oficiais), garantindo que a aplicação nunca quebre.

---

## 3. Arquitetura do Projeto

```text
visualizacao_dados/
├── app.py                          # Ponto de entrada Dash (expõe `app` e `server = app.server`)
├── requirements.txt                # Dependências enxutas com versões fixas
├── .gitignore
├── README.md
├── assets/
│   └── style.css                   # Design editorial, temas Claro/Escuro e responsividade
├── data/
│   ├── br_uf_geojson.json          # Malha GeoJSON oficial das 27 UFs (IBGE)
│   ├── fallback_macro.csv          # Fallback local: séries macroeconômicas (BCB + IBGE)
│   ├── fallback_uf.csv             # Fallback local: renda e desocupação por UF (IBGE)
│   └── fallback_setores.csv        # Fallback local: renda por grupamento de atividade e UF
└── src/
    ├── config.py                   # Constantes, metadados das 27 UFs e paletas acessíveis
    ├── data/
    │   ├── collector.py            # Integração com APIs BCB SGS e IBGE SIDRA/Malhas
    │   ├── cache.py                # Persistência SQLite + fallback transparente
    │   └── processor.py            # Deflacionamento IPCA, câmbio PTAX e filtragem segura
    ├── components/
    │   ├── navbar.py               # Cabeçalho fixo + seletor de métrica + tema Claro/Escuro
    │   ├── filters.py              # Filtros globais, status de cross-filter, Reset e Exportar CSV
    │   ├── kpi_cards.py            # Cards de KPI com variações e tendências
    │   ├── storytelling.py         # Hero, Atos, Insights Dinâmicos, Conclusões e Metodologia
    │   └── footer.py               # Rodapé institucional
    ├── charts/
    │   ├── theme.py                # Tema Plotly unificado (Claro/Escuro), formato pt-BR e estado vazio
    │   ├── macro_timeline.py       # Gráfico 1: Série temporal multi-indicador
    │   ├── brazil_map.py           # Gráfico 2: Mapa coroplético das 27 UFs
    │   ├── sector_ranking.py       # Gráfico 3: Ranking horizontal de setores
    │   ├── animated_bubbles.py     # Gráfico 4: Bolhas animadas (Play/Pause) — Emprego vs. Renda
    │   └── purchasing_power.py     # Gráfico 5: Ganho real anual (%) vs. Salário Mínimo em US$
    └── callbacks/
        ├── register.py             # Registro centralizado de callbacks
        ├── theme_callbacks.py      # Alternância Claro/Escuro sincronizada com CSS e gráficos
        ├── filter_callbacks.py     # Região ↔ UF, cross-filtering bidirecional e Limpar filtros
        ├── dashboard_callbacks.py  # Atualização de KPIs, Insights e os 5 gráficos
        └── export_callbacks.py     # Download do recorte filtrado em CSV (`dcc.Download`)
```

---

## 4. Decisões de Design, UX e Acessibilidade

- **Paleta Acessível para Daltonismo:** utilização da paleta **Okabe-Ito** adaptada (azul petróleo `#0072B2`, esmeralda `#009E73`, vermelhão `#D55E00`, ameixa `#CC79A7`, âmbar `#E69F00`) para séries categóricas e da escala **Cividis** no mapa coroplético.
- **Tema Claro / Escuro Sincronizado:** o botão no cabeçalho alterna simultaneamente as variáveis CSS da interface (`data-theme="dark"`) e os layouts/cores de todos os 5 gráficos Plotly.
- **Tipografia e Formatação Brasileira:** hierarquia com `Plus Jakarta Sans` (títulos), `Inter` (corpo e `tabular-nums`) e `JetBrains Mono` (etiquetas). Todos os tooltips (`hovertemplate`) formatam valores em padrão pt-BR (`R$ 3.640`, `US$ 278`, `+12,4%`).
- **Interatividade e Resiliência:** filtros globais com botão *Limpar filtros*, *cross-filtering* ao clicar em estados (mapa/bolhas) ou setores (ranking), estado vazio tratado de forma amigável, indicadores `dcc.Loading` e exportação em CSV compatível com Excel (`;`, vírgula decimal e `utf-8-sig`).

---

## 5. Como Executar Localmente

### Pré-requisitos
- Python **3.10+** instalado.

### Passo a passo

```bash
# 1. Crie e ative o ambiente virtual
python -m venv .venv

# Windows (PowerShell)
.\.venv\Scripts\Activate.ps1

# Linux / macOS
source .venv/bin/activate

# 2. Instale as dependências
pip install -r requirements.txt

# 3. Execute a aplicação
python app.py
```

Acesse no navegador: **[http://127.0.0.1:8050](http://127.0.0.1:8050)**

---

## 6. Deploy no Plotly Cloud

O projeto já está preparado para deploy imediato no **Plotly Cloud** (e também compatível com Render, Railway ou Gunicorn):

- `app.py` na raiz expondo `app` e `server = app.server`;
- `requirements.txt` enxuto com versões fixas (sem dependências nativas pesadas);
- Datasets de fallback versionados em `data/` garantindo funcionamento imediato mesmo sem acesso inicial às APIs externas.

### Passos para publicar no Plotly Cloud
1. Crie um repositório no GitHub e envie o projeto (`git push`).
2. Acesse **[Plotly Cloud](https://cloud.plotly.com)** e faça login.
3. Clique em **New App** → conecte o repositório GitHub (ou faça upload dos arquivos).
4. Confirme o arquivo de entrada `app.py` e o objeto `server`.
5. Clique em **Deploy** e adicione a URL pública abaixo:

- **Link de Deploy (Plotly Cloud):** *(inserir URL pública após publicação no Plotly Cloud)*

---

## 7. Autoria

- **Integrante:** Matheus Novo (Matrícula: `23.1.001127`)
- **Disciplina:** Visualização de Dados
