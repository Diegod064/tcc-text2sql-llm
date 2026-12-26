"""Calcula os números citados no texto do artigo a partir dos dados brutos da rodada principal.

Todos os valores são recalculados a partir de `experimentos/rodada_principal/` (via
`capitulo4.carregar()`), garantindo que nenhum número citado no texto seja digitado manualmente.

Saída: `analise/completa_30/numeros_texto.json` (e resumo no terminal).

Uso (na raiz do repositório):
    python harness/numeros_texto.py

Conteúdo gerado:
  1. `tipos_por_modelo`: porcentagem de cada tipo de erro nos erros de cada modelo (Seção 4.3);
  2. `strftime`: contagem de erros e consultas usando `STRFTIME` (Seção 4.3);
  3. `limite_saida`: respostas que atingiram o limite de 4.096 tokens de saída (Seções 3.5 e 4);
  4. `quedas_doc`: casos em que a documentação reduziu a taxa de uma pergunta em >= 30 p.p.;
  5. `perguntas_citadas`: taxas por modelo e contexto de P02 e P18–P21, e uso de `stg_vendor` na P21;
  6. `tokens_saida`: mediana de tokens de saída por modelo e contexto (Seção 4.4);
  7. `leitura_prompt`: tempo mediano de leitura do prompt nos modelos abertos (Seções 3.5 e 4.4);
  8. `tokens_saida_modelo`: mediana de tokens de saída de cada modelo, nos quatro contextos (Seção 4);
  9. `p17_gemini`: respostas erradas da P17 nos dois Gemini em B e M (Seção 4.2).
"""
import json
import statistics as st
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import capitulo4 as c4  # noqa: E402
import tipos_erro  # noqa: E402


def calcular_leitura_prompt(geracoes: dict) -> dict:
    """Mede mediana de leitura do prompt na primeira aparição do contexto na sessão vs. demais."""
    leitura = {}
    for modelo in c4.MODELOS:
        if modelo.startswith("gemini"):
            continue
        primeira, demais, vistos = defaultdict(list), defaultdict(list), set()
        for geracao in geracoes.values():
            if geracao["modelo"] != modelo or geracao.get("leitura_s") is None:
                continue
            if (geracao.get("carga_s") or 0) > 1:
                vistos = set()
            ctx = c4.SIG[geracao["contexto"]]
            (demais if ctx in vistos else primeira)[ctx].append(geracao["leitura_s"])
            vistos.add(ctx)
        leitura[modelo] = {
            ctx: {
                "primeira_na_sessao_mediana_s": round(st.median(primeira[ctx]), 2) if primeira[ctx] else None,
                "primeira_n": len(primeira[ctx]),
                "demais_mediana_s": round(st.median(demais[ctx]), 2) if demais[ctx] else None,
                "demais_n": len(demais[ctx]),
            }
            for ctx in ["B", "BD", "M", "MD"]
        }
    return leitura


def diagnosticar_p17(geracoes: dict, avaliacoes: dict) -> dict:
    """Conta os erros da P17 nos dois Gemini, em B e M, que devolveram uma linha por loja.

    A P17 pede um único total. A contagem é automática: a consulta usa `GROUP BY`, executa sem erro
    e retorna mais de uma linha. As demais respostas erradas são listadas pela chave em `outros`.
    """
    erradas = sorted(
        k
        for k, g in geracoes.items()
        if g["modelo"].startswith("gemini")
        and g["pergunta"] == "P17"
        and c4.SIG[g["contexto"]] in ("B", "M")
        and not avaliacoes[k].get("acerto")
    )
    por_loja = [
        k
        for k in erradas
        if "group by" in (avaliacoes[k].get("sql") or "").lower()
        and not avaliacoes[k].get("erro")
        and (avaliacoes[k].get("linhas_retornadas") or 0) > 1
    ]
    return {
        "erradas": len(erradas),
        "uma_linha_por_loja": len(por_loja),
        "por_cenario": dict(Counter(f"{geracoes[k]['modelo']}|{c4.SIG[geracoes[k]['contexto']]}" for k in erradas)),
        "outros": [k for k in erradas if k not in por_loja],
    }


