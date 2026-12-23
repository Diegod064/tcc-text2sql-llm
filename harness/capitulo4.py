"""Números, tabelas LaTeX e figura de tipos de resposta das Seções 4 e 5 do artigo (17.280 respostas avaliadas).

Gera em `analise/completa_30/`:
- `latex/tab_caracteristicas.tex` (Tabela 10): taxa média por número de tabelas e tipo de pergunta;
- `latex/tab_erros.tex` (Tabela 11): distribuição dos tipos de erro por contexto (`harness/tipos_erro.py`);
- `latex/tab_tempo_custo.tex` (Tabela 12): mediana do tempo e custo estimado por mil respostas e por mil acertos;
- `latex/tab_familias.tex` (Tabela 13): comparação dentro da família (QP4 e QP5);
- `figuras/tipos_erro.{png,pdf}` (Figura 5): distribuição de tipos de resposta por modelo e contexto;
- `capitulo4_numeros.json`: resumo numérico estruturado usado na conferência do texto.

Método de custo:
- Gemini: tokens de entrada e saída × tarifa padrão da API (`harness/precos.py`, sem desconto de cache);
- Modelos abertos: tempo de geração sem carga (`parede_s - carga_s`) × US$ 0,936606/h
  (2 GPUs T4 a US$ 0,35/h cada + n1-highmem-4 a US$ 0,236606/h no Google Cloud).

Uso (na raiz do repositório):
    python harness/capitulo4.py

Para analisar outra coleta completa, defina `TCC_RODADA` (pasta com as gerações e avaliações) e
`TCC_ANALISE` (pasta de saída); sem elas, valem as pastas da rodada do artigo.
"""
import glob
import json
import os
import statistics as st
import sys
from collections import Counter, defaultdict
from decimal import Decimal, ROUND_HALF_UP
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

sys.path.insert(0, str(Path(__file__).parent))
import precos  # noqa: E402
import tipos_erro  # noqa: E402

RP = os.environ.get("TCC_RODADA", "experimentos/rodada_principal").rstrip("/\\") + "/"
SAIDA = Path(os.environ.get("TCC_ANALISE", "analise/completa_30"))
N_EXEC = 30
PRECO_MAQUINA_H = 2 * 0.35 + 0.236606

FAMILIAS = [
    ("Gemini", "gemini-3.5-flash-lite", "gemini-3.6-flash"),
    ("Gemma 4", "gemma4:e4b", "gemma4:26b"),
    ("Qwen3.5", "qwen3.5:4b", "qwen3.5:35b-a3b"),
]
NOME = {
    "gemini-3.5-flash-lite": "Gemini 3.5 Flash-Lite",
    "gemini-3.6-flash": "Gemini 3.6 Flash",
    "gemma4:e4b": "Gemma 4 E4B",
    "gemma4:26b": "Gemma 4 26B-A4B",
    "qwen3.5:4b": "Qwen3.5 4B",
    "qwen3.5:35b-a3b": "Qwen3.5 35B-A3B",
}
MODELOS = [m for _, menor, maior in FAMILIAS for m in (menor, maior)]
CTX = ["bruta_sem_doc", "bruta_com_doc", "modelada_sem_doc", "modelada_com_doc"]
SIG = dict(zip(CTX, ["B", "BD", "M", "MD"]))
SIG_INV = {sigla: ctx for ctx, sigla in SIG.items()}
TIPOS_ERRO = [
    "Resultado diferente",
    "Erro de esquema",
    "Erro de dialeto",
    "Erro de lógica",
    "SQL ausente ou malformado",
]


def arred(valor: float, casas: int = 1) -> Decimal:
    """Arredonda meio para cima (ABNT NBR 5891), evitando ruído de ponto flutuante."""
    return Decimal(repr(round(valor, 9))).quantize(Decimal(1).scaleb(-casas), rounding=ROUND_HALF_UP)


def br(valor: float, casas: int = 1) -> str:
    """Formata um número arredondado com vírgula decimal."""
    return f"{arred(valor, casas)}".replace(".", ",")


def sinal(valor: float, casas: int = 1) -> str:
    """Formata uma diferença em pontos percentuais com sinal (+ / $-$ para LaTeX)."""
    dec = arred(valor, casas)
    if dec == 0:
        return f"{abs(dec)}".replace(".", ",")
    texto = f"+{dec}" if dec > 0 else f"{dec}"
    return texto.replace(".", ",").replace("-", "$-$")


