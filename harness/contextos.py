"""Gera os quatro contextos SQL do experimento a partir do projeto dbt e do Databricks.

Camadas:
- bruta (`tcc.staging`): 42 views `stg_*` espelhando o banco transacional;
- modelada (`tcc.marts`): esquema estrela de vendas (2 fatos, 8 dimensões e 1 tabela ponte,
  excluindo tabelas agregadas `agg_*`).

Documentação:
- sem documentação (`sem`): apenas declarações DDL (`CREATE TABLE ...`);
- com documentação (`com`): DDL acrescido das descrições dos `.yml` do dbt (`COMMENT` de tabela
  e de coluna) e dos valores possíveis das colunas categóricas extraídos dos testes `accepted_values`.

Os tipos das colunas vêm do `information_schema` do catálogo `tcc` no Databricks (na ordem real
das colunas), e as descrições vêm de `dbt/target/manifest.json` (`dbt parse`).

Uso:
    python harness/contextos.py [--catalogo tcc] [--saida harness/contextos]
                                [--schema-bruta staging] [--schema-modelada marts]
"""
import argparse
import json
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "carga"))
import dbx  # noqa: E402

CAMADAS = {"bruta": "staging", "modelada": "marts"}


def esc(texto: str) -> str:
    """Compacta espaços e escapa aspas simples para uso em cláusulas COMMENT do SQL."""
    return " ".join((texto or "").split()).replace("'", "''")


def gerar(catalogo: str, saida: Path, camadas: dict = CAMADAS) -> dict:
    """Gera os quatro arquivos .sql de contexto e devolve resumo de contagem por arquivo."""
    manifest = json.loads((RAIZ / "dbt" / "target" / "manifest.json").read_text(encoding="utf-8"))
    modelos = {no["name"]: no for no in manifest["nodes"].values() if no["resource_type"] == "model"}
    valores_aceitos = {}  # (modelo, coluna) -> lista de valores do teste accepted_values
    for no in manifest["nodes"].values():
        meta_teste = no.get("test_metadata") or {}
        if no["resource_type"] == "test" and meta_teste.get("name") == "accepted_values":
            alvo = no.get("attached_node", "").split(".")[-1]
            coluna = meta_teste.get("kwargs", {}).get("column_name")
            valores_aceitos[(alvo, coluna)] = meta_teste.get("kwargs", {}).get("values", [])
    saida.mkdir(parents=True, exist_ok=True)
    resumo = {}
    for camada, schema in camadas.items():
        linhas = dbx.sql(f"select table_name, column_name, full_data_type, ordinal_position "
                         f"from {catalogo}.information_schema.columns where table_schema = '{schema}' "
                         f"order by table_name, ordinal_position")
        tabelas = {}
        for tabela, coluna, tipo, _ in linhas:
            if camada == "modelada" and tabela.startswith("agg_"):
                continue
            tabelas.setdefault(tabela, []).append((coluna, tipo.upper()))
        for doc in ("sem", "com"):
            partes = []
            for tabela in sorted(tabelas):
                modelo_dbt = modelos.get(tabela, {})
                cols = []
                for coluna, tipo in tabelas[tabela]:
                    descricao = modelo_dbt.get("columns", {}).get(coluna, {}).get("description", "")
                    if (tabela, coluna) in valores_aceitos:
                        descricao = (descricao + " " if descricao else "") + "Valores possíveis: " + ", ".join(map(str, valores_aceitos[(tabela, coluna)])) + "."
                    cols.append(f"  {coluna} {tipo}" + (f" COMMENT '{esc(descricao)}'" if doc == "com" and descricao else ""))
                ddl = f"CREATE TABLE {catalogo}.{schema}.{tabela} (\n" + ",\n".join(cols) + "\n)"
                if doc == "com" and modelo_dbt.get("description"):
                    ddl += f"\nCOMMENT '{esc(modelo_dbt['description'])}'"
                partes.append(ddl + ";")
            texto = "\n\n".join(partes) + "\n"
            arq = saida / f"{camada}_{doc}_doc.sql"
            arq.write_text(texto, encoding="utf-8", newline="\n")
            sem_desc = sum(1 for tabela in tabelas for coluna, _ in tabelas[tabela]
                           if not modelos.get(tabela, {}).get("columns", {}).get(coluna, {}).get("description"))
            resumo[arq.stem] = {"tabelas": len(tabelas), "colunas": sum(len(v) for v in tabelas.values()),
                                "colunas_sem_descricao": sem_desc, "caracteres": len(texto)}
    return resumo


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--catalogo", default="tcc")
    ap.add_argument("--saida", default=str(RAIZ / "harness" / "contextos"))
    ap.add_argument("--schema-bruta", default=CAMADAS["bruta"])
    ap.add_argument("--schema-modelada", default=CAMADAS["modelada"])
    args = ap.parse_args()
    camadas = {"bruta": args.schema_bruta, "modelada": args.schema_modelada}
    print(json.dumps(gerar(args.catalogo, Path(args.saida), camadas), indent=1, ensure_ascii=False))
