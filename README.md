# tcc-text2sql-llm

Repositório de código, perguntas, contextos, dados brutos e resultados do Trabalho de Conclusão de Curso **"Avaliação Comparativa de Modelos de Linguagem na Geração de SQL: Influência da Modelagem e da Documentação dos Dados"** (Diego Diniz da Cruz Gomes, Bacharelado em Sistemas de Informação, UFRPE; orientação: Profa. Rafaella Leandra Souza do Nascimento).

Este estudo investiga experimentalmente em que medida a preparação dos dados — passar de uma camada bruta normalizada para uma camada modelada em esquema estrela com dbt e acrescentar documentação de tabelas, colunas e valores categóricos — melhora a acurácia de modelos de linguagem, dos pequenos (SLMs) aos de grande porte (LLMs), na geração de consultas SQL (*text-to-SQL*) em português, comparando esse ganho ao de substituir o modelo por outro de maior porte da mesma família.

---

## 1. Desenho do experimento

| Dimensão | Especificação |
|---|---|
| **Base de dados** | AdventureWorks OLTP oficial da Microsoft (41 tabelas brutas, 389.706 linhas; 31.465 pedidos entre 30/05/2022 e 29/06/2025), executada em Databricks SQL |
| **Camadas (dbt)** | Bruta (`tcc.staging`, 42 views `stg_*`) · Modelada (`tcc.marts`, 11 tabelas em esquema estrela: 2 fatos, 8 dimensões e 1 ponte) |
| **Contextos (2 × 2)** | **B** (bruta sem doc.) · **BD** (bruta com doc.) · **M** (modelada sem doc.) · **MD** (modelada com doc.) |
| **Modelos (6)** | 3 famílias × (menor, maior): **Gemini** (3.5 Flash-Lite e 3.6 Flash), **Gemma 4** (E4B e 26B-A4B) e **Qwen3.5** (4B e 35B-A3B) |
| **Perguntas** | 24 perguntas de negócio em português (`P01`–`P24`; n = 24), cada uma com SQL-gabarito equivalente nas duas camadas |
| **Execuções** | 30 repetições por combinação de modelo, pergunta e contexto; repetem as mesmas 24 perguntas e, por isso, não são observações independentes entre si |
| **Total de respostas** | 6 × 24 × 4 × 30 = **17.280 respostas** coletadas e avaliadas no Databricks |

| Família | Modelo menor | Modelo maior | Ambiente | Parâmetros de amostragem e raciocínio |
|---|---|---|---|---|
| Gemini (proprietária) | `gemini-3.5-flash-lite` | `gemini-3.6-flash` | API Google AI Studio | `temperature=1.0`, `topP=0.95`, `topK=64`, `thinkingLevel=minimal` |
| Gemma 4 (aberta) | `gemma4:e4b` | `gemma4:26b` | Kaggle (2× T4, Ollama `0.40.11`, `Q4_K_M`) | `temperature=1.0`, `top_p=0.95`, `top_k=64`, `think=false` |
| Qwen3.5 (aberta) | `qwen3.5:4b` | `qwen3.5:35b-a3b` | Kaggle (2× T4, Ollama `0.40.11`, `Q4_K_M`) | `temperature=0.7`, `top_p=0.8`, `top_k=20`, `min_p=0`, `presence_penalty=1.5`, `think=false` |

**Menor e maior:** nas famílias abertas, o critério é o número total de parâmetros (o menor é um SLM e o maior tem porte médio, *mid-size*). No Gemini, cujo número de parâmetros não é divulgado, menor e maior correspondem às categorias Flash-Lite e Flash do fornecedor.

**Métrica principal:** acurácia de execução (EX) — uma resposta acerta quando o SQL gerado executa no Databricks sem erro e retorna o mesmo multiconjunto de linhas do gabarito (ignorando nomes e ordem de colunas, arredondando números a 2 casas decimais "meio para cima" como o `ROUND` do Spark, e cobrando ordem das linhas apenas quando a pergunta pede ordenação).

---

## 2. Estrutura de pastas