def carregar():
    """Carrega as 17.280 gerações válidas, suas avaliações e o arquivo das 24 perguntas."""
    geracoes = {}
    for caminho in sorted(glob.glob(RP + "geracoes_*.jsonl")):
        with open(caminho, encoding="utf-8") as arquivo:
            for linha in arquivo:
                reg = json.loads(linha)
                if (
                    reg.get("tipo", "geracao") != "geracao"
                    or reg.get("erro_api")
                    or reg["modelo"] not in MODELOS
                    or reg["execucao"] > N_EXEC
                ):
                    continue
                geracoes.setdefault(reg["chave"], reg)

    avaliacoes = {}
    with open(RP + "avaliacoes.jsonl", encoding="utf-8") as arquivo:
        for linha in arquivo:
            reg = json.loads(linha)
            if not reg.get("falha_infra"):
                avaliacoes[reg["chave"]] = reg

    assert len(geracoes) == 6 * 24 * 4 * N_EXEC, len(geracoes)
    assert all(chave in avaliacoes for chave in geracoes)

    with open("perguntas/finais_2026-11-04c.json", encoding="utf-8") as arquivo:
        perguntas = {q["id"]: q for q in json.load(arquivo)}
    return geracoes, avaliacoes, perguntas


def calcular_acuracia(geracoes: dict, avaliacoes: dict):
    """Calcula acertos por execução, média e desvio padrão por `(modelo, contexto)`."""
    acertos_exec = defaultdict(lambda: defaultdict(int))
    for chave, geracao in geracoes.items():
        acertos_exec[(geracao["modelo"], geracao["contexto"])][geracao["execucao"]] += bool(avaliacoes[chave].get("acerto"))
    media = {mc: st.mean(100 * v / 24 for v in execs.values()) for mc, execs in acertos_exec.items()}
    dp = {mc: st.stdev(100 * v / 24 for v in execs.values()) for mc, execs in acertos_exec.items()}
    assert all(len(execs) == N_EXEC for execs in acertos_exec.values())
    return acertos_exec, media, dp


def calcular_efeitos(media: dict) -> dict:
    """Calcula as diferenças de acurácia média entre configurações de contexto por modelo."""
    efeitos = {}
    for _, menor, maior in FAMILIAS:
        for modelo in (menor, maior):
            efeitos[modelo] = dict(
                doc_b=media[(modelo, SIG_INV["BD"])] - media[(modelo, SIG_INV["B"])],
                doc_m=media[(modelo, SIG_INV["MD"])] - media[(modelo, SIG_INV["M"])],
                cam_s=media[(modelo, SIG_INV["M"])] - media[(modelo, SIG_INV["B"])],
                cam_c=media[(modelo, SIG_INV["MD"])] - media[(modelo, SIG_INV["BD"])],
                total=media[(modelo, SIG_INV["MD"])] - media[(modelo, SIG_INV["B"])],
            )
    return efeitos


