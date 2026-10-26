# Databricks notebook source
# MAGIC %md
# MAGIC # Creating delta tables — AdventureWorks oficial (TCC)
# MAGIC
# MAGIC Adaptação do notebook `transform_raw_to_delta` do repositório adventureworks-lakehouse-pipeline
# MAGIC (`meltano/databricks_notebooks/`, commit e22a9b1), que continua igual e não é usado aqui.
# MAGIC Diferenças: a origem são os CSVs oficiais da Microsoft no Volume `tcc.raw.arquivos_oficiais`
# MAGIC (não os Parquet do Meltano); como esses CSVs não têm cabeçalho e usam separadores próprios,
# MAGIC nomes, tipos e separadores vêm de `esquema_tabelas.json`, extraído do `instawdb.sql` oficial.
# MAGIC Licença e checksums: `LICENSE.txt` e `SHA256SUMS` na mesma pasta do Volume.

# COMMAND ----------

# Célula 1: Configuração de Variáveis e Funções Globais

import json
import re
from pyspark.sql.functions import current_timestamp
from pyspark.sql.types import StructType, StructField, StringType

dbutils.widgets.text("catalog", "tcc")
dbutils.widgets.text("schema", "raw")
dbutils.widgets.text("volume", "arquivos_oficiais")
dbutils.widgets.text("pasta", "adventureworks_oltp")

DATABRICKS_CATALOG = dbutils.widgets.get("catalog")
DATABRICKS_SCHEMA = dbutils.widgets.get("schema")
DATABRICKS_VOLUME_NAME = dbutils.widgets.get("volume")
PASTA = dbutils.widgets.get("pasta")

BASE_PATH = f"/Volumes/{DATABRICKS_CATALOG}/{DATABRICKS_SCHEMA}/{DATABRICKS_VOLUME_NAME}/{PASTA}"
CSV_PATH = f"{BASE_PATH}/csv"
with open(f"{BASE_PATH}/esquema_tabelas.json", encoding="utf-8") as f:
    ESQUEMA = json.load(f)
FONTE = ESQUEMA["fonte"]
print(f"Origem: {CSV_PATH} ({len(ESQUEMA['tabelas'])} tabelas)")

def clean_sql_identifier(name: str) -> str:
    """Mesma função do notebook original: troca caracteres inválidos por underscore."""
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '_', name)
    cleaned = re.sub(r'__+', '_', cleaned)
    return cleaned.strip('_')

# Tipos do SQL Server (instawdb.sql) -> Spark SQL
TIPOS = {
    "int": "int", "smallint": "smallint", "tinyint": "smallint", "bigint": "bigint",
    "datetime": "timestamp", "date": "date", "time": "string",
    "money": "decimal(19,4)", "smallmoney": "decimal(10,4)",
    "Flag": "boolean", "NameStyle": "boolean", "bit": "boolean",
}
TIPOS_CALCULADAS = {  # colunas calculadas no SQL Server; o CSV oficial já traz o valor
    "AccountNumber": "string", "OrganizationLevel": "smallint", "LineTotal": "decimal(38,6)",
    "StockedQty": "decimal(9,2)", "TotalDue": "decimal(19,4)", "SalesOrderNumber": "string",
}
SEP_CAMPO = {"\\t": "\t"}
SEP_LINHA = {"0x0a": "\n", "\\n": "\n", "&|\\n": "&|\n"}

def tipo_spark(col: dict) -> str:
    if col.get("calculada"):
        return TIPOS_CALCULADAS.get(col["nome"], "string")
    t = col["tipo_sqlserver"]
    base = t.split("(")[0].strip()
    if base in ("decimal", "numeric"):
        return "decimal" + t[t.index("("):].replace(" ", "")
    return TIPOS.get(base, "string")

# COMMAND ----------

# Célula 2: Função de Processamento (um CSV oficial -> uma tabela Delta)

def process_csv_to_delta(spark_session, nome_tabela: str, spec: dict, target_catalog: str, target_schema: str):
    target_table_name = f"{target_catalog}.{target_schema}.`{nome_tabela}`"
    arquivo = f"{CSV_PATH}/{spec['arquivo']}"
    print(f"Iniciando '{spec['schema_origem']}.{spec['tabela_origem']}' de '{arquivo}' -> {target_table_name}")

    with open(arquivo, encoding="utf-8-sig") as f:
        texto = f.read()
    sep_c = SEP_CAMPO.get(spec["separador_campo"], spec["separador_campo"])
    sep_l = SEP_LINHA[spec["separador_linha"]]
    linhas = [l.split(sep_c) for l in texto.split(sep_l) if l != ""]

    colunas = spec["colunas"]
    nomes = [c["nome"] for c in colunas]
    ruins = [i for i, l in enumerate(linhas) if len(l) != len(nomes)]
    if ruins:
        raise ValueError(f"{arquivo}: {len(ruins)} linhas com número de campos diferente de {len(nomes)}")

    linhas = [[v if v != "" else None for v in l] for l in linhas]
    schema_txt = StructType([StructField(n, StringType(), True) for n in nomes])
    df = spark_session.createDataFrame(linhas, schema_txt)

    exprs = []
    for c in colunas:
        tipo = tipo_spark(c)
        alvo = clean_sql_identifier(c["nome"])
        if tipo == "boolean":
            exprs.append(f"CASE `{c['nome']}` WHEN '1' THEN true WHEN '0' THEN false END AS `{alvo}`")
        else:
            exprs.append(f"CAST(`{c['nome']}` AS {tipo}) AS `{alvo}`")
    df_final = df.selectExpr(*exprs).withColumn("_ingest_timestamp", current_timestamp())

    df_final.write.format("delta").mode("overwrite").option("overwriteSchema", "true").saveAsTable(target_table_name)

    comentario = (f"AdventureWorks OLTP oficial ({FONTE['repositorio']}, commit {FONTE['commit']}, licença {FONTE['licenca']}); "
                  f"origem {spec['schema_origem']}.{spec['tabela_origem']}, arquivo {spec['arquivo']}. Carga do TCC.")
    spark_session.sql(f"COMMENT ON TABLE {target_table_name} IS '{comentario.replace(chr(39), '')}'")

    n = spark_session.table(target_table_name).count()
    print(f"  {n} linhas gravadas (CSV: {len(linhas)})")
    if n != len(linhas):
        raise ValueError(f"{target_table_name}: {n} linhas na tabela, {len(linhas)} no CSV")
    return {"tabela": nome_tabela, "origem": f"{spec['schema_origem']}.{spec['tabela_origem']}",
            "arquivo": spec["arquivo"], "linhas": n, "colunas": len(nomes)}

# COMMAND ----------

# Célula 3: Processar todas as tabelas

resultado = []
for nome_tabela, spec in sorted(ESQUEMA["tabelas"].items()):
    resultado.append(process_csv_to_delta(spark, nome_tabela, spec, DATABRICKS_CATALOG, DATABRICKS_SCHEMA))

print(f"\n{len(resultado)} tabelas, {sum(r['linhas'] for r in resultado)} linhas")
dbutils.notebook.exit(json.dumps(resultado))
