"""Avalia as gerações dos modelos: extrai o SQL, executa no Databricks e compara com o gabarito.

Fluxo:
1. Calcula (ou reutiliza) o resultado dos gabaritos nas duas camadas (`staging` e `marts`),
   exigindo equivalência exata entre elas e armazenando em `perguntas/<nome>_resultados.json`.
2. Para cada geração pendente ou cujo `hash_gabarito` mudou: extrai o SQL (`extrair.py`),
   aplica a barreira somente leitura (`seguranca.py`), executa no SQL Warehouse (`executor.py`)
   com cache local opcional (`<saida>.cache.jsonl`) e compara com o gabarito (`comparar.py`).
3. Grava uma linha JSONL por resposta em `--saida` (execução retomável). Falhas de infraestrutura
   são repetidas até 5 vezes e nunca contabilizadas como erro do modelo.

Uso (na raiz do repositório):
    python harness/avaliar.py --perguntas perguntas/finais_2026-11-04c.json \
      --geracoes "experimentos/rodada_principal/geracoes_*.jsonl" \
      --saida experimentos/rodada_principal/avaliacoes.jsonl
"""
import argparse
import glob
import hashlib
import json
import time
from itertools import permutations
from pathlib import Path

import comparar
import executor
import experimento
import extrair
import seguranca

MAX_LINHAS_GRAVADAS = 200


