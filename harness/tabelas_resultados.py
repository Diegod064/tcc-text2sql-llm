"""Gera as tabelas LaTeX de acurácia da Seção 4 (Tabelas 7, 8 e 9 do artigo).

Lê `tabelas/taxa_por_pergunta.csv` e `tabelas/acuracia_por_execucao.csv` (gerados por
`harness/resultados.py`) e grava em `analise/<pasta>/latex/`:
- `tab_pergunta_bruta.tex` (Tabela 7): taxa de acerto por pergunta na camada bruta (B e BD);
- `tab_pergunta_modelada.tex` (Tabela 8): taxa de acerto por pergunta na camada modelada (M e MD);
- `tab_resumo_acuracia.tex` (Tabela 9): média (DP) por modelo e configuração de contexto.

Uso (na raiz do repositório):
    python harness/tabelas_resultados.py --pasta analise/completa_30
"""
import argparse
import csv
import statistics
from collections import defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

FAMILIAS = [
    ("Gemini", [("gemini-3.5-flash-lite", "Flash-Lite"), ("gemini-3.6-flash", "Flash")]),
    ("Gemma 4", [("gemma4:e4b", "E4B"), ("gemma4:26b", "26B")]),
    ("Qwen3.5", [("qwen3.5:4b", "4B"), ("qwen3.5:35b-a3b", "35B")]),
]
NOME_LONGO = {
    "gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite",
    "gemini-3.6-flash": "Gemini 3.6 Flash",
    "gemma4:e4b": "Gemma 4 E4B",
    "gemma4:26b": "Gemma 4 26B-A4B",
    "qwen3.5:4b": "Qwen3.5 4B",
    "qwen3.5:35b-a3b": "Qwen3.5 35B-A3B",
}
MODELOS = [m for _, ms in FAMILIAS for m, _ in ms]
CAMADAS = {"bruta": "bruta", "modelada": "modelada"}
DOCS = [("sem_doc", "Sem documentação"), ("com_doc", "Com documentação")]
CONTEXTOS = [
    ("bruta_sem_doc", "B"),
    ("bruta_com_doc", "BD"),
    ("modelada_sem_doc", "M"),
    ("modelada_com_doc", "MD"),
]


def br(valor: float, casas: int = 0) -> str:
    """Arredonda meio para cima (ABNT NBR 5891) e formata com vírgula decimal."""
    arredondado = Decimal(repr(round(valor, 9))).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)
    return f"{arredondado}".replace(".", ",")


def ler(pasta: Path):
    """Carrega taxas por pergunta e acurácias por execução a partir dos CSVs descritivos."""
    taxa = {}
    with open(pasta / "tabelas" / "taxa_por_pergunta.csv", encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            taxa[(linha["modelo"], linha["pergunta"], linha["contexto"])] = float(linha["taxa"])
    por_exec = defaultdict(list)
    with open(pasta / "tabelas" / "acuracia_por_execucao.csv", encoding="utf-8") as arquivo:
        for linha in csv.DictReader(arquivo):
            por_exec[(linha["modelo"], linha["contexto"])].append(float(linha["acuracia"]))
    perguntas = sorted({p for _, p, _ in taxa})
    return taxa, por_exec, perguntas


def tabelona(camada: str, taxa: dict, por_exec: dict, perguntas: list[str], n_exec: int) -> str:
    """Monta a tabela LaTeX por pergunta para uma camada, com coluna de média dos seis modelos."""
    siglas = {"bruta": ("B", "BD"), "modelada": ("M", "MD")}[camada]
    rotulo_curto = {
        "gemini-3.5-flash-lite": "Lite",
        "gemini-3.6-flash": "Flash",
        "gemma4:e4b": "E4B",
        "gemma4:26b": "26B",
        "qwen3.5:4b": "4B",
        "qwen3.5:35b-a3b": "35B",
    }
    linhas_tex = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Taxa de acerto por pergunta na camada " + CAMADAS[camada] + r" (\% das " + str(n_exec) + r" execuções).}",
        r"\label{tab:pergunta_" + camada + "}",
        r"\scriptsize\renewcommand{\arraystretch}{0.88}",
        r"\setlength{\tabcolsep}{2.4pt}",
        r"\begin{tabular}{lccccccc|ccccccc}",
        r"\hline",
        r"\multirow{3}{*}{Perg.} & "
        + " & ".join(
            r"\multicolumn{7}{c" + ("|" if i == 0 else "") + "}{" + nome + " (" + siglas[i] + ")}"
            for i, (_, nome) in enumerate(DOCS)
        )
        + r" \\",
        r"\cline{2-15}",
    ]
    grupo = " & ".join(r"\multicolumn{2}{c}{" + fam + "}" for fam, _ in FAMILIAS) + r" & \multirow{2}{*}{\textit{Méd.}}"
    linhas_tex.append(" & " + grupo + " & " + grupo + r" \\")
    linhas_tex.append(r"\cline{2-3}\cline{4-5}\cline{6-7}\cline{9-10}\cline{11-12}\cline{13-14}")
    nomes = " & ".join(rotulo_curto[m] for m in MODELOS)
    linhas_tex.append(" & " + nomes + " & & " + nomes + r" & \\")
    linhas_tex.append(r"\hline")

    for pid in perguntas:
        celulas = []
        for doc_cod, _ in DOCS:
            ctx = f"{camada}_{doc_cod}"
            valores = [taxa[(m, pid, ctx)] for m in MODELOS]
            celulas += [br(x) for x in valores] + [r"\textit{" + br(statistics.mean(valores), 1) + "}"]
        linhas_tex.append(pid + " & " + " & ".join(celulas) + r" \\")
    linhas_tex.append(r"\hline")

    medias, dps = [], []
    for doc_cod, _ in DOCS:
        ctx = f"{camada}_{doc_cod}"
        ms = [statistics.mean(por_exec[(m, ctx)]) for m in MODELOS]
        medias += [br(x, 1) for x in ms] + [r"\textit{" + br(statistics.mean(ms), 1) + "}"]
        dps += ["(" + br(statistics.stdev(por_exec[(m, ctx)]), 1) + ")" for m in MODELOS] + ["--"]
    linhas_tex.append(r"Média & " + " & ".join(medias) + r" \\")
    linhas_tex.append(r"(DP) & " + " & ".join(dps) + r" \\")

    if camada == "modelada":
        linhas_tex += [
            r"\hline",
            r"\end{tabular}",
            r"\par\smallskip\parbox{\linewidth}{\footnotesize Nota: $n = 24$ perguntas. Leitura igual à da Tabela~\ref{tab:pergunta_bruta}.\\Fonte: Autoria própria.}",
            r"\end{table}",
        ]
        return "\n".join(linhas_tex) + "\n"

    linhas_tex += [
        r"\hline",
        r"\end{tabular}",
        r"\par\smallskip\parbox{\linewidth}{\footnotesize Nota: $n = 24$ perguntas. Cada célula é a porcentagem das "
        + str(n_exec)
        + r" execuções em que a consulta gerada devolveu o mesmo resultado do gabarito, arredondada. "
        r"A coluna \textit{Méd.} traz a média simples dos seis modelos em cada pergunta. "
        r"Nas duas últimas linhas, a média e o desvio padrão (DP) da acurácia de execução, isto é, da porcentagem "
        r"das 24 perguntas acertadas em cada execução, calculados entre as " + str(n_exec) + r" execuções. "
        r"Lite = Gemini 3.5 Flash-Lite; Flash = Gemini 3.6 Flash. "
        r"Os enunciados das perguntas estão no Apêndice~\ref{sec:anexo_perguntas}.\\Fonte: Autoria própria.}",
        r"\end{table}",
    ]
    return "\n".join(linhas_tex) + "\n"


