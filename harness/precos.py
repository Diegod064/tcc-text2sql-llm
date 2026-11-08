"""Preços públicos dos modelos da API Gemini em US$ por milhão de tokens.

Os tokens de raciocínio são cobrados pela mesma tarifa dos tokens de saída.
Para os modelos abertos (Gemma 4 e Qwen3.5), o custo é calculado em `capitulo4.py` a partir do
tempo de execução e do preço por hora da máquina equivalente em nuvem (2× T4 + n1-highmem-4).
"""

PRECOS = {
    # https://ai.google.dev/gemini-api/docs/pricing (nível pago, chamada padrão; conferido em 24/11/2026)
    "gemini-3.5-flash-lite": {
        "entrada": 0.30,
        "saida": 2.50,
        "lote_fator": 0.5,
        "fonte": "ai.google.dev/pricing 2026-11-24",
    },
    # https://ai.google.dev/gemini-api/docs/whats-new-gemini-3.6 (preço padrão da API)
    "gemini-3.6-flash": {
        "entrada": 1.50,
        "saida": 7.50,
        "lote_fator": 0.5,
        "fonte": "ai.google.dev/pricing 2026-11-24",
    },
}


def custo(modelo: str, tokens_entrada, tokens_saida, tokens_raciocinio: int = 0, lote: bool = False):
    """Calcula o custo estimado em dólares de uma chamada à API Gemini."""
    tabela = PRECOS.get(modelo, {})
    if tabela.get("entrada") is None:
        return None
    valor = (
        (tokens_entrada or 0) * tabela["entrada"] / 1e6
        + ((tokens_saida or 0) + (tokens_raciocinio or 0)) * tabela["saida"] / 1e6
    )
    return valor * (tabela.get("lote_fator", 1) if lote else 1)