```text
tcc-text2sql-llm/
├── README.md                                 # Este guia de reprodução
├── LICENSE                                   # Licença MIT
├── requirements.txt                          # Dependências Python com versões fixas
├── .env.example                              # Nomes das variáveis de ambiente (sem credenciais)
├── .gitignore
├── carga/                                    # Carga oficial do AdventureWorks no Databricks (tcc.raw)
│   ├── carregar_adventureworks_oficial.py
│   ├── transform_csv_oficial_to_delta.py
│   ├── parse_instawdb.py
│   ├── dbx.py
│   ├── esquema_tabelas.json
│   └── SHA256SUMS
├── dbt/                                      # Projeto dbt (camadas staging, intermediate e marts)
│   ├── README.md                             # Instruções e adaptações do projeto dbt para o estudo
│   ├── dbt_project.yml, profiles.yml, packages.yml, package-lock.yml, requirements.txt
│   ├── macros/
│   ├── models/                               # staging (42), intermediate (2), marts (13)
│   └── tests/                                # 5 testes singulares de reconciliação
├── perguntas/                                # Conjunto fixado de perguntas e gabaritos
│   ├── finais_2026-11-04c.json               # 24 perguntas (P01–P24) e gabaritos nas duas camadas
│   ├── finais_2026-11-04c_resultados.json    # Resultados de referência executados no Databricks
│   └── conferencia_finais_2026-11-04c.json   # Conferência 24/24 de equivalência entre camadas
├── harness/                                  # Ferramenta experimental, avaliação e scripts de análise
│   ├── contextos/                            # Os 4 contextos DDL fixados (B, BD, M, MD)
│   ├── config.py, contextos.py, prompt.py, experimento.py
│   ├── gemini.py, rodar_gemini.py, precos.py
│   ├── kaggle_script.py, kaggle_api.py, template_kaggle.py
│   ├── extrair.py, seguranca.py, executor.py, comparar.py, avaliar.py, testes.py
│   ├── resultados.py, tabelas_resultados.py, capitulo4.py, tipos_erro.py
│   ├── tokens_contexto.py, numeros_texto.py, amostra_erros.py
│   └── conferir_databricks.py
├── experimentos/
│   └── rodada_principal/                     # Dados brutos completos (17.280 respostas e avaliações)
│       ├── geracoes_gemini.jsonl             # Respostas Gemini (5.760 respostas)
│       ├── geracoes_abertos.jsonl            # Respostas Gemma 4 e Qwen3.5 (11.520 respostas)
│       └── avaliacoes.jsonl                  # Avaliações das 17.280 respostas no Databricks
└── analise/
    └── completa_30/                          # Tabelas, figuras, JSONs e auditoria de erros reproduzidos
        ├── tabelas/                          # CSVs e Markdown descritivos
        ├── figuras/                          # Figuras 4 e 5
        ├── latex/                            # Tabelas LaTeX das Seções 4 e 5 (Tabelas 7–13)
        ├── conferencia_erros/                # Amostra estratificada e conferência manual (38/40)
        └── *.json
```

---

## 3. Requisitos e configuração do `.env`

### Requisitos de software

- **Para reproduzir todas as tabelas, figuras e números do artigo (Passo 6 — offline, sem custo):**
  - Python **3.10+** (testado em ambiente virtual limpo com Python 3.13);
  - pacotes listados em [`requirements.txt`](requirements.txt):
    ```bash
    python -m venv .venv
    # Windows (PowerShell): .\.venv\Scripts\Activate.ps1
    # Linux / macOS:        source .venv/bin/activate
    pip install -r requirements.txt
    ```
- **Para reconstruir a base e reexecutar a avaliação no Databricks (Passos 1, 2, 3 e 5):**
  - `dbt-databricks==1.10.4` (em [`dbt/requirements.txt`](dbt/requirements.txt));
  - conta no **Databricks** (Free Edition é suficiente) com um SQL Warehouse ativo e catálogo `tcc`.
- **Para reexecutar a coleta das respostas dos modelos (Passo 4 — opcional):**
  - chave da API do **Google AI Studio** (modelos Gemini);
  - conta no **Kaggle** com token da API v1 e cota de GPU `2× NVIDIA T4` (modelos abertos via Ollama).

### Configuração do `.env`

Credenciais **nunca** entram no repositório. Os scripts leem o arquivo `../.env` (um nível acima da raiz do repositório) ou o caminho apontado pela variável de ambiente `TCC_ENV`. Use [`.env.example`](.env.example) como modelo:

| Serviço | Variáveis | Onde é usado |
|---|---|---|
| Databricks | `DATABRICKS_HOST`, `DATABRICKS_TOKEN`, `DATABRICKS_HTTP_PATH` | Carga (`carga/`), contextos (`harness/contextos.py`) e avaliação (`harness/avaliar.py`) |
| dbt | `DBT_HOST` (sem `https://`), `DBT_HTTP_PATH`, `DBT_TOKEN`, `DBT_CATALOG` (`tcc`), `DBT_SCHEMA` (`default`) | `dbt/profiles.yml` |
| Gemini *(opcional)* | `GEMINI_API_KEY_n`, `GEMINI_ROTULO_n`, `GEMINI_ATIVA_n` (`sim`/`nao`) | `harness/rodar_gemini.py` |
| Kaggle *(opcional)* | `KAGGLE_API_TOKEN_1` (ou `KAGGLE_KEY_1`; o usuário do kernel é informado em `--slug`) | `harness/kaggle_api.py` |

---

## 4. Passo a passo de reprodução

Todos os comandos abaixo são executados a partir da **raiz do repositório**. Para reproduzir diretamente as tabelas, figuras e números do artigo a partir dos dados já coletados, **pule diretamente para o Passo 6** (sem custo e sem acesso externo).

### Passo 1 — Carga da base AdventureWorks no Databricks

Baixa o `instawdb.sql` e os 41 CSVs oficiais no commit fixado (`348bbbc25079785f93ea74be3dd0d6369a59358f`, licença MIT), confere o SHA-256 de cada um com [`carga/SHA256SUMS`](carga/SHA256SUMS) (a carga para se algum divergir), envia para o Volume `tcc.raw.arquivos_oficiais` e cria as 41 tabelas Delta em `tcc.raw`:

```bash
python carga/carregar_adventureworks_oficial.py
```

### Passo 2 — Construção das camadas bruta e modelada com dbt

Constrói os schemas `tcc.staging` (42 views), `tcc.intermediate` (2 views) e `tcc.marts` (fatos, dimensões, ponte e agregadas) e executa todos os testes de integridade e reconciliação:

```bash
cd dbt
# Exporte DBT_HOST, DBT_HTTP_PATH, DBT_TOKEN, DBT_CATALOG=tcc e DBT_SCHEMA=default
dbt deps
dbt build --profiles-dir . --target dev
cd ..
```

