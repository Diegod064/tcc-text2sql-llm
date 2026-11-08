"""Extrai a consulta SQL da resposta textual do modelo.

Ordem de prioridade:
1. Último bloco Markdown marcado como ```sql```;
2. Último bloco Markdown ``` sem linguagem ou com outra marcação;
3. Texto inteiro, se começar com SELECT ou WITH.

Quando não há SQL identificável, retorna (None, motivo) e a resposta conta como erro.
Se o bloco começar com uma linha solta contendo apenas "sql", ela é removida e o motivo
recebe o sufixo LINHA_SQL_SOLTA para contabilização posterior.
"""
import re

LINHA_SQL_SOLTA = " + linha sql solta removida"


def _sem_linha_sql(sql: str, metodo_extracao: str) -> tuple[str, str]:
    linhas = sql.split("\n")
    if linhas and linhas[0].strip().lower() == "sql" and len(linhas) > 1:
        return "\n".join(linhas[1:]).strip().rstrip(";").strip(), metodo_extracao + LINHA_SQL_SOLTA
    return sql, metodo_extracao


def extrair(texto: str) -> tuple[str | None, str]:
    if not texto:
        return None, "resposta vazia"
    # Remove eventuais blocos explícitos de raciocínio antes de procurar o SQL
    texto = re.sub(r"(?s)<think>.*?</think>", "", texto)
    if not texto.strip():
        return None, "resposta vazia"
    blocos = re.findall(r"```sql\s*\n?(.*?)```", texto, re.S | re.I)
    if blocos:
        return _sem_linha_sql(blocos[-1].strip().rstrip(";").strip(), "bloco sql")
    blocos = re.findall(r"```[a-zA-Z]*\s*\n?(.*?)```", texto, re.S)
    if blocos:
        return _sem_linha_sql(blocos[-1].strip().rstrip(";").strip(), "bloco sem linguagem")
    texto_limpo = texto.strip()
    if re.match(r"(?is)^(select|with)\b", texto_limpo):
        return texto_limpo.rstrip(";").strip(), "texto puro"
    return None, "sem SQL"
