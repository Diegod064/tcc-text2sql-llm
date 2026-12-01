"""Contagem de tokens de entrada do prompt por modelo e contexto (Tabela 3 do artigo).

Lê os tokens de entrada registrados nas 17.280 respostas da rodada principal e grava mínimo,
mediana e máximo por modelo e contexto em `analise/completa_30/tokens_contexto.json`.

Uso (na raiz do repositório):
    python harness/tokens_contexto.py
"""
import json
import statistics as st
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import capitulo4 as c4  # noqa: E402


def main():
    geracoes, _, _ = c4.carregar()
    tokens_por_celula = defaultdict(list)
    for geracao in geracoes.values():
        if geracao.get("tokens_entrada"):
            tokens_por_celula[(geracao["modelo"], c4.SIG[geracao["contexto"]])].append(geracao["tokens_entrada"])

    resumo = {
        f"{modelo}|{ctx}": {"n": len(vals), "min": min(vals), "mediana": st.median(vals), "max": max(vals)}
        for (modelo, ctx), vals in sorted(tokens_por_celula.items())
    }
    with open(c4.SAIDA / "tokens_contexto.json", "w", encoding="utf-8", newline="\n") as destino:
        json.dump(resumo, destino, ensure_ascii=False, indent=1)
    for chave, valor in resumo.items():
        print(chave, valor)


if __name__ == "__main__":
    main()
