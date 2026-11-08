"""Cliente da API do Google AI Studio (Gemini) para o harness experimental.

Usa os parâmetros de amostragem padrão declarados pela API (temperature=1.0, topP=0.95, topK=64)
e raciocínio no nível mínimo (`thinkingLevel="minimal"`). Registra versão servida
(`modelVersion`), contagem de tokens (entrada, saída, raciocínio e cache) e latência.

Em caso de limite diário (`PerDay`), alterna para a próxima conta ativa configurada no `.env`;
esgotadas todas as contas, aguarda a virada diária no fuso do Pacífico (ou levanta `CotaDiaria`
quando `ESPERAR_VIRADA=False`).
"""
import datetime as dt
import http.client
import json
import os
import time
import urllib.error
import urllib.request
from zoneinfo import ZoneInfo

from config import contas

URL = "https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent"
AMOSTRAGEM = {"temperature": 1.0, "topP": 0.95, "topK": 64}
RACIOCINIO = {"thinkingLevel": os.environ.get("TCC_GEMINI_RACIOCINIO", "minimal")}
if RACIOCINIO["thinkingLevel"] != "minimal":
    print(f"AVISO: TCC_GEMINI_RACIOCINIO={RACIOCINIO['thinkingLevel']} (o experimento usa minimal)", flush=True)

_contas = contas("GEMINI")
_atual = 0
ESPERAR_VIRADA = True  # False: levanta CotaDiaria em vez de aguardar a virada do dia


class CotaDiaria(Exception):
    """Sinaliza que todas as chaves Gemini configuradas atingiram o limite diário."""


def _espera_virada_do_dia():
    agora = dt.datetime.now(ZoneInfo("America/Los_Angeles"))
    proxima = (agora + dt.timedelta(days=1)).replace(hour=0, minute=5, second=0, microsecond=0)
    segundos = (proxima - agora).total_seconds()
    print(f"  cota diária esgotada; esperando {segundos / 3600:.1f} h (até {proxima.isoformat()})", flush=True)
    time.sleep(segundos)


def gerar(modelo: str, sistema: str, usuario: str, tentativas: int = 8, amostragem: dict | None = None) -> dict:
    """Envia o prompt ao modelo Gemini e retorna resposta, tokens, versão servida e latência."""
    global _atual
    corpo = {
        "systemInstruction": {"parts": [{"text": sistema}]},
        "contents": [{"role": "user", "parts": [{"text": usuario}]}],
        "generationConfig": {**(amostragem or AMOSTRAGEM), "thinkingConfig": RACIOCINIO},
    }
    erro = None
    tentativa = 0
    esperas_minuto = 0
    while tentativa < tentativas:
        if _atual >= len(_contas):
            if not ESPERAR_VIRADA:
                _atual = 0
                raise CotaDiaria(modelo)
            _espera_virada_do_dia()
            _atual = 0
        conta = _contas[_atual]
        req = urllib.request.Request(
            URL.format(modelo=modelo),
            data=json.dumps(corpo).encode(),
            headers={"x-goog-api-key": conta["chave"], "Content-Type": "application/json"},
        )
        inicio = time.time()
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                dados = json.loads(resp.read())
        except urllib.error.HTTPError as exc:
            corpo_erro = exc.read()[:2000].decode(errors="ignore")
            erro = f"HTTP {exc.code}: {corpo_erro[:500]}"
            if exc.code == 429 and "PerDay" in corpo_erro:
                _atual += 1
                continue
            if exc.code == 429:
                esperas_minuto += 1
                if esperas_minuto > 30:
                    raise RuntimeError(f"limite por minuto persistente: {erro}")
                time.sleep(65)
                continue
            tentativa += 1
            time.sleep(min(60, 5 * 2 ** tentativa))
            continue
        except (urllib.error.URLError, TimeoutError, ConnectionError, http.client.HTTPException) as exc:
            erro = str(exc)
            tentativa += 1
            time.sleep(min(60, 5 * 2 ** tentativa))
            continue

        uso = dados.get("usageMetadata", {})
        candidato = (dados.get("candidates") or [{}])[0]
        partes = candidato.get("content", {}).get("parts", [])
        return {
            "modelo_pedido": modelo,
            "modelo_servido": dados.get("modelVersion"),
            "raciocinio": RACIOCINIO["thinkingLevel"],
            "texto": "".join(p.get("text", "") for p in partes if not p.get("thought")),
            "tokens_entrada": uso.get("promptTokenCount"),
            "tokens_saida": uso.get("candidatesTokenCount"),
            "tokens_raciocinio": uso.get("thoughtsTokenCount", 0),
            "tokens_cache": uso.get("cachedContentTokenCount", 0),
            "tier": uso.get("serviceTier"),
            "latencia_s": round(time.time() - inicio, 3),
            "fim": candidato.get("finishReason") or (dados.get("promptFeedback") or {}).get("blockReason"),
        }
    raise RuntimeError(f"falha após {tentativas} tentativas: {erro}")
