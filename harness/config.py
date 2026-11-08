"""Leitura de credenciais e rotação de contas a partir do arquivo `.env`.

Por padrão lê `../.env` (um nível acima da raiz do repositório) ou o caminho definido na variável
de ambiente `TCC_ENV`.
"""
import os
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]


def ler_env() -> dict:
    """Lê pares CHAVE=VALOR do arquivo `.env` configurado."""
    caminho = os.environ.get("TCC_ENV", RAIZ.parent / ".env")
    env = {}
    with open(caminho, encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                chave, valor = linha.split("=", 1)
                env[chave] = valor.strip()
    return env


def contas(servico: str) -> list[dict]:
    """Retorna as contas ativas de um serviço (`GEMINI` ou `KAGGLE`), em ordem crescente.

    Cada item possui: `{'n', 'rotulo', 'chave', 'usuario'}`.
    """
    env = ler_env()
    saida = []
    for indice in range(1, 10):
        chave = (
            env.get(f"{servico}_API_KEY_{indice}")
            or env.get(f"{servico}_KEY_{indice}")
            or env.get(f"{servico}_API_TOKEN_{indice}")
        )
        if not chave or env.get(f"{servico}_ATIVA_{indice}", "sim").lower() != "sim":
            continue
        saida.append(
            {
                "n": indice,
                "rotulo": env.get(f"{servico}_ROTULO_{indice}") or str(indice),
                "chave": chave,
                "usuario": env.get(f"{servico}_USERNAME_{indice}"),
            }
        )
    return saida
