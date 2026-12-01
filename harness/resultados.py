"""Resultados descritivos da rodada principal: tabelas e figuras por modelo e por contexto.

Definições:
- Acurácia de uma execução: proporção de acertos nas 24 perguntas daquela execução (por modelo × contexto);
- Média e desvio padrão (DP): média e desvio padrão amostral (n - 1) entre as execuções 1..N;
- Taxa por pergunta: porcentagem de acertos da pergunta nas N execuções.

Gera em `--saida` (padrão `analise/completa_30`):
- `tabelas/`: `acuracia_modelo_contexto.{csv,md}`, `acuracia_por_execucao.csv`, `taxa_por_pergunta.csv`,
  `consistencia_por_pergunta.csv` e `cobertura.csv`;
- `figuras/`: `barras_acuracia.png` (Figura 4 do artigo).

Uso (na raiz do repositório):
    python harness/resultados.py
"""
import argparse
import glob
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

MODELOS = [  # ordem fixa: família, menor -> maior
    ("gemini-3.5-flash-lite", "Gemini 3.5 Flash-Lite"),
    ("gemini-3.6-flash", "Gemini 3.6 Flash"),
    ("gemma4:e4b", "Gemma 4 E4B"),
    ("gemma4:26b", "Gemma 4 26B-A4B"),
    ("qwen3.5:4b", "Qwen3.5 4B"),
    ("qwen3.5:35b-a3b", "Qwen3.5 35B-A3B"),
]
CONTEXTOS = [  # ordem fixa do desenho fatorial 2x2
    ("bruta_sem_doc", "B", "Bruta sem doc."),
    ("bruta_com_doc", "BD", "Bruta com doc."),
    ("modelada_sem_doc", "M", "Modelada sem doc."),
    ("modelada_com_doc", "MD", "Modelada com doc."),
]

# Paleta categórica em fundo branco acompanhada de legenda e tabelas CSV/Markdown
COR_CTX = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
TINTA, TINTA2, MUDA, GRADE, EIXO = "#0b0b0b", "#52514e", "#898781", "#e1e0d9", "#c3c2b7"

plt.rcParams.update({
    "figure.facecolor": "white",
    "axes.facecolor": "white",
    "savefig.facecolor": "white",
    "font.size": 10,
    "axes.edgecolor": EIXO,
    "axes.labelcolor": TINTA2,
    "xtick.color": TINTA2,
    "ytick.color": TINTA2,
    "text.color": TINTA,
    "axes.titlesize": 11,
    "axes.titleweight": "bold",
})


def ler_jsonl(padroes: list[str]):
    """Itera sobre todos os registros JSONL correspondentes aos padrões glob informados."""
    for padrao in padroes:
        arquivos = sorted(glob.glob(padrao))
        if not arquivos:
            sys.exit(f"nenhum arquivo para {padrao}")
        for caminho in arquivos:
            with open(caminho, encoding="utf-8") as arquivo:
                for linha in arquivo:
                    if linha.strip():
                        yield json.loads(linha)


def carregar(args) -> pd.DataFrame:
    """Cruza gerações válidas e avaliações em um DataFrame por resposta."""
    chaves = {
        reg["chave"]
        for reg in ler_jsonl(args.geracoes)
        if reg.get("chave") and reg.get("tipo", "geracao") == "geracao" and not reg.get("erro_api")
    }
    avaliacoes = {}
    for reg in ler_jsonl(args.avaliacoes):
        if reg.get("chave") and not reg.get("falha_infra"):
            avaliacoes[reg["chave"]] = reg

    modelos_validos = dict(MODELOS)
    linhas = []
    for chave in chaves:
        modelo, pergunta, contexto, execucao_str = chave.split("|")
        execucao = int(execucao_str)
        if execucao > args.execucoes or modelo not in modelos_validos:
            continue
        av = avaliacoes.get(chave)
        linhas.append(
            dict(
                modelo=modelo,
                pergunta=pergunta,
                contexto=contexto,
                execucao=execucao,
                avaliada=av is not None,
                acerto=(int(bool(av.get("acerto"))) if av else np.nan),
                colunas_reordenadas=bool(av and av.get("colunas_reordenadas")),
            )
        )
    return pd.DataFrame(linhas)