def gerar_tabela_familias(media: dict, dp: dict, efeitos: dict, out: Path) -> dict:
    """Gera `tab_familias.tex` (Tabela 13: QP4 e QP5) e devolve o resumo numérico."""
    linhas = []
    resumo_familias = {}
    for fam, menor, maior in FAMILIAS:
        mu_menor_md = media[(menor, SIG_INV["MD"])]
        mu_maior_b = media[(maior, SIG_INV["B"])]
        mu_menor_b = media[(menor, SIG_INV["B"])]
        mu_maior_md = media[(maior, SIG_INV["MD"])]
        h4 = mu_menor_md - mu_maior_b
        porte_b = mu_maior_b - mu_menor_b
        porte_md = mu_maior_md - mu_menor_md
        g_menor, g_maior = efeitos[menor]["total"], efeitos[maior]["total"]

        resumo_familias[fam] = dict(
            menor_md=round(mu_menor_md, 2),
            dp_menor_md=round(dp[(menor, "modelada_com_doc")], 2),
            maior_b=round(mu_maior_b, 2),
            dp_maior_b=round(dp[(maior, "bruta_sem_doc")], 2),
            h4=round(h4, 2),
            ganho_porte_b=round(porte_b, 2),
            ganho_porte_md=round(porte_md, 2),
            ganho_dados_menor=round(g_menor, 2),
            ganho_dados_maior=round(g_maior, 2),
            h5=round(g_menor - g_maior, 2),
        )
        cel_menor = f"{br(mu_menor_md)} ({br(dp[(menor, 'modelada_com_doc')])})"
        cel_maior = f"{br(mu_maior_b)} ({br(dp[(maior, 'bruta_sem_doc')])})"
        linhas.append(f"{fam} & {cel_menor} & {cel_maior} & {sinal(h4)} & {sinal(porte_b)} & {sinal(g_menor)} & {sinal(g_maior)} \\\\")

    tabela = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Comparação dentro de cada família: modelo menor com os dados preparados (MD) e modelo maior com os dados brutos (B).}",
        r"\label{tab:familias}",
        r"\footnotesize",
        r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{lcccccc}",
        r"\hline",
        r"\multirow{2}{*}{Família} & Menor em MD & Maior em B & Diferença & Ganho do maior & \multicolumn{2}{c}{Ganho (MD $-$ B)} \\",
        r"\cline{6-7}",
        r" & média (DP) & média (DP) & (QP4) & em B & menor & maior \\",
        r"\hline",
    ] + linhas + [
        r"\hline",
        r"\end{tabular}",
        r"\par\smallskip\parbox{\linewidth}{\footnotesize Nota: Acurácia em \%; diferenças em pontos percentuais, calculadas antes do arredondamento. No Gemini, ``menor'' é o Flash-Lite e ``maior'' é o Flash, categorias do fornecedor, e não número de parâmetros. Diferença (QP4): menor em MD menos maior em B. Ganho do maior em B: maior em B menos menor em B. Ganho (MD $-$ B): ganho da preparação dos dados no menor e no maior (QP5).\\Fonte: Autoria própria.}",
        r"\end{table}",
    ]
    (out / "tab_familias.tex").write_text("\n".join(tabela) + "\n", encoding="utf-8", newline="\n")
    return resumo_familias


def gerar_tabela_caracteristicas(geracoes: dict, avaliacoes: dict, perguntas: dict, out: Path):
    """Gera `tab_caracteristicas.tex` (Tabela 10) e devolve os resumos por grupo e por pergunta."""
    acertos_por_celula = defaultdict(list)
    for chave, geracao in geracoes.items():
        acertos_por_celula[(geracao["modelo"], geracao["contexto"], geracao["pergunta"])].append(
            bool(avaliacoes[chave].get("acerto"))
        )
    taxas = {k: 100 * sum(v) / len(v) for k, v in acertos_por_celula.items()}
    grupos = [
        ("Até 4 tabelas", lambda q: q["n_tabelas_bruta"] <= 4),
        ("Mais de 4 tabelas", lambda q: q["n_tabelas_bruta"] > 4),
        ("Relatório", lambda q: q["tipo"] == "relatorio"),
        ("Indicador", lambda q: q["tipo"] == "indicador"),
    ]
    resumo_car = {}
    linhas = []
    for nome_grupo, filtro in grupos:
        pids = [pid for pid, q in perguntas.items() if filtro(q)]
        valores = {ctx: {m: st.mean(taxas[(m, ctx, pid)] for pid in pids) for m in MODELOS} for ctx in CTX}
        resumo_car[nome_grupo] = {
            "n": len(pids),
            **{SIG[ctx]: {m: round(v, 2) for m, v in valores[ctx].items()} for ctx in CTX},
        }
        linhas.append(r"\multicolumn{5}{l}{\textbf{" + nome_grupo + f" ({len(pids)} perguntas)" + r"}} \\")
        for modelo in MODELOS:
            maior = br(max(valores[ctx][modelo] for ctx in CTX))
            celulas = [
                r"\textbf{" + br(valores[ctx][modelo]) + "}" if br(valores[ctx][modelo]) == maior else br(valores[ctx][modelo])
                for ctx in CTX
            ]
            linhas.append(r"\quad " + NOME[modelo] + " & " + " & ".join(celulas) + r" \\")
        medias_seis = [st.mean(valores[ctx].values()) for ctx in CTX]
        maior_med = br(max(medias_seis))
        linhas.append(
            r"\quad \textit{Média dos seis} & "
            + " & ".join(
                r"\textbf{\textit{" + br(x) + "}}" if br(x) == maior_med else r"\textit{" + br(x) + "}"
                for x in medias_seis
            )
            + r" \\"
        )
        linhas.append(r"\hline")

    tabela = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Taxa de acerto média por característica das perguntas e por modelo (\%).}",
        r"\label{tab:caracteristicas}",
        r"\footnotesize",
        r"\begin{tabular}{lcccc}",
        r"\hline",
        r"Perguntas e modelo & B & BD & M & MD \\",
        r"\hline",
    ] + linhas + [
        r"\end{tabular}",
        r"\par\smallskip\parbox{\linewidth}{\footnotesize Nota: Número de tabelas contado no gabarito da camada bruta. Média simples das taxas de acerto das perguntas de cada grupo; em itálico, a média dos seis modelos; em negrito, o maior valor de cada linha.\\Fonte: Autoria própria.}",
        r"\end{table}",
    ]
    (out / "tab_caracteristicas.tex").write_text("\n".join(tabela) + "\n", encoding="utf-8", newline="\n")

    resumo_perguntas = {
        pid: {SIG[ctx]: round(st.mean(taxas[(m, ctx, pid)] for m in MODELOS), 2) for ctx in CTX}
        for pid in sorted(perguntas)
    }
    return resumo_car, resumo_perguntas