def _sha(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()[:16]


def normalizar(linhas: list) -> list:
    return [[None if valor is None else str(comparar._norm(valor)) for valor in linha] for linha in linhas]


def assinatura(linhas: list) -> str:
    """Calcula assinatura canônica do resultado independente da ordem das linhas e colunas."""
    norm = normalizar(linhas)
    if not norm:
        return _sha("[]")
    num_colunas = len(norm[0])
    chaves = [comparar._chave_coluna(norm, j) for j in range(num_colunas)]
    ref = [tuple(linha) for linha in norm]
    base = sorted(range(num_colunas), key=lambda j: chaves[j])
    canonicas = [tuple(base)]
    grupos = {}
    for j in base:
        grupos.setdefault(chaves[j], []).append(j)
    if any(len(g) > 1 for g in grupos.values()):
        canonicas = []

        def montar_permutacoes(chaves_restantes, parcial):
            if len(canonicas) > 5040:
                return
            if not chaves_restantes:
                canonicas.append(tuple(parcial))
                return
            for ordem in permutations(grupos[chaves_restantes[0]]):
                montar_permutacoes(chaves_restantes[1:], parcial + list(ordem))

        montar_permutacoes(list(grupos), [])
    return _sha(min(repr(sorted(repr(tuple(linha[j] for j in perm)) for linha in ref)) for perm in canonicas))


def executar_com_repeticao(sql: str) -> dict:
    """Executa uma consulta no Databricks repetindo em caso de falha transitória de infraestrutura."""
    resp = {}
    for tentativa in range(5):
        resp = executor.executar(sql)
        if not resp.get("falha_infra"):
            return resp
        print(f"  falha de infraestrutura ({resp['erro'][:80]}); nova tentativa", flush=True)
        time.sleep(15 * 2 ** tentativa)
    raise SystemExit(f"Databricks indisponível: {resp.get('erro')}")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--perguntas", required=True)
    parser.add_argument("--geracoes", nargs="+", required=True)
    parser.add_argument("--saida", required=True)
    parser.add_argument("--recalcular-gabaritos", action="store_true", help="recalcula gabaritos e limpa o cache local")
    parser.add_argument("--limpar-cache", action="store_true", help="apaga o cache local de execuções SQL")
    args = parser.parse_args()

    perguntas = {p["id"]: p for p in experimento.carregar_perguntas(args.perguntas)}
    arq_gab = Path(args.perguntas).with_name(Path(args.perguntas).stem + "_resultados.json")
    gabaritos = {} if args.recalcular_gabaritos or not arq_gab.exists() else json.loads(arq_gab.read_text(encoding="utf-8"))

    mudou = False
    for pid, perg in perguntas.items():
        hash_sql = _sha(perg["gabarito_bruta"] + "\n--\n" + perg["gabarito_modelada"])
        if pid in gabaritos and gabaritos[pid].get("hash_sql") == hash_sql:
            continue
        res_bruta = executar_com_repeticao(perg["gabarito_bruta"])
        res_modelada = executar_com_repeticao(perg["gabarito_modelada"])
        if not (res_bruta["ok"] and res_modelada["ok"] and comparar.iguais(res_bruta["linhas"], res_modelada["linhas"])):
            raise SystemExit(f"{pid}: gabaritos das camadas não coincidem: {res_bruta.get('erro')} {res_modelada.get('erro')}")
        if res_bruta.get("truncado"):
            raise SystemExit(f"{pid}: resultado do gabarito truncado pelo limite de linhas")
        gabaritos[pid] = {
            "linhas": res_bruta["linhas"],
            "colunas": res_bruta["colunas"],
            "assinatura": assinatura(res_bruta["linhas"]),
            "hash_sql": hash_sql,
        }
        mudou = True
    if mudou:
        arq_gab.write_text(json.dumps(gabaritos, ensure_ascii=False, indent=1), encoding="utf-8")

    hash_avaliacao = {
        pid: _sha(
            "|".join(
                [
                    gabaritos[pid]["hash_sql"],
                    gabaritos[pid]["assinatura"],
                    str(perg.get("exige_ordem", False)),
                    comparar.VERSAO_REGRA,
                ]
            )
        )
        for pid, perg in perguntas.items()
    }

    arq_cache = Path(args.saida + ".cache.jsonl")
    if (args.recalcular_gabaritos or args.limpar_cache) and arq_cache.exists():
        arq_cache.unlink()
    cache = {}
    if arq_cache.exists():
        for linha in arq_cache.read_text(encoding="utf-8").splitlines():
            if linha.strip():
                item = json.loads(linha)
                cache[item["sql_hash"]] = item["r"]

    feitas = experimento.lidas(args.saida)
    todas_linhas = []
    for padrao in args.geracoes:
        for caminho in sorted(glob.glob(padrao)):
            with open(caminho, encoding="utf-8") as arquivo:
                for linha in arquivo:
                    if linha.strip():
                        reg = json.loads(linha)
                        if reg.get("chave") and reg.get("tipo", "geracao") == "geracao":
                            todas_linhas.append(reg)
    com_falha_infra = [g for g in todas_linhas if g.get("falha_infra") or g.get("erro_api")]

    geracoes = experimento.carregar_geracoes(args.geracoes)
    geracoes_validas = [g for g in geracoes.values() if not g.get("erro_api")]

    def precisa_avaliar(geracao: dict) -> bool:
        existente = feitas.get(geracao["chave"])
        return existente is None or existente.get("hash_gabarito") != hash_avaliacao[geracao["pergunta"]]

    pendentes = [g for g in geracoes_validas if precisa_avaliar(g)]
    print(f"{len(geracoes_validas)} gerações, {len(pendentes)} a avaliar, {len(com_falha_infra)} com falha de infraestrutura/API")

    Path(args.saida).parent.mkdir(parents=True, exist_ok=True)
    with open(args.saida, "a", encoding="utf-8") as destino, open(arq_cache, "a", encoding="utf-8") as arq_cache_fh:
        for indice, geracao in enumerate(pendentes, 1):
            sql, metodo = extrair.extrair(geracao.get("texto", ""))
            registro = {
                "chave": geracao["chave"],
                "sql": sql,
                "extracao": metodo,
                "acerto": 0,
                "hash_gabarito": hash_avaliacao[geracao["pergunta"]],
            }
            if sql is None:
                registro["erro"] = "sem SQL"
            else:
                ok_seg, motivo = seguranca.permitido(sql)
                if not ok_seg:
                    registro["erro"] = f"bloqueado: {motivo}"
                else:
                    chave_cache = _sha(geracao["contexto"].split("_")[0] + "\n" + sql)
                    if chave_cache in cache:
                        resp = cache[chave_cache]
                        registro["cache"] = True
                    else:
                        resp = executar_com_repeticao(sql)
                        if not str(resp.get("erro") or "").startswith("timeout"):
                            cache[chave_cache] = resp
                            arq_cache_fh.write(json.dumps({"sql_hash": chave_cache, "r": resp}, ensure_ascii=False) + "\n")
                            arq_cache_fh.flush()
                    registro.update(
                        {
                            "executou": resp["ok"],
                            "tempo_execucao_s": resp.get("tempo_s"),
                            "erro": resp.get("erro"),
                            "linhas_retornadas": len(resp.get("linhas") or []),
                            "truncado": resp.get("truncado", False),
                        }
                    )
                    if resp["ok"]:
                        registro["assinatura"] = assinatura(resp["linhas"])
                        registro["resultado"] = normalizar(resp["linhas"][:MAX_LINHAS_GRAVADAS])
                        registro["colunas"] = resp.get("colunas")
                        perg = perguntas[geracao["pergunta"]]
                        exige_ordem = perg.get("exige_ordem", False)
                        registro["acerto"] = int(
                            comparar.iguais(resp["linhas"], gabaritos[geracao["pergunta"]]["linhas"], exige_ordem)
                        )
                        if registro["acerto"]:
                            registro["colunas_reordenadas"] = comparar.colunas_reordenadas(
                                resp["linhas"], gabaritos[geracao["pergunta"]]["linhas"], exige_ordem
                            )
            destino.write(json.dumps(registro, ensure_ascii=False) + "\n")
            destino.flush()
            if indice % 20 == 0:
                print(f"  {indice}/{len(pendentes)}", flush=True)
    print("fim")


if __name__ == "__main__":
    main()
