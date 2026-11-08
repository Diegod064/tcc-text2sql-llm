"""Definição das unidades experimentais e leitura de gerações JSONL.

Cada unidade experimental é identificada pela chave `modelo|pergunta|contexto|execucao`, associada
aos hashes do prompt e do arquivo de contexto para garantir reprodutibilidade.
"""
import functools
import glob
import hashlib
import json
import os
from collections import defaultdict
from pathlib import Path

from prompt import montar

RAIZ = Path(__file__).resolve().parents[1]
CONTEXTOS = ["bruta_sem_doc", "bruta_com_doc", "modelada_sem_doc", "modelada_com_doc"]

# Permite sobrescrever a lista de contextos via variável de ambiente em execuções específicas
CONTEXTOS = [c for c in os.environ.get("TCC_CONTEXTOS", "").split(",") if c] or CONTEXTOS
if os.environ.get("TCC_CONTEXTOS"):
    print(f"AVISO: TCC_CONTEXTOS definida; contextos desta execução: {CONTEXTOS}", flush=True)


def carregar_perguntas(caminho) -> list[dict]:
    """Lê a lista de perguntas e gabaritos de um arquivo JSON."""
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def esquema(contexto: str) -> str:
    """Lê o arquivo DDL correspondente ao contexto informado."""
    return (RAIZ / "harness" / "contextos" / f"{contexto}.sql").read_text(encoding="utf-8")


@functools.lru_cache(maxsize=None)
def hash_contexto(contexto: str) -> str:
    """Calcula os 12 primeiros caracteres do SHA-256 do arquivo de contexto."""
    return hashlib.sha256(esquema(contexto).encode()).hexdigest()[:12]


def unidades(modelos, perguntas, execucoes: int, ordem: str = "execucao"):
    """Gera as unidades experimentais `(modelo, pergunta, contexto, execucao)`.

    - `ordem="execucao"` (padrão): percorre execução > contexto > pergunta, completando todas as
      células de cada execução antes da seguinte e mantendo o mesmo esquema em sequência.
    - `ordem="contexto"`: percorre contexto > pergunta > execução.
    """
    prontos = {}
    for ctx in CONTEXTOS:
        for perg in perguntas:
            sistema, usuario = montar(esquema(ctx), perg["pergunta"])
            prompt_hash = hashlib.sha256((sistema + usuario).encode()).hexdigest()[:12]
            prontos[(ctx, perg["id"])] = (sistema, usuario, prompt_hash)

    def criar_unidade(modelo, ctx, perg, num_exec):
        sistema, usuario, prompt_hash = prontos[(ctx, perg["id"])]
        return {
            "chave": f"{modelo}|{perg['id']}|{ctx}|{num_exec}",
            "modelo": modelo,
            "pergunta": perg["id"],
            "contexto": ctx,
            "execucao": num_exec,
            "prompt_hash": prompt_hash,
            "contexto_hash": hash_contexto(ctx),
            "sistema": sistema,
            "usuario": usuario,
        }

    for modelo in modelos:
        if ordem == "contexto":
            for ctx in CONTEXTOS:
                for perg in perguntas:
                    for num_exec in range(1, execucoes + 1):
                        yield criar_unidade(modelo, ctx, perg, num_exec)
        else:
            for num_exec in range(1, execucoes + 1):
                for ctx in CONTEXTOS:
                    for perg in perguntas:
                        yield criar_unidade(modelo, ctx, perg, num_exec)


def lidas(caminho) -> dict:
    """Carrega registros já gravados em um arquivo JSONL indexados por `chave`."""
    arq = Path(caminho)
    if not arq.exists():
        return {}
    registros = {}
    for linha in arq.read_text(encoding="utf-8").splitlines():
        if linha.strip():
            reg = json.loads(linha)
            if reg.get("chave"):
                registros[reg["chave"]] = reg
    return registros


def carregar_geracoes(padroes, avisar: bool = True) -> dict:
    """Lê arquivos JSONL de gerações válidas (sem falha de infraestrutura) e confere hashes."""
    geracoes = {}
    for padrao in padroes:
        for caminho in sorted(glob.glob(padrao)):
            with open(caminho, encoding="utf-8") as arquivo:
                for linha in arquivo:
                    if not linha.strip():
                        continue
                    reg = json.loads(linha)
                    if reg.get("chave") and reg.get("tipo", "geracao") == "geracao" and not reg.get("falha_infra"):
                        antiga = geracoes.get(reg["chave"])
                        if avisar and antiga and antiga.get("texto") != reg.get("texto") and antiga.get("_arq") != caminho:
                            print(f"AVISO: chave {reg['chave']} repetida em {antiga.get('_arq')} e {caminho}; vale a de {caminho}")
                        reg["_arq"] = caminho
                        geracoes[reg["chave"]] = reg
    if avisar:
        for aviso in conferir_contextos(geracoes):
            print("AVISO:", aviso)
    return geracoes


def conferir_contextos(geracoes: dict) -> list[str]:
    """Verifica se cada contexto possui apenas um `contexto_hash` entre todas as gerações."""
    hashes = defaultdict(set)
    for reg in geracoes.values():
        if reg.get("contexto_hash"):
            hashes[reg["contexto"]].add(reg["contexto_hash"])
    return [
        f"contexto {ctx} com {len(valores)} versões diferentes: {sorted(valores)}"
        for ctx, valores in hashes.items()
        if len(valores) > 1
    ]