def gerar_tabela_tempo_custo(geracoes: dict, acertos_exec: dict, out: Path):
    """Gera `tab_tempo_custo.tex` (Tabela 12) e devolve os resumos de tempo, custo e extremos."""
    tempos = defaultdict(list)
    custos = defaultdict(float)
    for _, geracao in geracoes.items():
        mc = (geracao["modelo"], geracao["contexto"])
        if geracao["modelo"].startswith("gemini"):
            duracao = geracao["latencia_s"]
            custos[mc] += precos.custo(
                geracao["modelo"],
                geracao["tokens_entrada"],
                geracao["tokens_saida"],
                geracao.get("tokens_raciocinio") or 0,
            )
        else:
            duracao = geracao["parede_s"] - (geracao.get("carga_s") or 0)
            custos[mc] += duracao * PRECO_MAQUINA_H / 3600
        tempos[mc].append(duracao)

    acertos_totais = {mc: sum(execs.values()) for mc, execs in acertos_exec.items()}
    linhas = []
    resumo_tc = {}

    def destacar_menor(celulas: list[str]) -> list[str]:
        menor = min(celulas, key=lambda x: float(x.replace(",", ".")))
        return [r"\textbf{" + x + "}" if x == menor else x for x in celulas]

    for _, menor, maior in FAMILIAS:
        for modelo in (menor, maior):
            for ctx in CTX:
                mc = (modelo, ctx)
                n_resp = len(tempos[mc])
                custo_mil_resp = 1000 * custos[mc] / n_resp
                custo_mil_acertos = 1000 * custos[mc] / acertos_totais[mc] if acertos_totais[mc] else float("inf")
                resumo_tc[f"{modelo}|{ctx}"] = dict(
                    tempo_mediana_s=round(st.median(tempos[mc]), 3),
                    custo_total_usd=round(custos[mc], 4),
                    custo_por_mil_respostas=round(custo_mil_resp, 3),
                    custo_por_mil_acertos=round(custo_mil_acertos, 3),
                    acertos=acertos_totais[mc],
                )
            cel_t = destacar_menor([br(st.median(tempos[(modelo, c)])) for c in CTX])
            cel_r = destacar_menor([br(1000 * custos[(modelo, c)] / len(tempos[(modelo, c)]), 2) for c in CTX])
            cel_a = destacar_menor([br(1000 * custos[(modelo, c)] / acertos_totais[(modelo, c)], 2) for c in CTX])
            linhas.append(f"{NOME[modelo]} & " + " & ".join(cel_t) + " & " + " & ".join(cel_r) + " & " + " & ".join(cel_a) + r" \\")
        linhas.append(r"\hline")

    lentas = sum(t > 60 for ctx in CTX for t in tempos[("gemini-3.6-flash", ctx)])
    n_flash = sum(len(tempos[("gemini-3.6-flash", ctx)]) for ctx in CTX)
    resumo_extremos = {"gemini-3.6-flash_mais_de_60s": lentas, "respostas": n_flash}

    tabela = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Tempo de resposta e custo estimado por modelo e configuração de contexto.}",
        r"\label{tab:tempo_custo}",
        r"\scriptsize",
        r"\setlength{\tabcolsep}{3pt}",
        r"\begin{tabular}{lcccc|cccc|cccc}",
        r"\hline",
        r"\multirow{2}{*}{Modelo} & \multicolumn{4}{c|}{Tempo de resposta (s, mediana)} & \multicolumn{4}{c|}{US\$ por mil respostas} & \multicolumn{4}{c}{US\$ por mil acertos} \\",
        r"\cline{2-13}",
        r" & B & BD & M & MD & B & BD & M & MD & B & BD & M & MD \\",
        r"\hline",
    ] + linhas + [
        r"\end{tabular}",
        r"\par\smallskip\parbox{\linewidth}{\footnotesize Nota: Tempo: mediana por resposta, e não média, porque há valores extremos: "
        + f"{lentas} das {n_flash:,}".replace(",", ".")
        + r" respostas do Gemini 3.6 Flash levaram mais de um minuto. Custo: soma do custo das respostas dividida pelo número de respostas ou de acertos, pelo método da Seção~\ref{sec:metricas}. Gemini, por milhão de \textit{tokens} de entrada e de saída (24/11/2026): US\$ 0,30 e 2,50 no 3.5 Flash-Lite; US\$ 1,50 e 7,50 no 3.6 Flash. Abertos: US\$ 0,94 por hora de máquina equivalente. Os valores dos dois grupos não são comparáveis entre si. Em negrito, o menor valor de cada modelo em cada bloco.\\Fonte: Autoria própria.}",
        r"\end{table}",
    ]
    (out / "tab_tempo_custo.tex").write_text("\n".join(tabela) + "\n", encoding="utf-8", newline="\n")
    return resumo_tc, resumo_extremos