def resumo(por_exec: dict, n_exec: int) -> str:
    """Monta a tabela LaTeX de resumo média (DP), destacando em negrito o melhor valor por modelo."""
    linhas_tex = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Acurácia de execução por modelo e configuração de contexto: média (desvio padrão) entre as "
        + str(n_exec)
        + r" execuções, em \%.}",
        r"\label{tab:resumo_acuracia}",
        r"\footnotesize",
        r"\setlength{\tabcolsep}{4pt}",
        r"\begin{tabular}{llcccc}",
        r"\hline",
        r"\multirow{2}{*}{Família} & \multirow{2}{*}{Modelo} & \multicolumn{2}{c}{Bruta} & \multicolumn{2}{c}{Modelada} \\",
        r"\cline{3-6}",
        r" & & Sem doc. (B) & Com doc. (BD) & Sem doc. (M) & Com doc. (MD) \\",
        r"\hline",
    ]
    for fam, ms in FAMILIAS:
        for i, (modelo, _) in enumerate(ms):
            medias = [statistics.mean(por_exec[(modelo, ctx)]) for ctx, _ in CONTEXTOS]
            maior = br(max(medias), 1)
            celulas = []
            for (ctx, _), media_val in zip(CONTEXTOS, medias):
                texto = br(media_val, 1) + " (" + br(statistics.stdev(por_exec[(modelo, ctx)]), 1) + ")"
                celulas.append(r"\textbf{" + texto + "}" if br(media_val, 1) == maior else texto)
            prefixo_fam = r"\multirow{2}{*}{" + fam + "}" if i == 0 else ""
            linhas_tex.append(prefixo_fam + " & " + NOME_LONGO[modelo] + " & " + " & ".join(celulas) + r" \\")
        linhas_tex.append(r"\hline")
    linhas_tex += [
        r"\end{tabular}",
        r"\par\vspace{2pt}\parbox{\linewidth}{\footnotesize Nota: Em negrito, o maior desempenho de cada modelo entre as quatro configurações.\\Fonte: Autoria própria.}",
        r"\end{table}",
    ]
    return "\n".join(linhas_tex) + "\n"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--pasta", default="analise/completa_30")
    args = parser.parse_args()

    pasta = Path(args.pasta)
    taxa, por_exec, perguntas = ler(pasta)
    n_exec = len(next(iter(por_exec.values())))
    assert all(len(v) == n_exec for v in por_exec.values()), "número de execuções diferente entre células"
    assert len(perguntas) == 24

    destino = pasta / "latex"
    destino.mkdir(exist_ok=True)
    for camada in CAMADAS:
        (destino / f"tab_pergunta_{camada}.tex").write_text(
            tabelona(camada, taxa, por_exec, perguntas, n_exec), encoding="utf-8", newline="\n"
        )
    (destino / "tab_resumo_acuracia.tex").write_text(resumo(por_exec, n_exec), encoding="utf-8", newline="\n")
    print("tabelas em", destino, "| execuções:", n_exec)


if __name__ == "__main__":
    main()
