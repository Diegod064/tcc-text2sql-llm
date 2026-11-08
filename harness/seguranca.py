"""Barreira de segurança aplicada antes de executar SQL gerado por modelo no Databricks.

Permite apenas uma única instrução de leitura (SELECT ou WITH). Qualquer instrução DDL, DML,
múltiplas instruções, chamada a função com efeito externo ou leitura direta por caminho de arquivo
é bloqueada antes da execução e contabilizada como erro.

A consulta passa por um analisador léxico simples compatível com Spark SQL, reconhecendo strings
com escape por barra invertida ('...', "..."), strings cruas (r'...'), identificadores entre
crases e comentários de linha (--) e de bloco (/* */, incluindo aninhamento). Assim, separadores
ou palavras-chave dentro de literais ou comentários não burlam a verificação. Como camada adicional
de proteção, a credencial configurada no Databricks deve possuir apenas permissão de leitura.
"""
import re

PROIBIDAS = (r"\b(insert|update|delete|merge|drop|create|alter|truncate|grant|revoke|copy|optimize|vacuum|"
             r"refresh|msck|use|set|call|restore|undrop|analyze|cache|uncache|load|reset|deny|declare)\b")
OUTRAS = [r"\bcomment\s+on\b", r"\bexecute\s+immediate\b", r"\bidentifier\s*\("]
# Funções com leitura de arquivos, chamadas externas ou execução de código
FUNCOES = (r"ai_\w+|read_\w+|http_request|java_method|try_reflect|reflect|secret|try_secret|python_udf|python_exec|"
           r"vector_search|remote_query|cloud_files_state|list_secrets|url_decode_and_fetch")
FUNCOES_PROIBIDAS = rf"\b({FUNCOES})\s*\("


class SQLInvalido(Exception):
    pass


def _lexico(sql: str):
    """Retorna (texto_limpo, identificadores_entre_crases, ponto_e_virgula_extras).

    No texto limpo, literais de string viram '', comentários viram espaço e identificadores
    entre crases viram um marcador temporário (\x00) posteriormente substituído por 'x'.
    """
    saida, crases = [], []
    indice, tamanho = 0, len(sql)
    while indice < tamanho:
        caractere = sql[indice]
        if caractere in "rR" and indice + 1 < tamanho and sql[indice + 1] in "'\"" and (indice == 0 or not (sql[indice - 1].isalnum() or sql[indice - 1] == "_")):
            aspas = sql[indice + 1]
            fim = sql.find(aspas, indice + 2)  # string crua (sem escape)
            if fim < 0:
                raise SQLInvalido("string não fechada")
            saida.append("''"); indice = fim + 1; continue
        if caractere in "'\"":
            fim = indice + 1
            while fim < tamanho and sql[fim] != caractere:
                fim += 2 if sql[fim] == "\\" else 1
            if fim >= tamanho:
                raise SQLInvalido("string não fechada")
            saida.append("''"); indice = fim + 1; continue
        if caractere == "`":
            fim, nome = indice + 1, []
            while True:
                if fim >= tamanho:
                    raise SQLInvalido("identificador não fechado")
                if sql[fim] == "`":
                    if fim + 1 < tamanho and sql[fim + 1] == "`":
                        nome.append("`"); fim += 2; continue
                    break
                nome.append(sql[fim]); fim += 1
            limpo_ate_aqui = "".join(saida)
            # Registra nome, posição no texto limpo e trecho anterior para detectar leitura por formato/caminho
            crases.append(("".join(nome), len(limpo_ate_aqui), limpo_ate_aqui[-40:]))
            saida.append("\x00"); indice = fim + 1; continue
        if sql.startswith("--", indice):
            fim = indice + 2  # comentário de linha termina em \n ou \r no Spark SQL
            while fim < tamanho and sql[fim] not in "\r\n":
                fim += 1
            saida.append(" "); indice = fim; continue
        if sql.startswith("/*", indice):
            profundidade, fim = 1, indice + 2  # comentários de bloco aninhados
            while fim < tamanho and profundidade:
                if sql.startswith("/*", fim):
                    profundidade += 1; fim += 2
                elif sql.startswith("*/", fim):
                    profundidade -= 1; fim += 2
                else:
                    fim += 1
            if profundidade:
                raise SQLInvalido("comentário não fechado")
            saida.append(" "); indice = fim; continue
        saida.append(caractere); indice += 1
    limpo = "".join(saida)
    return limpo, crases, limpo.strip().rstrip(";").count(";")


FORMATOS = r"(csv|json|parquet|delta|text|orc|avro|binaryfile|xml|cloudfiles)"


def permitido(sql: str) -> tuple[bool, str]:
    """Verifica se o SQL contém apenas uma instrução de leitura segura."""
    try:
        sql_limpo, crases, ponto_e_virgula_extras = _lexico(sql)
    except SQLInvalido as erro:
        return False, str(erro)
    if not re.match(r"(?is)^\s*\(*\s*(select|with)\b", sql_limpo):
        return False, "não começa com SELECT/WITH"
    if ponto_e_virgula_extras:
        return False, "mais de uma instrução"
    for nome, posicao, trecho_anterior in crases:
        trecho_posterior = sql_limpo[posicao + 1:]
        if re.fullmatch(FUNCOES, nome, re.I) and re.match(r"\s*\(", trecho_posterior):
            return False, f"função proibida entre crases: {nome}"
        if "/" in nome or re.search(rf"\b{FORMATOS}\s*\.\s*$", trecho_anterior, re.I):
            return False, f"leitura por caminho: {nome[:40]}"
    # Substitui identificadores entre crases por um nome neutro antes das regexes
    sql_limpo = sql_limpo.replace("\x00", "x")
    for padrao in (PROIBIDAS, *OUTRAS, FUNCOES_PROIBIDAS):
        correspondencia = re.search(padrao, sql_limpo, re.I)
        if correspondencia:
            return False, f"palavra proibida: {correspondencia.group(1) if correspondencia.groups() else correspondencia.group(0)}"
    return True, ""
