"""Executa consultas SQL no SQL Warehouse do Databricks (catálogo `tcc`) e devolve as linhas.

Lê todos os blocos (*chunks*) do resultado até o limite configurado e sinaliza `truncado` quando
o limite interrompe a leitura. Falhas de rede, de fila ou indisponibilidade do serviço (HTTP
5xx/429 ou warehouse suspenso) retornam `falha_infra=True` para repetição posterior, sem contar
como erro do modelo.
"""
import http.client
import json
import time
import urllib.error
import urllib.request

from config import ler_env

_ENV = ler_env()
HOST = "https://" + _ENV["DATABRICKS_HOST"].replace("https://", "").strip("/")
TOKEN = _ENV["DATABRICKS_TOKEN"]
WAREHOUSE = _ENV["DATABRICKS_HTTP_PATH"].rstrip("/").split("/")[-1]


def _api(metodo: str, endpoint: str, corpo=None) -> dict:
    """Envia requisição autenticada à API REST do Databricks."""
    dados = json.dumps(corpo).encode() if corpo else None
    req = urllib.request.Request(
        HOST + endpoint,
        data=dados,
        method=metodo,
        headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"},
    )
    with urllib.request.urlopen(req, timeout=120) as resp:
        return json.loads(resp.read() or b"{}")


def executar(
    sql: str,
    catalogo: str = "tcc",
    limite_linhas: int = 10000,
    timeout_s: int = 120,
    esquema: str | None = None,
) -> dict:
    """Executa uma consulta SQL e devolve `{'ok', 'linhas', 'colunas', 'erro', 'tempo_s', 'truncado'}`."""
    inicio = time.time()
    try:
        payload = {
            "warehouse_id": WAREHOUSE,
            "statement": sql,
            "catalog": catalogo,
            "wait_timeout": "30s",
            "on_wait_timeout": "CONTINUE",
            "row_limit": limite_linhas,
            "disposition": "INLINE",
            "format": "JSON_ARRAY",
        }
        if esquema:
            payload["schema"] = esquema

        resp = _api("POST", "/api/2.0/sql/statements", payload)
        while resp["status"]["state"] in ("PENDING", "RUNNING"):
            if time.time() - inicio > timeout_s:
                _api("POST", f"/api/2.0/sql/statements/{resp['statement_id']}/cancel")
                if resp["status"]["state"] == "PENDING":
                    return {
                        "ok": False,
                        "erro": f"timeout de {timeout_s}s na fila",
                        "tempo_s": round(time.time() - inicio, 2),
                        "falha_infra": True,
                    }
                return {"ok": False, "erro": f"timeout de {timeout_s}s", "tempo_s": round(time.time() - inicio, 2)}
            time.sleep(1)
            resp = _api("GET", f"/api/2.0/sql/statements/{resp['statement_id']}")

        if resp["status"]["state"] == "SUCCEEDED":
            linhas = list(resp.get("result", {}).get("data_array", []) or [])
            proximo_bloco = resp.get("result", {}).get("next_chunk_internal_link")
            while proximo_bloco:
                bloco = _api("GET", proximo_bloco)
                linhas += bloco.get("data_array", []) or []
                proximo_bloco = bloco.get("next_chunk_internal_link")
    except urllib.error.HTTPError as erro:
        corpo_erro = erro.read()[:600].decode(errors="ignore")
        warehouse_indisponivel = erro.code == 400 and (
            "could not be processed by the warehouse" in corpo_erro or "resource-gatekeeper" in corpo_erro
        )
        return {
            "ok": False,
            "erro": f"HTTP {erro.code}: {corpo_erro[:300]}",
            "tempo_s": round(time.time() - inicio, 2),
            "falha_infra": erro.code >= 500 or erro.code == 429 or warehouse_indisponivel,
        }
    except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as erro:
        return {
            "ok": False,
            "erro": f"rede: {erro}",
            "tempo_s": round(time.time() - inicio, 2),
            "falha_infra": True,
        }

    tempo = round(time.time() - inicio, 2)
    if resp["status"]["state"] != "SUCCEEDED":
        mensagem = resp["status"].get("error", {}).get("message", resp["status"]["state"])[:500]
        return {"ok": False, "erro": mensagem, "tempo_s": tempo}

    manifesto = resp.get("manifest", {})
    return {
        "ok": True,
        "linhas": linhas,
        "colunas": [col["name"] for col in manifesto.get("schema", {}).get("columns", [])],
        "truncado": bool(manifesto.get("truncated", False)),
        "tempo_s": tempo,
    }