def gerar_tabela_e_figura_erros(geracoes: dict, avaliacoes: dict, out: Path):
    """Gera `tab_erros.tex` (Tabela 11) e `figuras/tipos_erro.{png,pdf}` (Figura 5)."""
    tipos_ctx = Counter()
    tipos_mc = defaultdict(Counter)
    for chave, geracao in geracoes.items():
        categoria = tipos_erro.tipo(avaliacoes[chave])
        tipos_ctx[(geracao["contexto"], categoria)] += 1
        tipos_mc[(geracao["modelo"], geracao["contexto"])][categoria] += 1

    resumo_ctx = {SIG[c]: {t: tipos_ctx[(c, t)] for t in ["Acerto"] + TIPOS_ERRO} for c in CTX}
    resumo_mc = {f"{m}|{c}": dict(tipos_mc[(m, c)]) for m in MODELOS for c in CTX}

    linhas = []
    for categoria in TIPOS_ERRO:
        celulas = []
        for ctx in CTX:
            n_err = sum(tipos_ctx[(ctx, x)] for x in TIPOS_ERRO)
            celulas.append(f"{tipos_ctx[(ctx, categoria)]:,}".replace(",", ".") + f" ({br(100 * tipos_ctx[(ctx, categoria)] / n_err)})")
        linhas.append(f"{categoria} & " + " & ".join(celulas) + r" \\")
    totais = [f"{sum(tipos_ctx[(ctx, x)] for x in TIPOS_ERRO):,}".replace(",", ".") for ctx in CTX]

    tabela = [
        r"\begin{table}[H]",
        r"\centering",
        r"\caption{Tipos de erro por configuração de contexto, nos seis modelos: quantidade e \% dos erros do contexto.}",
        r"\label{tab:erros}",
        r"\small",
        r"\setlength{\tabcolsep}{4pt}",
        r"\begin{tabular}{lcccc}",
        r"\hline",
        r"Tipo de erro & B & BD & M & MD \\",
        r"\hline",
    ] + linhas + [
        r"\hline",
        r"Total de erros & " + " & ".join(totais) + r" \\",
        r"\hline",
        r"\end{tabular}",
        r"\par\smallskip\parbox{\linewidth}{\footnotesize Nota: Classificação automática pela mensagem de erro do Databricks e pelo SQL gerado, conferida em amostra estratificada de 40 erros, oito por tipo (38 concordâncias). Cada contexto tem 4.320 respostas.\\Fonte: Autoria própria.}",
        r"\end{table}",
    ]
    (out / "tab_erros.tex").write_text("\n".join(tabela) + "\n", encoding="utf-8", newline="\n")

    # Figura 5: grade 2 × 3 (modelos menores na linha superior, maiores na inferior)
    cores = {
        "Acerto": "#d9d8d2",
        "Resultado diferente": "#2a78d6",
        "Erro de esquema": "#eb6834",
        "Erro de dialeto": "#1baf7a",
        "Erro de lógica": "#eda100",
        "SQL ausente ou malformado": "#e87ba4",
    }
    plt.rcParams.update({
        "font.size": 12,
        "axes.edgecolor": "#8a8984",
        "axes.labelcolor": "#52514e",
        "xtick.color": "#52514e",
        "ytick.color": "#52514e",
        "figure.facecolor": "white",
        "axes.facecolor": "white",
    })
    fig, axs = plt.subplots(2, 3, figsize=(10, 7.2), sharey=True)
    for col_idx, (_, menor, maior) in enumerate(FAMILIAS):
        for row_idx, modelo in enumerate((menor, maior)):
            ax = axs[row_idx][col_idx]
            base = [0] * 4
            for categoria in ["Acerto"] + TIPOS_ERRO:
                valores = [100 * tipos_mc[(modelo, c)][categoria] / 720 for c in CTX]
                ax.bar(range(4), valores, bottom=base, color=cores[categoria], width=0.75, edgecolor="white", linewidth=0.8, label=categoria)
                base = [b + x for b, x in zip(base, valores)]
            ax.set_xticks(range(4), [SIG[c] for c in CTX])
            ax.set_title(NOME[modelo], fontsize=12.5, color="#0b0b0b")
            ax.spines[["top", "right"]].set_visible(False)
            ax.set_ylim(0, 100)
            ax.yaxis.grid(True, color="#ecebe6", linewidth=0.8)
            ax.set_axisbelow(True)
    axs[0][0].set_ylabel("Menor\n% das respostas")
    axs[1][0].set_ylabel("Maior\n% das respostas")
    handles, labels = axs[0][0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="lower center", ncol=3, frameon=False, fontsize=11.5, bbox_to_anchor=(0.5, 0.0))
    fig.tight_layout(rect=(0, 0.1, 1, 1))
    (SAIDA / "figuras").mkdir(exist_ok=True)
    fig.savefig(SAIDA / "figuras" / "tipos_erro.png", dpi=200)
    fig.savefig(SAIDA / "figuras" / "tipos_erro.pdf")
    plt.close(fig)

    return resumo_ctx, resumo_mc


