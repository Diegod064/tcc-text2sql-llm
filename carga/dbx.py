"""Cliente enxuto da API REST do Databricks para os scripts de carga e geração de contextos.

Lê as credenciais do arquivo `../.env` (um nível acima da raiz do repositório) ou do caminho
indicado pela variável de ambiente `TCC_ENV`.
"""
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


def _carregar_env() -> dict:
    caminho = os.environ.get("TCC_ENV", Path(__file__).resolve().parents[2] / ".env")
    env = {}
    with open(caminho, encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            linha = linha.strip()
            if linha and not linha.startswith("#") and "=" in linha:
                chave, valor = linha.split("=", 1)
                env[chave] = valor.strip()
    return env


ENV = _carregar_env()
HOST = "https://" + ENV["DATABRICKS_HOST"].replace("https://", "").strip("/")
TOKEN = ENV["DATABRICKS_TOKEN"]
WAREHOUSE = ENV["DATABRICKS_HTTP_PATH"].rstrip("/").split("/")[-1]


def api(method: str, ep: str, body=None, q=None, raw=None, headers=None) -> dict:
    """Executa uma chamada HTTP autenticada contra a API REST do Databricks."""
    url = HOST + ep + ("?" + urllib.parse.urlencode(q) if q else "")
    dados = raw if raw is not None else (json.dumps(body).encode() if body is not None else None)
    cabecalhos = {"Authorization": "Bearer " + TOKEN}
    if raw is None and body is not None:
        cabecalhos["Content-Type"] = "application/json"
    if headers:
        cabecalhos.update(headers)
    req = urllib.request.Request(url, data=dados, headers=cabecalhos, method=method)
    try:
        with urllib.request.urlopen(req, timeout=300) as resp:
            corpo = resp.read()
            return json.loads(corpo) if corpo else {}
    except urllib.error.HTTPError as erro:
        raise RuntimeError(f"{method} {ep}: {erro.code} {erro.read()[:500].decode(errors='ignore')}")


def sql(stmt: str) -> list:
    """Executa uma instrução SQL no SQL Warehouse configurado e devolve as linhas retornadas."""
    resp = api(
        "POST",
        "/api/2.0/sql/statements",
        {"warehouse_id": WAREHOUSE, "statement": stmt, "wait_timeout": "50s"},
    )
    while resp["status"]["state"] in ("PENDING", "RUNNING"):
        time.sleep(3)
        resp = api("GET", f"/api/2.0/sql/statements/{resp['statement_id']}")
    if resp["status"]["state"] != "SUCCEEDED":
        raise RuntimeError(f"SQL falhou: {stmt[:80]} -> {resp['status']}")
    return resp.get("result", {}).get("data_array", [])
