"""Coleta as respostas dos modelos Gemini e grava uma linha JSONL por chamada.

O script é retomável: chaves já gravadas (`modelo|pergunta|contexto|execucao`) com o mesmo
`contexto_hash` não são repetidas.

Uso (coleta do zero em arquivo novo; para retomar, repita o comando com o mesmo --saida):
    python harness/rodar_gemini.py \
      --modelos gemini-3.5-flash-lite gemini-3.6-flash \
      --perguntas perguntas/finais_2026-11-04c.json --execucoes 30 --parar-na-cota \
      --saida experimentos/reproducao/geracoes_gemini.jsonl
"""
import argparse
import datetime as dt
import glob
import json
from collections import Counter
from pathlib import Path

import experimento
import gemini
import precos


def carregar_chaves_puladas(padroes: list[str]) -> dict:
    """Lê arquivos JSONL de gerações anteriores válidas para evitar chamadas duplicadas."""
    feitas = {}
    for padrao in padroes:
        for caminho in sorted(glob.glob(padrao)):
            with open(caminho, encoding="utf-8") as arquivo:
                for linha in arquivo:
                    reg = json.loads(linha) if linha.strip() else {}
                    if (
                        reg.get("chave")
                        and reg.get("tipo", "geracao") == "geracao"
                        and not reg.get("falha_infra")
                        and not reg.get("erro_api")
                    ):
                        feitas[reg["chave"]] = reg
    return feitas


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--modelos", nargs="+", required=True)
    parser.add_argument("--perguntas", default="perguntas/finais_2026-11-04c.json")
    parser.add_argument("--execucoes", type=int, default=30)
    parser.add_argument("--saida", required=True)
    parser.add_argument(
        "--ordem",
        choices=["execucao", "contexto"],
        default="execucao",
        help="execucao: completa cada execução antes da seguinte; contexto: agrupa por contexto",
    )
    parser.add_argument(
        "--pular",
        nargs="*",
        default=[],
        help="arquivos JSONL com gerações já existentes; essas chaves não são repetidas",
    )
    parser.add_argument("--contar", action="store_true", help="apenas exibe quantas chamadas faltam, sem chamar a API")
    parser.add_argument(
        "--parar-na-cota",
        action="store_true",
        help="passa ao próximo modelo quando a cota diária acabar, em vez de aguardar",
    )
    args = parser.parse_args()
    gemini.ESPERAR_VIRADA = not args.parar_na_cota

    saida = Path(args.saida)
    saida.parent.mkdir(parents=True, exist_ok=True)
    feitas = carregar_chaves_puladas(args.pular)
    feitas.update(experimento.lidas(saida))

    todas = list(
        experimento.unidades(args.modelos, experimento.carregar_perguntas(args.perguntas), args.execucoes, args.ordem)
    )

    def ja_feita(unidade: dict) -> bool:
        existente = feitas.get(unidade["chave"])
        return existente is not None and existente.get("contexto_hash") in (None, unidade["contexto_hash"])

    pendentes = [u for u in todas if not ja_feita(u)]
    print(f"{len(todas)} chamadas no total, {len(pendentes)} pendentes")
    if args.contar:
        print(dict(Counter(u["modelo"] for u in pendentes)))
        raise SystemExit(0)

    with open(saida, "a", encoding="utf-8") as destino:
        esgotados = set()
        for indice, unidade in enumerate(pendentes, 1):
            if unidade["modelo"] in esgotados:
                continue
            try:
                resp = gemini.gerar(unidade["modelo"], unidade["sistema"], unidade["usuario"])
            except gemini.CotaDiaria:
                print(f"  cota do dia esgotada para {unidade['modelo']}; continua na próxima janela")
                esgotados.add(unidade["modelo"])
                continue
            registro = {
                chave: unidade[chave]
                for chave in ("chave", "modelo", "pergunta", "contexto", "execucao", "prompt_hash", "contexto_hash")
            }
            registro.update(resp)
            registro["custo_usd"] = precos.custo(
                unidade["modelo"],
                resp["tokens_entrada"],
                resp["tokens_saida"],
                resp["tokens_raciocinio"],
            )
            registro["quando"] = dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")
            destino.write(json.dumps(registro, ensure_ascii=False) + "\n")
            destino.flush()
            if indice % 20 == 0:
                print(f"  {indice}/{len(pendentes)}")
    print("fim")


if __name__ == "__main__":
    main()