O projeto dbt foi derivado de [Diegod064/adventureworks-lakehouse-pipeline](https://github.com/Diegod064/adventureworks-lakehouse-pipeline) (commit `e22a9b1`); as adaptações feitas para o estudo estão resumidas em [`dbt/README.md`](dbt/README.md).

### Passo 3 — Geração dos quatro contextos SQL

Gera o `manifest.json` do dbt e extrai os quatro arquivos DDL em `harness/contextos/`:

```bash
cd dbt && dbt parse --profiles-dir . && cd ..
python harness/contextos.py
```

Os quatro arquivos vigentes já estão fixados no repositório com os seguintes hashes SHA-256 (12 primeiros caracteres):

| Sigla | Arquivo | Hash SHA-256 |
|---|---|---|
| **B** | `harness/contextos/bruta_sem_doc.sql` | `aa5b17e782ef` |
| **BD** | `harness/contextos/bruta_com_doc.sql` | `51a516b48905` |
| **M** | `harness/contextos/modelada_sem_doc.sql` | `e5b8444be9cb` |
| **MD** | `harness/contextos/modelada_com_doc.sql` | `31a9f35ceea5` |

### Passo 4 — Execução dos modelos *(opcional)*

> **Atenção:** este passo é **opcional** — as **17.280 respostas brutas** da rodada de 30 execuções já estão salvas em `experimentos/rodada_principal/` (`geracoes_gemini.jsonl` e `geracoes_abertos.jsonl`). Reexecutar do zero consome cota/créditos de API e horas de GPU, além de produzir pequenas variações naturais por amostragem estocástica.

**Custo e tempo estimados para coletar as 17.280 respostas do zero:**
- **Gemini (5.760 chamadas, API Google AI Studio):** cerca de **US$ 31,28** em preço cheio de tabela sem desconto de cache (~US$ 5,85 no 3.5 Flash-Lite e ~US$ 25,44 no 3.6 Flash); ~4 a 5 horas de execução contínua no nível pago (ou vários dias na cota gratuita diária).
- **Modelos abertos (11.520 chamadas, Kaggle 2× NVIDIA T4 com Ollama):** cerca de **16,4 horas de GPU** no total (~3,8 h no Gemma 4 E4B, ~3,5 h no Gemma 4 26B-A4B, ~4,6 h no Qwen3.5 4B e ~4,5 h no Qwen3.5 35B-A3B), gratuito dentro da cota semanal do Kaggle ou ~US$ 15,39 em máquina equivalente em nuvem.

```bash
# 4a) Modelos Gemini — coleta do zero gravando em arquivo novo (--contar mostra pendentes sem chamar a API)
python harness/rodar_gemini.py \
  --modelos gemini-3.5-flash-lite gemini-3.6-flash \
  --perguntas perguntas/finais_2026-11-04c.json --execucoes 30 --parar-na-cota \
  --saida experimentos/reproducao/geracoes_gemini.jsonl

# 4b) Modelos abertos — monta o script do Kaggle do zero e controla envio/download pela API v1
python harness/kaggle_script.py --saida /tmp/kaggle_principal.py \
  --perguntas perguntas/finais_2026-11-04c.json --execucoes 30 \
  --modelos gemma4:e4b gemma4:26b qwen3.5:4b qwen3.5:35b-a3b

python harness/kaggle_api.py push   --slug <usuario>/tcc-principal --script /tmp/kaggle_principal.py --titulo "tcc principal"
python harness/kaggle_api.py status --slug <usuario>/tcc-principal
python harness/kaggle_api.py saida  --slug <usuario>/tcc-principal --pasta /tmp/kaggle_saida

# Junta a saída do Kaggle às respostas do Gemini, na mesma pasta
cp /tmp/kaggle_saida/geracoes.jsonl experimentos/reproducao/geracoes_abertos.jsonl
```

**Retomada de execuções interrompidas:** para o Gemini, basta repetir o comando apontando para o mesmo `--saida` (chaves já gravadas são puladas automaticamente). Para os modelos abertos divididos em sessões de GPU no Kaggle, baixe as saídas parciais e passe `--pular /tmp/kaggle_saida/geracoes.jsonl` ao montar o próximo script com `harness/kaggle_script.py`; copie a saída de cada sessão com um nome próprio (`geracoes_abertos_1.jsonl`, `geracoes_abertos_2.jsonl`...), pois os scripts leem todos os arquivos `geracoes_*.jsonl` da pasta.

### Passo 5 — Avaliação das consultas no Databricks *(opcional — avaliações já salvas)*

As avaliações das 17.280 respostas já estão gravadas em `experimentos/rodada_principal/avaliacoes.jsonl`. Para reavaliar no Databricks (extração de SQL, barreira somente leitura, execução e comparação com o gabarito):

```bash
python harness/avaliar.py --perguntas perguntas/finais_2026-11-04c.json \
  --geracoes "experimentos/rodada_principal/geracoes_*.jsonl" \
  --saida experimentos/reproducao/avaliacoes_rodada_principal.jsonl
```

**Para avaliar e analisar uma coleta nova** (respostas do Passo 4 em `experimentos/reproducao/`), aponte a avaliação para essa pasta e grave a análise em outra, sem tocar nos resultados do artigo. A coleta precisa estar completa (17.280 respostas):

```bash
python harness/avaliar.py --perguntas perguntas/finais_2026-11-04c.json \
  --geracoes "experimentos/reproducao/geracoes_*.jsonl" \
  --saida experimentos/reproducao/avaliacoes.jsonl

python harness/resultados.py --geracoes "experimentos/reproducao/geracoes_*.jsonl" \
  --avaliacoes experimentos/reproducao/avaliacoes.jsonl --saida analise/reproducao
python harness/tabelas_resultados.py --pasta analise/reproducao

# Os demais scripts leem as pastas destas variáveis
# (PowerShell: $env:TCC_RODADA="experimentos/reproducao"; $env:TCC_ANALISE="analise/reproducao")
export TCC_RODADA=experimentos/reproducao TCC_ANALISE=analise/reproducao
python harness/capitulo4.py
python harness/tokens_contexto.py
python harness/numeros_texto.py
unset TCC_RODADA TCC_ANALISE             # volta às pastas da rodada do artigo
```

Para auditar os resultados no Databricks em modo somente leitura (base, 24 gabaritos e reexecução de amostra estratificada):

```bash
python harness/conferir_databricks.py --por-celula 4
```

### Passo 6 — Geração das tabelas, figuras e números do artigo *(offline, sem custo)*

A partir dos arquivos em `experimentos/rodada_principal/`, execute os scripts abaixo nesta ordem (tempo total inferior a 30 segundos):

```bash
# Testes unitários offline (extrator, barreira de segurança e comparador)
python harness/testes.py

# Tabelas, figuras e números do artigo
python harness/resultados.py             # CSVs/MD descritivos e Figura 4 (barras_acuracia.png)
python harness/tabelas_resultados.py     # Tabelas 7, 8 e 9 em LaTeX
python harness/capitulo4.py              # Tabelas 10, 11, 12, 13, Figura 5 e capitulo4_numeros.json
python harness/tokens_contexto.py        # Tokens do prompt por contexto (Tabela 3)
python harness/numeros_texto.py          # Números citados no texto (Seções 3.5 e 4)
```

---

## 5. Mapeamento: Artigo → Script → Arquivo de saída

Numeração conferida na versão final do artigo (dezembro de 2026). Todo número apresentado no texto e nas tabelas sai diretamente dos scripts listados abaixo:

| Elemento no artigo | Script | Arquivo de saída em `analise/completa_30/` |
|---|---|---|
| **Tabela 3** — Camadas e tokens do prompt | `harness/tokens_contexto.py` | `tokens_contexto.json` |
| **Tabela 7** — Taxa de acerto por pergunta na camada bruta | `harness/tabelas_resultados.py` | `latex/tab_pergunta_bruta.tex` |
| **Tabela 8** — Taxa de acerto por pergunta na camada modelada | `harness/tabelas_resultados.py` | `latex/tab_pergunta_modelada.tex` |
| **Tabela 9** — Resumo da acurácia média (DP) por modelo e contexto | `harness/tabelas_resultados.py` | `latex/tab_resumo_acuracia.tex` |
| **Figura 4** — Barras de acurácia com desvio padrão | `harness/resultados.py` | `figuras/barras_acuracia.png` |
| **Tabela 10** — Taxa média por característica das perguntas e modelo | `harness/capitulo4.py` | `latex/tab_caracteristicas.tex` |
| **Tabela 11** — Tipos de erro por configuração de contexto | `harness/capitulo4.py` | `latex/tab_erros.tex` |
| **Figura 5** — Distribuição de tipos de resposta por modelo e contexto | `harness/capitulo4.py` | `figuras/tipos_erro.png` e `figuras/tipos_erro.pdf` |
| **Tabela 12** — Tempo de resposta (mediana) e custo estimado | `harness/capitulo4.py` | `latex/tab_tempo_custo.tex` |
| **Tabela 13** — Comparação dentro de cada família (QP4 e QP5) | `harness/capitulo4.py` | `latex/tab_familias.tex` |
| **Tabela 14 (Apêndice A)** — Perguntas do experimento (`P01`–`P24`) | *(conjunto fixado)* | `perguntas/finais_2026-11-04c.json` |
| **Apêndice B** — *Prompt* único enviado aos modelos | *(código fixado)* | `harness/prompt.py` |
| **Texto (Seções 4 e 5, Resumo, Abstract, Conclusão)** — médias, desvios, diferenças, extremos do Flash (`75/2.880 > 60 s`) | `harness/capitulo4.py` | `capitulo4_numeros.json` |
| **Texto (Seções 3.5 e 4)** — % de tipos de erro por modelo, `1.017` erros com `STRFTIME`, `9` respostas no limite de 4.096 tokens, mediana de tokens de saída (`175` no Qwen3.5 4B), erros da P17 nos dois Gemini (`49` de `50` com uma linha por loja), reaproveitamento de prompt no Ollama | `harness/numeros_texto.py` | `numeros_texto.json` |
| **Texto (Seções 3.1 e 3.2)** — `31.465` pedidos, período `30/05/2022` a `29/06/2025`, conferência dos 24 gabaritos e reavaliação amostral | `harness/conferir_databricks.py` | `conferencia_databricks.json` |
| **Texto (Seção 4.3 e nota da Tabela 11)** — auditoria manual de `40` erros (`38/40` concordâncias) | `harness/amostra_erros.py` | `conferencia_erros/` (`amostra_erros_40.json`, `conferencia_manual_40.md`) |

*(As Tabelas 1, 2, 4, 5 e 6 do artigo — trabalhos relacionados, variáveis, modelos avaliados, métricas e questões de pesquisa — são tabelas conceituais redigidas diretamente no texto e não dependem de script gerador.)*

---

## 6. Como verificar que a reprodução bateu

Depois de executar os scripts do Passo 6 em um ambiente virtual limpo:

1. **`python harness/testes.py`** deve imprimir `ok` e sair com código `0` (39 casos da barreira de segurança, 7 casos de borda + 3.000 testes aleatórios do comparador e 4 casos do extrator).
2. **`git status` e `git diff -- analise/completa_30/`** não devem apontar nenhuma diferença nos arquivos `.tex`, `.json`, `.csv` e `.md` gerados em `analise/completa_30/` (reprodução idêntica byte a byte).
3. As figuras PNG e PDF podem variar em metadados binários conforme a versão do Matplotlib/sistema operacional, mas devem preservar exatamente os mesmos valores plotados, eixos e layout.
4. Os hashes SHA-256 dos quatro contextos em `harness/contextos/` devem coincidir com a tabela do Passo 3.

---

## 7. Limitações conhecidas

- **Possíveis falsos positivos da acurácia de execução (EX):** a métrica EX verifica equivalência de resultados sobre a instância atual do AdventureWorks, não equivalência semântica universal da consulta SQL; consultas com lógica distinta podem coincidir acidentalmente no resultado para um recorte específico.
- **Latência de cauda longa no Gemini 3.6 Flash:** 75 das 2.880 respostas do Gemini 3.6 Flash ultrapassaram 60 segundos devido à variabilidade da API; por isso a Tabela 12 reporta a **mediana** (e não a média) do tempo de resposta.
- **Quantização e reaproveitamento de prompt nos modelos abertos:** os modelos Gemma 4 e Qwen3.5 foram executados com pesos quantizados em 4 bits (`Q4_K_M`) no Ollama (2× NVIDIA T4) para viabilizar execução em GPU acessível; além disso, o Ollama reaproveita automaticamente o prefixo do prompt em chamadas sequenciais do mesmo contexto, reduzindo o tempo de leitura — razão pela qual os custos estimados dos modelos proprietários (API sem desconto de cache) e abertos (hora de máquina equivalente) não são comparáveis diretamente entre si.
- **Base pública no pré-treinamento:** o AdventureWorks é uma base pública amplamente conhecida, de modo que não se pode descartar que os modelos a tenham visto durante o treinamento.

---

## 8. Fontes e licença

- **Licença deste repositório:** [MIT](LICENSE) (© 2026 Diego Diniz da Cruz Gomes).
- **Base AdventureWorks (OLTP oficial da Microsoft):** repositório [microsoft/sql-server-samples](https://github.com/microsoft/sql-server-samples), pasta `samples/databases/adventure-works/oltp-install-script`, commit fixado `348bbbc25079785f93ea74be3dd0d6369a59358f`, licença **MIT**. Os 41 CSVs não são redistribuídos diretamente aqui: `carga/carregar_adventureworks_oficial.py` faz o download nesse commit e valida os checksums em [`carga/SHA256SUMS`](carga/SHA256SUMS).
- **Projeto dbt de origem:** [Diegod064/adventureworks-lakehouse-pipeline](https://github.com/Diegod064/adventureworks-lakehouse-pipeline) (commit `e22a9b1`), com adaptações resumidas em [`dbt/README.md`](dbt/README.md).
- **Modelos avaliados (versões e *digests*):** os modelos Gemini registram `modelo_servido` em `experimentos/rodada_principal/geracoes_gemini.jsonl`; os modelos abertos executados no Ollama `0.40.11` (`Q4_K_M`) possuem *digests* registrados em `experimentos/rodada_principal/geracoes_abertos.jsonl`:
  - `gemma4:e4b` (`dc35e8d9`) · `gemma4:26b` (`001e5daf`) · `qwen3.5:4b` (`d8b0f5e9`) · `qwen3.5:35b-a3b` (`72aac7c2`).