def main():
    geracoes, avaliacoes, perguntas = carregar()
    out = SAIDA / "latex"
    out.mkdir(parents=True, exist_ok=True)

    numeros = {}
    acertos_exec, media, dp = calcular_acuracia(geracoes, avaliacoes)
    numeros["acuracia"] = {f"{m}|{c}": [round(media[(m, c)], 2), round(dp[(m, c)], 2)] for m in MODELOS for c in CTX}

    efeitos = calcular_efeitos(media)
    numeros["efeitos"] = {m: {k: round(v, 2) for k, v in d.items()} for m, d in efeitos.items()}
    numeros["familias"] = gerar_tabela_familias(media, dp, efeitos, out)

    resumo_car, resumo_perguntas = gerar_tabela_caracteristicas(geracoes, avaliacoes, perguntas, out)
    numeros["caracteristicas"] = resumo_car
    numeros["perguntas"] = resumo_perguntas

    resumo_tc, resumo_extremos = gerar_tabela_tempo_custo(geracoes, acertos_exec, out)
    numeros["tempo_custo"] = resumo_tc
    numeros["tempo_extremos"] = resumo_extremos

    resumo_ctx, resumo_mc = gerar_tabela_e_figura_erros(geracoes, avaliacoes, out)
    numeros["tipos_por_contexto"] = resumo_ctx
    numeros["tipos_por_modelo_contexto"] = resumo_mc

    with open(SAIDA / "capitulo4_numeros.json", "w", encoding="utf-8", newline="\n") as destino:
        json.dump(numeros, destino, ensure_ascii=False, indent=1)
    print("ok:", out)


if __name__ == "__main__":
    main()
