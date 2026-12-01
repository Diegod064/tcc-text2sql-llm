"""Classificação automática do tipo de erro de uma resposta avaliada no Databricks.

Categorias:
- Acerto: executou e coincidiu com o resultado do gabarito.
- Resultado diferente: executou sem erro, mas devolveu resultado divergente do gabarito.
- Erro de esquema: tabela, visão ou coluna inexistente, ou referência ambígua.
- Erro de dialeto: função ou sintaxe pertencente a outro dialeto SQL (ex.: SQLite, T-SQL, MySQL).
- Erro de lógica: consulta em dialeto e esquema válidos que falha na execução (agregação inválida,
  tipo de dado, divisão por zero, subconsulta correlacionada não suportada, tempo esgotado etc.).
- SQL ausente ou malformado: resposta sem SQL, bloqueada pela barreira ou sintaxe quebrada sem
  marca de outro dialeto.
"""
import re

TIPOS = [
    "Acerto",
    "Resultado diferente",
    "Erro de esquema",
    "Erro de dialeto",
    "Erro de lógica",
    "SQL ausente ou malformado",
]

# Argumentos de DATEPART/DATEADD (T-SQL) que, sem qualificador, aparecem como coluna não encontrada
PARTES_DATA = {
    "dayofweek", "weekday", "dw", "year", "yy", "yyyy", "month", "mm", "m",
    "quarter", "qq", "q", "day", "dd", "d", "week", "wk", "ww", "hour", "hh",
    "minute", "mi", "second", "ss",
}

# Padrões sintáticos típicos de outros dialetos (T-SQL, PostgreSQL, SQLite, MySQL, Oracle)
OUTRO_DIALETO = re.compile(
    r"\bTOP\s+\d|\bILIKE\b|::\s*\w|\bISNULL\s*\(|\bGETDATE\s*\(|\bDATEPART\s*\(|\bDATEADD\s*\(|\bDATEDIFF\s*\(\s*(day|month|year)\b"
    r'|\bAS\s+"[^"]+"'
    r"|\bSTRFTIME\s*\(|\bJULIANDAY\s*\(|\bIFNULL\s*\(|\bAUTO_INCREMENT\b|\bLIMIT\s+\d+\s*,\s*\d+|\[\w+\]|\bNVL\s*\(|\bCONVERT\s*\(",
    re.I,
)


def sql_sem_comentario(sql: str | None) -> str:
    """Remove comentários de linha (`-- ...`) antes da busca por marcas de outro dialeto."""
    return re.sub(r"--[^\n]*", "", sql or "")


def tipo(avaliacao: dict) -> str:
    """Classifica um registro de `avaliacoes.jsonl` em uma das seis categorias de resultado."""
    if avaliacao.get("acerto"):
        return "Acerto"
    erro = avaliacao.get("erro")
    if not erro:
        return "Resultado diferente"
    erro_txt = str(erro)
    sql = avaliacao.get("sql") or ""
    if erro_txt.startswith("sem SQL") or erro_txt.startswith("bloqueado"):
        return "SQL ausente ou malformado"
    if "UNRESOLVED_COLUMN" in erro_txt:
        match = re.search(r"name `([^`]+)`(?:\.`([^`]+)`)?", erro_txt)
        if match and not match.group(2) and match.group(1).lower() in PARTES_DATA:
            return "Erro de dialeto"
        return "Erro de esquema"
    if re.search(
        r"TABLE_OR_VIEW_NOT_FOUND|AMBIGUOUS|INVALID_IDENTIFIER|INVALID_EXTRACT_BASE_FIELD_TYPE|FIELD_NOT_FOUND",
        erro_txt,
    ):
        return "Erro de esquema"
    if "UNRESOLVED_ROUTINE" in erro_txt:
        match = re.search(r"routine `([^`]+)`", erro_txt)
        if match and re.search(r"(?:FROM|JOIN)\s+[\w.]+\s+(?:AS\s+)?" + re.escape(match.group(1)) + r"\b", sql, re.I):
            return "SQL ausente ou malformado"
        return "Erro de dialeto"
    if "UNSUPPORTED_DATATYPE" in erro_txt:
        return "Erro de dialeto"
    if "PARSE_SYNTAX" in erro_txt:
        return "Erro de dialeto" if OUTRO_DIALETO.search(sql_sem_comentario(sql)) else "SQL ausente ou malformado"
    return "Erro de lógica"
