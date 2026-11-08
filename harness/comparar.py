"""Compara o resultado da consulta SQL gerada pelo modelo com o resultado do gabarito.

Regras da acurácia de execução (EX):
- O resultado é tratado como multiconjunto de linhas (preserva duplicatas), ignorando a ordem
  das linhas e a ordem das colunas, salvo quando a pergunta exige ordenação (`exige_ordem=True`).
- Os nomes das colunas são ignorados, mas o número de colunas deve coincidir.
- Valores numéricos são arredondados a duas casas decimais com arredondamento "meio para cima"
  (Decimal, ROUND_HALF_UP), equivalente ao ROUND do Spark SQL (ex.: 2752283.635 -> 2752283.64).
- NULL só corresponde a NULL.
- Timestamps à meia-noite são normalizados para data ('2024-01-01T00:00:00Z' == '2024-01-01').
- Valores booleanos são normalizados para 'true'/'false' em minúsculas.
"""
import re
from collections import Counter
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from itertools import permutations

# Mantida por compatibilidade com a especificação original (ordens_candidatas filtra por multiconjunto)
MAX_COLUNAS_PERMUTACAO = 7


_MEIA_NOITE = re.compile(r"^(\d{4}-\d{2}-\d{2})[T ]00:00:00(?:\.0+)?(?:Z|[+-]00:?00)?$")
_NUMERO = re.compile(r"^[+-]?(\d+\.?\d*|\.\d+)([eE][+-]?\d+)?$")
_CENTAVO = Decimal("0.01")


def _norm(valor):
    """Normaliza uma célula de resultado para comparação independente de formatação."""
    if valor is None:
        return None
    if isinstance(valor, bool):
        return "true" if valor else "false"
    texto = str(valor).strip()
    if _NUMERO.match(texto):
        try:
            decimal_arredondado = Decimal(texto).quantize(_CENTAVO, rounding=ROUND_HALF_UP)
            return decimal_arredondado + 0 if decimal_arredondado != 0 else Decimal("0.00")  # -0.00 == 0.00
        except InvalidOperation:
            return texto
    correspondencia = _MEIA_NOITE.match(texto)
    if correspondencia:
        return correspondencia.group(1)
    if texto.lower() in ("true", "false"):
        return texto.lower()
    return texto


# Identificador da versão da regra de comparação (entra no hash de validação das avaliações)
VERSAO_REGRA = "2026-10-26b"


def _chave_coluna(linhas, indice_coluna):
    return repr(sorted(repr(linha[indice_coluna]) for linha in linhas))


def ordens_candidatas(linhas_a, linhas_b):
    """Gera permutações de colunas de `linhas_a` compatíveis com `linhas_b`.

    Cada coluna de `linhas_a` só pode ocupar a posição de uma coluna de `linhas_b` que tenha
    exatamente o mesmo multiconjunto de valores, evitando testar permutações impossíveis.
    """
    num_colunas = len(linhas_b[0])
    chaves_a = [_chave_coluna(linhas_a, j) for j in range(num_colunas)]
    chaves_b = [_chave_coluna(linhas_b, j) for j in range(num_colunas)]
    if sorted(chaves_a) != sorted(chaves_b):
        return []
    grupos = {}
    for j, chave in enumerate(chaves_a):
        grupos.setdefault(chave, []).append(j)
    resultado = []
    alvos = {chave: [j for j, x in enumerate(chaves_b) if x == chave] for chave in dict.fromkeys(chaves_b)}

    def monta(idx, parcial):
        if len(resultado) > 5040:
            return
        if idx == len(escolhas_lista):
            perm = [None] * num_colunas
            for chave, indices_origem in parcial:
                for destino, origem in zip(alvos[chave], indices_origem):
                    perm[destino] = origem
            resultado.append(tuple(perm)); return
        chave = chaves[idx]
        for indices_origem in permutations(grupos[chave]):
            monta(idx + 1, parcial + [(chave, indices_origem)])

    chaves = escolhas_lista = list(dict.fromkeys(chaves_b))
    monta(0, [])
    return resultado


def iguais(linhas_modelo, linhas_gabarito, exige_ordem=False) -> bool:
    """Retorna True se o resultado da consulta gerada coincidir com o gabarito."""
    linhas_a = [tuple(_norm(valor) for valor in linha) for linha in linhas_modelo]
    linhas_b = [tuple(_norm(valor) for valor in linha) for linha in linhas_gabarito]
    if len(linhas_a) != len(linhas_b):
        return False
    if not linhas_b:
        return True
    if len(linhas_a[0]) != len(linhas_b[0]):
        return False
    alvo = linhas_b if exige_ordem else Counter(linhas_b)
    for perm in ordens_candidatas(linhas_a, linhas_b):
        reordenadas = [tuple(linha[i] for i in perm) for linha in linhas_a]
        if (reordenadas if exige_ordem else Counter(reordenadas)) == alvo:
            return True
    return False


def colunas_reordenadas(linhas_modelo, linhas_gabarito, exige_ordem=False) -> bool:
    """Indica se o acerto dependeu de ignorar a ordem das colunas (apenas diagnóstico)."""
    linhas_a = [tuple(_norm(valor) for valor in linha) for linha in linhas_modelo]
    linhas_b = [tuple(_norm(valor) for valor in linha) for linha in linhas_gabarito]
    if exige_ordem:
        return linhas_a != linhas_b
    return Counter(linhas_a) != Counter(linhas_b)
