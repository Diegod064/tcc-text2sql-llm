"""Conferência somente leitura no Databricks dos dados, gabaritos e amostra de vereditos.

Realiza três verificações sem criar nem alterar nenhum objeto no Databricks:
  1. Base: quantidade de pedidos (31.465) e período (30/05/2022 a 29/06/2025);
  2. Gabaritos: reexecuta os 24 gabaritos em `tcc.staging` e `tcc.marts` e compara com
     `perguntas/finais_2026-11-04c_resultados.json`;
  3. Reavaliação amostral: sorteia respostas executáveis estratificadas por modelo × contexto
     (semente fixa), reexecuta no SQL Warehouse e confirma repetição do veredito.

Saída: `analise/completa_30/conferencia_databricks.json`

Uso (na raiz do repositório):
    python harness/conferir_databricks.py [--por-celula 4]
"""
import argparse
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import capitulo4 as c4  # noqa: E402
import comparar  # noqa: E402
import executor  # noqa: E402

ARQ_GAB = Path("perguntas/finais_2026-11-04c_resultados.json")


def exec_ok(sql: str) -> dict:
    resp = executor.executar(sql, timeout_s=120)
    if resp.get("falha_infra") or (not resp["ok"] and "could not be processed by the warehouse" in str(resp.get("erro"))):
        raise SystemExit("Databricks indisponível (warehouse desligado?): " + str(resp.get("erro"))[:120])
    return resp


def base() -> dict:
    """Confere a quantidade de pedidos e o intervalo de datas da camada bruta."""
    resp = exec_ok("SELECT count(*), min(order_date), max(order_date) FROM tcc.staging.stg_sales_order_header")
    out = (
        {"pedidos": resp["linhas"][0][0], "primeiro": str(resp["linhas"][0][1]), "ultimo": str(resp["linhas"][0][2])}
        if resp["ok"]
        else {"erro": str(resp.get("erro"))[:200]}
    )
    print("base", out, flush=True)
    return out


def gabaritos(perguntas: dict) -> dict:
    """Reexecuta todos os gabaritos nas duas camadas e confere igualdade com o arquivo salvo."""
    guardado = json.loads(ARQ_GAB.read_text(encoding="utf-8"))
    out = {}
    for pid, perg in sorted(perguntas.items()):
        rb, rm = exec_ok(perg["gabarito_bruta"]), exec_ok(perg["gabarito_modelada"])
        out[pid] = {
            "bruta_ok": rb["ok"],
            "modelada_ok": rm["ok"],
            "camadas_iguais": bool(rb["ok"] and rm["ok"] and comparar.iguais(rb["linhas"], rm["linhas"])),
            "igual_guardado": bool(rb["ok"] and comparar.iguais(rb["linhas"], guardado[pid]["linhas"])),
            "linhas": len(rb.get("linhas") or []),
        }
        print("gabarito", pid, out[pid], flush=True)
    return out


def reavaliar(geracoes: dict, avaliacoes: dict, perguntas: dict, por_celula: int, semente: int = 20261130) -> list[dict]:
    """Reexecuta amostra estratificada de consultas geradas para confirmar repetibilidade do veredito."""
    guardado = json.loads(ARQ_GAB.read_text(encoding="utf-8"))
    rng = random.Random(semente)
    por_cel = defaultdict(list)
    for chave, geracao in geracoes.items():
        av = avaliacoes[chave]
        if av.get("sql") and av.get("executou") is not None:
            por_cel[(geracao["modelo"], geracao["contexto"])].append(chave)

    out = []
    for mc in sorted(por_cel):
        for chave in rng.sample(sorted(por_cel[mc]), min(por_celula, len(por_cel[mc]))):
            geracao, av = geracoes[chave], avaliacoes[chave]
            resp = executor.executar(av["sql"], timeout_s=120)
            if resp.get("falha_infra"):
                raise SystemExit("Databricks indisponível na reavaliação")
            perg = perguntas[geracao["pergunta"]]
            novo = int(
                bool(resp["ok"] and comparar.iguais(resp["linhas"], guardado[geracao["pergunta"]]["linhas"], perg.get("exige_ordem", False)))
            )
            out.append(
                {
                    "chave": chave,
                    "modelo": mc[0],
                    "contexto": mc[1],
                    "pergunta": geracao["pergunta"],
                    "acerto_registrado": int(bool(av.get("acerto"))),
                    "acerto_agora": novo,
                    "executou_agora": resp["ok"],
                    "confere": novo == int(bool(av.get("acerto"))),
                }
            )
        print("reavaliado", mc, flush=True)
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--por-celula", type=int, default=4, help="respostas reexecutadas por modelo × contexto")
    args = parser.parse_args()

    geracoes, avaliacoes, perguntas = c4.carregar()
    destino = c4.SAIDA / "conferencia_databricks.json"

    res = {
        "base": base(),
        "gabaritos": gabaritos(perguntas),
        "reavaliacao": reavaliar(geracoes, avaliacoes, perguntas, args.por_celula),
    }
    with open(destino, "w", encoding="utf-8", newline="\n") as arq:
        json.dump(res, arq, ensure_ascii=False, indent=1)

    gab = res["gabaritos"]
    print(
        f"gabaritos: {sum(v['camadas_iguais'] for v in gab.values())}/24 camadas iguais, "
        f"{sum(v['igual_guardado'] for v in gab.values())}/24 iguais ao guardado"
    )
    reav = res["reavaliacao"]
    print(f"reavaliação: {sum(r['confere'] for r in reav)}/{len(reav)} vereditos repetidos")


if __name__ == "__main__":
    main()