def main():
    geracoes, avaliacoes, perguntas = c4.carregar()
    numeros = {}
    acertos_perg = defaultdict(int)
    tipo_por_chave = {}
    for chave, geracao in geracoes.items():
        acertos_perg[(geracao["modelo"], c4.SIG[geracao["contexto"]], geracao["pergunta"])] += bool(
            avaliacoes[chave].get("acerto")
        )
        tipo_por_chave[chave] = tipos_erro.tipo(avaliacoes[chave])

    # 1. Tipos de erro por modelo
    erros_modelo = defaultdict(Counter)
    for chave, geracao in geracoes.items():
        if tipo_por_chave[chave] != "Acerto":
            erros_modelo[geracao["modelo"]][tipo_por_chave[chave]] += 1
    numeros["tipos_por_modelo"] = {
        m: {
            "erros": sum(erros_modelo[m].values()),
            **{t: round(100 * n / sum(erros_modelo[m].values()), 1) for t, n in erros_modelo[m].most_common()},
        }
        for m in c4.MODELOS
    }

    # 2. STRFTIME
    numeros["strftime"] = {
        m: {
            "respostas_funcao_nao_encontrada_strftime": sum(
                1
                for k, g in geracoes.items()
                if g["modelo"] == m
                and "UNRESOLVED_ROUTINE" in str(avaliacoes[k].get("erro") or "")
                and "strftime" in str(avaliacoes[k].get("erro") or "").lower()
            ),
            "mensagens_de_erro_que_citam_strftime": sum(
                1
                for k, g in geracoes.items()
                if g["modelo"] == m and "strftime" in str(avaliacoes[k].get("erro") or "").lower()
            ),
            "consultas_que_usam": sum(
                1
                for k, g in geracoes.items()
                if g["modelo"] == m and "strftime" in (avaliacoes[k].get("sql") or "").lower()
            ),
        }
        for m in c4.MODELOS
    }

    # 3. Limite de 4.096 tokens de saída
    limite = defaultdict(lambda: {"respostas": 0, "acertos": 0})
    for chave, geracao in geracoes.items():
        if (geracao.get("tokens_saida") or 0) >= 4096:
            limite[geracao["modelo"]]["respostas"] += 1
            limite[geracao["modelo"]]["acertos"] += int(bool(avaliacoes[chave].get("acerto")))
    numeros["limite_saida"] = dict(limite)

    # 4. Quedas >= 30 p.p. com documentação
    quedas = [
        {
            "modelo": m,
            "pergunta": p,
            "de": ctx_sem,
            "para": ctx_com,
            "taxa_sem": round(100 * acertos_perg[(m, ctx_sem, p)] / c4.N_EXEC),
            "taxa_com": round(100 * acertos_perg[(m, ctx_com, p)] / c4.N_EXEC),
        }
        for m in c4.MODELOS
        for p in sorted(perguntas)
        for ctx_sem, ctx_com in [("B", "BD"), ("M", "MD")]
        if acertos_perg[(m, ctx_sem, p)] - acertos_perg[(m, ctx_com, p)] >= 0.3 * c4.N_EXEC
    ]
    numeros["quedas_doc"] = {
        "comparacoes": len(c4.MODELOS) * len(perguntas) * 2,
        "quedas_30_ou_mais": len(quedas),
        "casos": quedas,
    }

    # 5. Perguntas citadas no texto (P02, P18-P21) e P21 do Gemma 4 26B em BD
    numeros["perguntas_citadas"] = {
        p: {m: {c: round(100 * acertos_perg[(m, c, p)] / c4.N_EXEC) for c in ["B", "BD", "M", "MD"]} for m in c4.MODELOS}
        for p in ["P02", "P18", "P19", "P20", "P21"]
    }
    chaves_p21 = [
        k
        for k, g in geracoes.items()
        if g["modelo"] == "gemma4:26b" and g["pergunta"] == "P21" and c4.SIG[g["contexto"]] == "BD"
    ]
    numeros["perguntas_citadas"]["P21_gemma26b_BD"] = {
        "respostas": len(chaves_p21),
        "usam_stg_vendor": sum(1 for k in chaves_p21 if "stg_vendor" in (avaliacoes[k].get("sql") or "").lower()),
        "tipos": dict(Counter(tipo_por_chave[k] for k in chaves_p21)),
    }

    # 6. Mediana de tokens de saída por modelo e contexto
    tokens_saida = defaultdict(list)
    for geracao in geracoes.values():
        if geracao.get("tokens_saida") is not None:
            tokens_saida[(geracao["modelo"], c4.SIG[geracao["contexto"]])].append(geracao["tokens_saida"])
    numeros["tokens_saida"] = {f"{m}|{c}": st.median(v) for (m, c), v in sorted(tokens_saida.items())}

    # 7. Reaproveitamento do prompt pelo Ollama nos modelos abertos
    numeros["leitura_prompt"] = calcular_leitura_prompt(geracoes)

    # 8. Mediana de tokens de saída por modelo, nos quatro contextos
    numeros["tokens_saida_modelo"] = {
        m: st.median(t for (modelo, _), valores in tokens_saida.items() if modelo == m for t in valores) for m in c4.MODELOS
    }

    # 9. Erros da P17 nos dois Gemini, em B e M
    numeros["p17_gemini"] = diagnosticar_p17(geracoes, avaliacoes)

    with open(c4.SAIDA / "numeros_texto.json", "w", encoding="utf-8", newline="\n") as destino:
        json.dump(numeros, destino, ensure_ascii=False, indent=1, default=str)

    print("tipos por modelo:", {m: {t: v for t, v in d.items() if t != "erros"} for m, d in numeros["tipos_por_modelo"].items()})
    print("STRFTIME:", numeros["strftime"]["gemma4:e4b"], "| limite de saída:", numeros["limite_saida"])
    print("quedas com documentação:", numeros["quedas_doc"]["quedas_30_ou_mais"], "de", numeros["quedas_doc"]["comparacoes"])
    print("P21 Gemma 26B em BD:", numeros["perguntas_citadas"]["P21_gemma26b_BD"])
    print("mediana de tokens de saída do Qwen3.5 4B:", numeros["tokens_saida_modelo"]["qwen3.5:4b"])
    print("P17 nos Gemini em B e M:", numeros["p17_gemini"])
    print(
        "leitura do prompt (primeira na sessão, demais):",
        {
            m: {c: (v["primeira_na_sessao_mediana_s"], v["demais_mediana_s"]) for c, v in d.items()}
            for m, d in numeros["leitura_prompt"].items()
        },
    )


if __name__ == "__main__":
    main()
