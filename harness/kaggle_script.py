"""Monta o script autocontido do Kaggle (`harness/template_kaggle.py`) para os modelos abertos.

Embute no script final os quatro contextos fixados, as 24 perguntas, o prompt único, a ordem
de execução, as configurações recomendadas de amostragem por modelo e as chaves já coletadas
(`--pular`), permitindo retomar rodadas entre sessões de GPU 2× T4 com Ollama.

Uso (coleta do zero; para retomar entre sessões, acrescente --pular <geracoes_parciais.jsonl>):
    python harness/kaggle_script.py --saida /tmp/kaggle_principal.py \
      --perguntas perguntas/finais_2026-11-04c.json --execucoes 30 \
      --modelos gemma4:e4b gemma4:26b qwen3.5:4b qwen3.5:35b-a3b
"""
import argparse
import glob
import json
from pathlib import Path

import experimento
from prompt import SISTEMA

RAIZ = Path(__file__).resolve().parents[1]
TEMPLATE_KAGGLE = Path(__file__).resolve().parent / "template_kaggle.py"

# Configurações de amostragem recomendadas pelos cartões oficiais dos modelos abertos (sem raciocínio)
MODELOS = {
    "gemma4:e4b": {"opcoes": {"temperature": 1.0, "top_p": 0.95, "top_k": 64}, "think": False},
    "gemma4:26b": {"opcoes": {"temperature": 1.0, "top_p": 0.95, "top_k": 64}, "think": False},
    "qwen3.5:4b": {
        "opcoes": {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "presence_penalty": 1.5},
        "think": False,
    },
    "qwen3.5:35b-a3b": {
        "opcoes": {"temperature": 0.7, "top_p": 0.8, "top_k": 20, "min_p": 0.0, "presence_penalty": 1.5},
        "think": False,
    },
}

MODELOS_PADRAO = list(MODELOS.keys())
VERSAO_OLLAMA = "0.40.11"


def montar(
    modelos: list[str],
    perguntas_arq,
    execucoes: dict[str, int],
    saida,
    ordem: str = "execucao",
    feitas=(),
    versao_ollama: str = VERSAO_OLLAMA,
):
    """Gera o script Python pronto para envio ao Kaggle com dados e configurações embutidos."""
    dados = {
        "sistema": SISTEMA,
        "ordem": ordem,
        "feitas": sorted(feitas),
        "versao_ollama": versao_ollama,
        "contextos": {c: experimento.esquema(c) for c in experimento.CONTEXTOS},
        "perguntas": [{"id": p["id"], "pergunta": p["pergunta"]} for p in experimento.carregar_perguntas(perguntas_arq)],
        "modelos": [dict(MODELOS[m], tag=m, execucoes=execucoes.get(m, 1)) for m in modelos],
    }
    template = TEMPLATE_KAGGLE.read_text(encoding="utf-8")
    Path(saida).write_text(template.replace("__DADOS__", repr(json.dumps(dados, ensure_ascii=False))), encoding="utf-8")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--saida", required=True)
    parser.add_argument("--perguntas", default=str(RAIZ / "perguntas" / "finais_2026-11-04c.json"))
    parser.add_argument("--modelos", nargs="+", default=MODELOS_PADRAO)
    parser.add_argument("--execucoes", type=int, default=30)
    parser.add_argument("--ordem", choices=["execucao", "contexto"], default="execucao")
    parser.add_argument("--pular", nargs="*", default=[], help="arquivos JSONL de gerações já coletadas")
    parser.add_argument("--versao-ollama", default=VERSAO_OLLAMA)
    args = parser.parse_args()

    hashes_atuais = {c: experimento.hash_contexto(c) for c in experimento.CONTEXTOS}
    feitas = set()
    for padrao in args.pular:
        for caminho in sorted(glob.glob(padrao)):
            with open(caminho, encoding="utf-8") as arquivo:
                for linha in arquivo:
                    reg = json.loads(linha) if linha.strip() else {}
                    if (
                        reg.get("chave")
                        and reg.get("tipo", "geracao") == "geracao"
                        and not reg.get("falha_infra")
                        and not reg.get("erro_api")
                        and reg.get("contexto_hash") in (None, hashes_atuais.get(reg.get("contexto")))
                    ):
                        feitas.add(reg["chave"])

    montar(
        args.modelos,
        args.perguntas,
        {m: args.execucoes for m in args.modelos},
        args.saida,
        args.ordem,
        feitas,
        args.versao_ollama,
    )
    print(f"{args.saida}: {len(args.modelos)} modelos, {args.execucoes} execuções, {len(feitas)} chaves puladas")


if __name__ == "__main__":
    main()
