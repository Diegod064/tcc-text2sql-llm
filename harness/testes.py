"""Testes unitários offline do extrator SQL, da barreira de segurança e do comparador.

Uso (na raiz do repositório):
    python harness/testes.py
"""
import random
import sys
from collections import Counter
from itertools import permutations

import comparar
import extrair
import seguranca

CASOS_BARREIRA = [
    ("select 1", True),
    ("with a as (select 1) select * from a", True),
    ("(select 1) union (select 2)", True),
    ("select comment from t", True),
    ("select 'drop table' as x", True),
    ("select `drop` from t", True),
    ("select 1; ", True),
    ("select 1 -- ; drop", True),
    ("select * from t /* ; */ where a='it''s'", True),
    ("select 'a\\'b; drop' from t", True),
    ("select r'a;b' from t", True),
    ("select order from t", True),
    ("select * from t where flag = \"Online; order\"", True),
    ("select `a:b` from t", True),
    ("select t.`col` from tcc.marts.t", True),
    ("select 'a', `col` from t", True),
    ("select 'it''s', `c:d` from t", True),
    ("select '--' ; drop table x", False),
    ("select ai_query('m','x')", False),
    ("select * from read_files('/x')", False),
    ("comment on table x is 'a'", False),
    ("select 1 /* /* */ ' */ ; drop table x; -- '", False),
    ("select r'\\' ; drop table x; --'", False),
    ("select `ai_query`('m','x')", False),
    ("select identifier('ai_query')('m')", False),
    ("select try_reflect('a','b')", False),
    ("select * from remote_query('x')", False),
    ("select * from csv.`/Volumes/a/b.csv`", False),
    ("select 'x", False),
    ("select 1 --x\r; drop table t", False),
    ("select 1 --x\r, ai_query('m','p')", False),
    ("select `ai_query` /*c*/ ('m','p')", False),
    ("select `ai_query`\n--c\n('m')", False),
    ("select `ai_query`" + " " * 60 + "('m')", False),
    ("select system.ai.python_exec('x')", False),
    ("select * from json.`arq.json`", False),
    ("select 'a', `ai_query`('m','p')", False),
    ("select \"x\", `read_files`('/tmp')", False),
    ("select r'\\', `ai_query`('m','p')", False),
]


def forca_bruta(linhas_a, linhas_b, exige_ordem: bool) -> bool:
    """Referência exata testando todas as permutações de colunas para validar `comparar.iguais`."""
    norm_a = [tuple(comparar._norm(v) for v in linha) for linha in linhas_a]
    norm_b = [tuple(comparar._norm(v) for v in linha) for linha in linhas_b]
    if len(norm_a) != len(norm_b):
        return False
    if not norm_b:
        return True
    if len(norm_a[0]) != len(norm_b[0]):
        return False
    for perm in permutations(range(len(norm_b[0]))):
        reordenadas = [tuple(linha[i] for i in perm) for linha in norm_a]
        if (reordenadas == norm_b) if exige_ordem else (Counter(reordenadas) == Counter(norm_b)):
            return True
    return False


def main():
    falhas = [(sql, esperado) for sql, esperado in CASOS_BARREIRA if seguranca.permitido(sql)[0] != esperado]
    for sql, esperado in falhas:
        print("FALHA barreira:", repr(sql), "esperado", esperado)

    casos_comparador = [
        (["2752283.635"], ["2752283.64"], True),
        (["0.125"], ["0.13"], True),
        (["2024-01-01T00:00:00Z"], ["2024-01-01"], True),
        (["2024-01-01T10:00:00Z"], ["2024-01-01"], False),
        (["-0.001"], ["0.00"], True),
        ([None], ["0"], False),
        (["TRUE"], ["true"], True),
    ]
    for val_a, val_b, esperado in casos_comparador:
        if comparar.iguais([val_a], [val_b]) != esperado:
            print("FALHA comparador:", val_a, val_b)
            falhas.append(val_a)

    gerador = random.Random(1)
    for _ in range(3000):
        num_cols, num_linhas = gerador.randint(1, 4), gerador.randint(0, 5)
        matriz_a = [tuple(gerador.choice([0, 1, 2, None]) for _ in range(num_cols)) for _ in range(num_linhas)]
        perm = list(range(num_cols))
        gerador.shuffle(perm)
        matriz_b = [tuple(linha[i] for i in perm) for linha in matriz_a]
        if gerador.random() < 0.5 and num_linhas:
            matriz_b[0] = tuple(gerador.choice([0, 1, 2, None]) for _ in range(num_cols))
        if gerador.random() < 0.5:
            gerador.shuffle(matriz_b)
        for exige_ordem in (False, True):
            if comparar.iguais(matriz_a, matriz_b, exige_ordem) != forca_bruta(matriz_a, matriz_b, exige_ordem):
                print("FALHA comparador aleatório:", matriz_a, matriz_b, exige_ordem)
                falhas.append(matriz_a)

    casos_extrator = [
        ("```sql\nsql\nSELECT 1\n```", ("SELECT 1", "bloco sql" + extrair.LINHA_SQL_SOLTA)),
        ("```sql\nSELECT 1;\n```", ("SELECT 1", "bloco sql")),
        ("```sql\nsql_col\n```", ("sql_col", "bloco sql")),
        ("```\nSQL\nselect a from t\n```", ("select a from t", "bloco sem linguagem" + extrair.LINHA_SQL_SOLTA)),
    ]
    for texto, esperado in casos_extrator:
        if extrair.extrair(texto) != esperado:
            print("FALHA extrator:", repr(texto), extrair.extrair(texto))
            falhas.append(texto)

    print("ok" if not falhas else f"{len(falhas)} falhas")
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
