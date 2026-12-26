# Projeto dbt — AdventureWorks (TCC)

Projeto dbt responsável por construir, no catálogo `tcc` do Databricks (Unity Catalog), as camadas analíticas utilizadas no experimento de geração de SQL com modelos de linguagem:

- **`tcc.staging` (camada bruta):** 42 views espelhando o esquema transacional normalizado do AdventureWorks.
- **`tcc.intermediate`:** transformações intermediárias de apoio (`int_person`, `int_sales_orders`).
- **`tcc.marts` (camada modelada):** esquema estrela dimensional composto por 2 tabelas fato (`fct_sales_orders`, `fct_sales_order_lines`), 8 dimensões (`dim_*`), 1 tabela ponte (`bdg_sales_reason`) e 2 agregadas (`agg_*`, não expostas nos contextos do experimento).

> **Origem:** derivado de [Diegod064/adventureworks-lakehouse-pipeline](https://github.com/Diegod064/adventureworks-lakehouse-pipeline) (commit `e22a9b1`).

## Adaptações feitas para o estudo

- **Configuração:** fontes parametrizadas para o catálogo `tcc` (AdventureWorks oficial da Microsoft) e `+persist_docs` habilitado para publicar descrições no catálogo.
- **Fidelidade dos dados:** corrigido o cálculo de `net_amount` (`order_qty * unit_price * (1 - unit_price_discount)`) e a tipagem decimal (`double`) em colunas monetárias.
- **Documentação e valores categóricos:** adicionados 26 testes `accepted_values` (17 em `staging`, 9 em `marts`), corrigidas descrições booleanas/valores reais, alinhadas 37 referências de chaves estrangeiras na camada bruta e explicitada a granularidade (`Grain`) de cada modelo.
- **Modelagem dimensional:** rateio proporcional de frete e imposto no grão de item (`fct_sales_order_lines`), inclusão da fato por pedido (`fct_sales_orders`), achatamento de dimensões para esquema estrela, decodificação de campos categóricos (`sales_channel`, `payment_type`) e 5 testes singulares de reconciliação em `tests/`.

## Requisitos

- Python 3.10+
- `dbt-databricks==1.10.4` (ver [`requirements.txt`](requirements.txt))
- Tabelas brutas carregadas em `tcc.raw` (ver `carga/carregar_adventureworks_oficial.py`)

## Variáveis de ambiente

O arquivo [`profiles.yml`](profiles.yml) lê as credenciais do Databricks a partir das variáveis de ambiente abaixo (use `.env.example` na raiz do repositório como modelo; `DBT_HOST` deve ser informado **sem** o prefixo `https://`):

```bash
DBT_HOST=
DBT_HTTP_PATH=
DBT_TOKEN=
DBT_CATALOG=tcc
DBT_SCHEMA=default
```

## Como executar localmente

A partir da pasta `dbt/`:

```bash
cd dbt

# 1. Instalar dependências do dbt (dbt_utils e codegen)
dbt deps

# 2. Testar conexão com o SQL Warehouse do Databricks
dbt debug --profiles-dir .

# 3. Construir modelos e executar todos os testes de integridade e reconciliação
dbt build --profiles-dir . --target dev

# 4. Gerar o manifest.json usado por harness/contextos.py
dbt parse --profiles-dir .
```

## Estrutura da pasta

```text
dbt/
├── README.md
├── dbt_project.yml       # Configuração do projeto e persist_docs
├── profiles.yml          # Perfil de conexão com Databricks via env_var
├── packages.yml          # Pacotes dbt (dbt_utils, codegen)
├── package-lock.yml
├── requirements.txt      # dbt-databricks==1.10.4
├── macros/
│   └── generate_schema_name.sql
├── models/
│   ├── staging/          # 42 views (camada bruta)
│   ├── intermediate/     # 2 modelos intermediários
│   └── marts/            # Fatos, dimensões, ponte e agregadas
└── tests/                # 5 testes singulares de reconciliação
```