def cobertura(dados: pd.DataFrame, perguntas: list[str], n_exec: int) -> pd.DataFrame:
    """Confere se todas as células (modelo × contexto) possuem o número esperado de avaliações."""
    esperado = len(perguntas) * n_exec
    contagem = dados[dados.avaliada].groupby(["modelo", "contexto"]).size().rename("avaliadas").reset_index()
    base = pd.DataFrame([(m, c) for m, _ in MODELOS for c, _, _ in CONTEXTOS], columns=["modelo", "contexto"])
    tabela = base.merge(contagem, how="left").fillna({"avaliadas": 0})
    tabela["esperadas"] = esperado
    tabela["completa"] = tabela.avaliadas == esperado
    return tabela


def br(valor: float, casas: int = 1, sinal: bool = False) -> str:
    """Formata um número no padrão decimal brasileiro (vírgula)."""
    return (f"{valor:+.{casas}f}" if sinal else f"{valor:.{casas}f}").replace(".", ",")


def tabela_md(df: pd.DataFrame, fmt: str = "{:.1f}") -> str:
    """Converte um DataFrame em tabela Markdown simples."""
    cabecalho = "| " + " | ".join(df.columns) + " |\n|" + "---|" * len(df.columns) + "\n"
    corpo = ""
    for _, linha in df.iterrows():
        celulas = [
            fmt.format(v) if isinstance(v, (float, np.floating)) and not pd.isna(v) else ("—" if pd.isna(v) else str(v))
            for v in linha
        ]
        corpo += "| " + " | ".join(celulas) + " |\n"
    return cabecalho + corpo


def gerar_figura_barras(med: pd.DataFrame, dp: pd.DataFrame, n_exec: int, out: Path):
    """Gera o gráfico de barras agrupadas com desvio padrão (Figura 4 do artigo)."""
    nome_modelo = dict(MODELOS)
    nome_ctx = {c: n for c, _, n in CONTEXTOS}

    fig, ax = plt.subplots(figsize=(10, 4.6))
    pos_x = np.arange(len(med.index))
    largura = 0.2
    for idx, ctx in enumerate(med.columns):
        ax.bar(pos_x + (idx - 1.5) * largura, med[ctx], largura * 0.92, color=COR_CTX[idx], label=nome_ctx[ctx], zorder=2)
        ax.errorbar(
            pos_x + (idx - 1.5) * largura,
            med[ctx],
            yerr=dp[ctx],
            fmt="none",
            ecolor=TINTA2,
            elinewidth=1,
            capsize=2,
            zorder=3,
        )
    ax.set_xticks(pos_x, [nome_modelo[m] for m in med.index])
    ax.set_ylim(0, 105)
    ax.set_ylabel("Acurácia de execução (%)")
    ax.yaxis.grid(True, color=GRADE, linewidth=0.8, zorder=0)
    ax.set_axisbelow(True)
    for lado in ("top", "right", "left"):
        ax.spines[lado].set_visible(False)
    ax.tick_params(axis="y", length=0)
    ax.legend(ncol=4, frameon=False, loc="upper center", bbox_to_anchor=(0.5, 1.12))
    ax.set_title(f"Acurácia por modelo e contexto (média ± DP, execuções 1–{n_exec})", pad=28)
    fig.tight_layout()
    fig.savefig(out / "figuras" / "barras_acuracia.png", dpi=200)
    plt.close(fig)


