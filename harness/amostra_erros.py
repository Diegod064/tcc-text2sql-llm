"""Sorteia amostra estratificada de respostas erradas para auditoria manual dos tipos de erro.

Seleciona `N` casos por categoria de erro (com semente fixa e distribuição equilibrada entre os
seis modelos), gravando um JSON com enunciado, gabarito da camada, SQL gerado, mensagem de erro
do Databricks e rótulo automático (`harness/tipos_erro.py`).

Uso (na raiz do repositório):
    python harness/amostra_erros.py --n 8 --semente 20261126 \
      --saida analise/completa_30/conferencia_erros/amostra_erros_40.json
"""
import argparse
import glob
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import tipos_erro  # noqa: E402

MODELOS = {
    "gemini-3.5-flash-lite",
    "gemini-3.6-flash",
    "gemma4:e4b",
    "gemma4:26b",
    "qwen3.5:4b",
    "qwen3.5:35b-a3b",
}
RP = "experimentos/rodada_principal/"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--n", type=int, default=8)
    parser.add_argument("--semente", type=int, default=20261126)
    parser.add_argument("--execucoes", type=int, default=30)
    parser.add_argument("--saida", default="analise/completa_30/conferencia_erros/amostra_erros_40.json")
    args = parser.parse_args()

    chaves = set()
    for caminho in sorted(glob.glob(RP + "geracoes_*.jsonl")):
        with open(caminho, encoding="utf-8") as arquivo:
            for linha in arquivo:
                reg = json.loads(linha)
                if (
                    reg.get("tipo", "geracao") == "geracao"
                    and not reg.get("erro_api")
                    and reg["modelo"] in MODELOS
                    and reg["execucao"] <= args.execucoes
                ):
                    chaves.add(reg["chave"])

    avaliacoes = {}
    with open(RP + "avaliacoes.jsonl", encoding="utf-8") as arquivo:
        for linha in arquivo:
            reg = json.loads(linha)
            if not reg.get("falha_infra"):
                avaliacoes[reg["chave"]] = reg

    with open("perguntas/finais_2026-11-04c.json", encoding="utf-8") as arquivo:
        perguntas = {q["id"]: q for q in json.load(arquivo)}

    por_tipo = defaultdict(list)
    for chave in sorted(chaves):
        categoria = tipos_erro.tipo(avaliacoes[chave])
        if categoria != "Acerto":
            por_tipo[categoria].append(chave)

    rng = random.Random(args.semente)
    casos = []
    for categoria in sorted(por_tipo):
        candidatos = por_tipo[categoria][:]
        rng.shuffle(candidatos)
        escolhidos, cont_modelo = [], defaultdict(int)
        for limite in (2, 99):
            for chave in candidatos:
                if len(escolhidos) >= args.n:
                    break
                modelo = chave.split("|")[0]
                if chave not in escolhidos and cont_modelo[modelo] < limite:
                    escolhidos.append(chave)
                    cont_modelo[modelo] += 1
        for chave in escolhidos:
            modelo, pid, ctx, execucao = chave.split("|")
            av = avaliacoes[chave]
            camada = "bruta" if ctx.startswith("bruta") else "modelada"
            casos.append(
                {
                    "id": f"E-{len(casos) + 1:02d}",
                    "rotulo_automatico": categoria,
                    "chave": chave,
                    "modelo": modelo,
                    "pergunta": pid,
                    "contexto": ctx,
                    "execucao": int(execucao),
                    "texto_pergunta": perguntas[pid]["pergunta"],
                    "gabarito": perguntas[pid]["gabarito_" + camada],
                    "sql_gerado": av.get("sql"),
                    "erro_databricks": (str(av.get("erro"))[:900] if av.get("erro") else None),
                    "linhas_retornadas": av.get("linhas_retornadas"),
                }
            )

    total = {categoria: len(lista) for categoria, lista in por_tipo.items()}
    Path(args.saida).parent.mkdir(parents=True, exist_ok=True)
    with open(args.saida, "w", encoding="utf-8", newline="\n") as destino:
        json.dump(
            {"semente": args.semente, "n_por_tipo": args.n, "total_por_tipo": total, "casos": casos},
            destino,
            ensure_ascii=False,
            indent=1,
        )
    print("total de erros por tipo:", total)
    print(len(casos), "casos em", args.saida)


if __name__ == "__main__":
    main()
