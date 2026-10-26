"""Extrai do `instawdb.sql` oficial (Microsoft) a definição das tabelas e opções do BULK INSERT.

Gera `esquema_tabelas.json` contendo, para cada tabela usada pelo projeto dbt, o nome do CSV de
origem, os separadores de campo e linha, a codificação e a lista de colunas com seus tipos no
SQL Server.
"""
import json
import re
import sys


def normalize_name(name: str) -> str:
    """Normaliza nomes de tabelas para snake_case, compatível com o notebook de carga."""
    name = re.sub(r"(?<!^)(?=[A-Z])", "_", name)
    name = re.sub(r"[^a-zA-Z0-9_]", "_", name)
    return re.sub(r"_+", "_", name).strip("_").lower()


def main():
    with open(sys.argv[1], encoding="utf-8-sig") as arquivo:
        sql = arquivo.read()
    fontes = set(sys.argv[3].split(","))

    tabelas = {}
    for match in re.finditer(r"CREATE TABLE \[(\w+)\]\.\[(\w+)\]\s*\((.*?)\)\s*ON \[PRIMARY\]", sql, re.S):
        schema, tabela, corpo = match.groups()
        colunas = []
        for linha in corpo.split("\n"):
            col_match = re.match(r"\s*\[(\w+)\]\s+(.+?)\s*,?\s*$", linha)
            if not col_match:
                continue
            nome, resto = col_match.groups()
            if resto.upper().startswith("AS "):
                # Coluna calculada no SQL Server (o CSV oficial já traz o valor materializado)
                colunas.append({"nome": nome, "tipo_sqlserver": None, "calculada": resto[3:].strip().rstrip(",")})
                continue
            tipo = re.match(r"(\[?[\w\.\]]+\]?(?:\s*\([^)]*\))?)", resto).group(1).replace("[", "").replace("]", "")
            tipo = re.sub(r"^dbo\.", "", tipo)
            colunas.append({"nome": nome, "tipo_sqlserver": tipo})
        tabelas[(schema, tabela)] = colunas

    saida = {}
    padrao_bulk = r"BULK INSERT \[(\w+)\]\.\[(\w+)\] FROM '\$\(SqlSamplesSourceDataPath\)([\w\.]+)'\s*WITH \((.*?)\);"
    for match in re.finditer(padrao_bulk, sql, re.S):
        schema, tabela, arquivo_csv, opcoes_brutas = match.groups()
        chave = "raw_db_" + normalize_name(f"{schema}-{tabela}")
        if chave not in fontes:
            continue
        opcoes = dict(re.findall(r"(\w+)\s*=\s*'([^']*)'", opcoes_brutas))
        saida[chave] = {
            "schema_origem": schema,
            "tabela_origem": tabela,
            "arquivo": arquivo_csv,
            "codepage": opcoes.get("CODEPAGE"),
            "datafiletype": opcoes.get("DATAFILETYPE"),
            "separador_campo": opcoes.get("FIELDTERMINATOR"),
            "separador_linha": opcoes.get("ROWTERMINATOR"),
            "colunas": tabelas[(schema, tabela)],
        }

    faltantes = sorted(fontes - set(saida))
    with open(sys.argv[2], "w", encoding="utf-8") as destino:
        json.dump({"tabelas": saida}, destino, ensure_ascii=False, indent=1)
    print(len(saida), "tabelas; faltam:", faltantes)


if __name__ == "__main__":
    main()