def main():
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument(
        "--geracoes",
        nargs="+",
        default=["experimentos/rodada_principal/geracoes_*.jsonl"],
    )
    parser.add_argument(
        "--avaliacoes",
        nargs="+",
        default=["experimentos/rodada_principal/avaliacoes.jsonl"],
    )
    parser.add_argument("--perguntas", default="perguntas/finais_2026-11-04c.json")
    parser.add_argument("--execucoes", type=int, default=30, help="usa as execuções 1..N")
    parser.add_argument("--saida", default="analise/completa_30")
    parser.add_argument("--permitir-incompleto", action="store_true")
    args = parser.parse_args()

    with open(args.perguntas, encoding="utf-8") as arq_perg:
        perguntas = [q["id"] for q in json.load(arq_perg)]

    dados = carregar(args)
    out = Path(args.saida)
    (out / "tabelas").mkdir(parents=True, exist_ok=True)
    (out / "figuras").mkdir(parents=True, exist_ok=True)

    cob = cobertura(dados, perguntas, args.execucoes)
    cob.to_csv(out / "tabelas" / "cobertura.csv", index=False, lineterminator="\n")
    if not cob.completa.all():
        print("células incompletas:\n" + cob[~cob.completa].to_string(index=False))
        if not args.permitir_incompleto:
            sys.exit("pare: há células incompletas (veja tabelas/cobertura.csv) ou use --permitir-incompleto")
    dados = dados[dados.avaliada]

    nome_modelo = dict(MODELOS)
    sigla_ctx = {c: s for c, s, _ in CONTEXTOS}

    # 1) Acurácia por execução -> média e DP por modelo x contexto
    por_exec = dados.groupby(["modelo", "contexto", "execucao"]).acerto.mean().mul(100).rename("acuracia").reset_index()
    por_exec.to_csv(out / "tabelas" / "acuracia_por_execucao.csv", index=False, lineterminator="\n")
    resumo = (
        por_exec.groupby(["modelo", "contexto"])
        .acuracia.agg(media="mean", dp="std", minimo="min", maximo="max", n_execucoes="count")
        .reset_index()
    )
    resumo.to_csv(out / "tabelas" / "acuracia_modelo_contexto.csv", index=False, lineterminator="\n")

    med = resumo.pivot(index="modelo", columns="contexto", values="media").reindex([m for m, _ in MODELOS])[[c for c, _, _ in CONTEXTOS]]
    dp = resumo.pivot(index="modelo", columns="contexto", values="dp").reindex(med.index)[med.columns]
    tabela_resumo = pd.DataFrame({"Modelo": [nome_modelo[m] for m in med.index]})
    for ctx in med.columns:
        tabela_resumo[sigla_ctx[ctx]] = [f"{br(x)} ± {br(s)}" for x, s in zip(med[ctx], dp[ctx])]
    tabela_resumo["MD − B"] = [br(x, sinal=True) for x in (med["modelada_com_doc"] - med["bruta_sem_doc"])]
    nota = (
        f"Acurácia de execução (%), média ± desvio padrão entre as execuções 1–{args.execucoes} "
        f"(cada execução: acertos nas {len(perguntas)} perguntas). B = bruta sem documentação; BD = bruta com; "
        f"M = modelada sem; MD = modelada com.\n\n"
    )
    (out / "tabelas" / "acuracia_modelo_contexto.md").write_text(nota + tabela_md(tabela_resumo), encoding="utf-8", newline="\n")

    # 2) Taxa de acerto e consistência por pergunta
    taxa = dados.groupby(["modelo", "pergunta", "contexto"]).acerto.mean().mul(100).rename("taxa").reset_index()
    taxa.to_csv(out / "tabelas" / "taxa_por_pergunta.csv", index=False, lineterminator="\n")
    consistencia = (
        taxa.assign(unanime=taxa.taxa.isin([0, 100]))
        .groupby(["modelo", "contexto"])
        .unanime.mean()
        .mul(100)
        .rename("perc_perguntas_unanimes")
        .reset_index()
    )
    consistencia.to_csv(out / "tabelas" / "consistencia_por_pergunta.csv", index=False, lineterminator="\n")

    # 3) Figura descritiva (Figura 4 do artigo)
    gerar_figura_barras(med, dp, args.execucoes, out)

    print((out / "tabelas" / "acuracia_modelo_contexto.md").read_text(encoding="utf-8"))
    print(f"tabelas e figuras em {out}/")


if __name__ == "__main__":
    main()
