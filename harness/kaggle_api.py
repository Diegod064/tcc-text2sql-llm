"""Cliente mínimo da API REST v1 do Kaggle (`www.kaggle.com/api/v1`) com token Bearer.

Credenciais: lê `KAGGLE_API_TOKEN_1` (ou `KAGGLE_KEY_1`) das variáveis de ambiente ou, se não
estiverem exportadas, do arquivo `.env` (`../.env` ou caminho em `TCC_ENV`). Caso o ambiente
utilize proxy HTTPS com autoridade certificadora customizada, defina `SSL_CERT_FILE`.

Uso:
    python harness/kaggle_api.py push   --script <arquivo.py> --slug <usuario>/<kernel> [--titulo T]
    python harness/kaggle_api.py status --slug <usuario>/<kernel>
    python harness/kaggle_api.py saida  --slug <usuario>/<kernel> --pasta <destino>
"""
import argparse
import json
import os
import ssl
import urllib.error
import urllib.request
from pathlib import Path

import config

BASE_URL = "https://www.kaggle.com/api/v1"
CA_FILE = os.environ.get("SSL_CERT_FILE")
SSL_CTX = ssl.create_default_context(cafile=CA_FILE) if CA_FILE else ssl.create_default_context()


def _token() -> str:
    token = os.environ.get("KAGGLE_API_TOKEN_1") or os.environ.get("KAGGLE_KEY_1")
    if not token:
        try:
            env = config.ler_env()
            token = env.get("KAGGLE_API_TOKEN_1") or env.get("KAGGLE_KEY_1")
        except OSError:
            token = None
    if not token:
        raise SystemExit("Defina KAGGLE_API_TOKEN_1 ou KAGGLE_KEY_1 no ambiente ou no arquivo .env.")
    return token


def _req(metodo: str, caminho: str, corpo=None) -> dict:
    dados = json.dumps(corpo).encode() if corpo is not None else None
    req = urllib.request.Request(
        BASE_URL + caminho,
        data=dados,
        method=metodo,
        headers={"Content-Type": "application/json", "Authorization": f"Bearer {_token()}"},
    )
    with urllib.request.urlopen(req, context=SSL_CTX, timeout=300) as resp:
        return json.loads(resp.read().decode())


def push(script: str, slug: str, titulo: str | None = None, gpu: bool = True, maquina: str = "NvidiaTeslaT4") -> dict:
    """Envia um script Python para execução como kernel privado com GPU no Kaggle."""
    corpo = {
        "slug": slug,
        "newTitle": titulo or slug.split("/")[1],
        "text": Path(script).read_text(encoding="utf-8"),
        "language": "python",
        "kernelType": "script",
        "isPrivate": True,
        "enableGpu": gpu,
        "enableTpu": False,
        "enableInternet": True,
        "datasetDataSources": [],
        "competitionDataSources": [],
        "kernelDataSources": [],
        "modelDataSources": [],
        "categoryIds": [],
        "machineShape": maquina,
    }
    return _req("POST", "/kernels/push", corpo)


def status(slug: str) -> dict:
    """Consulta o estado atual de execução do kernel no Kaggle."""
    usuario, kernel = slug.split("/")
    return _req("GET", f"/kernels/status?userName={usuario}&kernelSlug={kernel}")


def saida(slug: str, pasta: str) -> list[str]:
    """Baixa os arquivos de saída do kernel; em caso de bloqueio, reconstrói `geracoes.jsonl` do log."""
    usuario, kernel = slug.split("/")
    dados = _req("GET", f"/kernels/output?userName={usuario}&kernelSlug={kernel}")
    destino = Path(pasta)
    destino.mkdir(parents=True, exist_ok=True)
    nomes = []
    if dados.get("log"):
        (destino / "kaggle_log.json").write_text(dados["log"], encoding="utf-8")
    for arq in dados.get("files", []):
        nome = Path(arq["fileName"]).name
        try:
            with urllib.request.urlopen(urllib.request.Request(arq["url"]), context=SSL_CTX, timeout=600) as resp:
                (destino / nome).write_bytes(resp.read())
            nomes.append(nome)
        except urllib.error.URLError as erro:
            # Fallback: reconstrói o JSONL a partir das linhas "REG {json}" impressas no stdout do kernel
            if nome == "geracoes.jsonl" and dados.get("log"):
                stdout = "".join(item["data"] for item in json.loads(dados["log"]) if item.get("stream_name") == "stdout")
                registros = [linha[4:] for linha in stdout.split("\n") if linha.startswith("REG ")]
                (destino / nome).write_text("".join(r + "\n" for r in registros), encoding="utf-8")
                nomes.append(f"{nome} (reconstruído do log: {len(registros)} registros)")
            else:
                nomes.append(f"{nome} (não baixado: {erro})")
    return nomes


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("acao", choices=["push", "status", "saida"])
    parser.add_argument("--slug", required=True)
    parser.add_argument("--script")
    parser.add_argument("--titulo")
    parser.add_argument("--pasta")
    args = parser.parse_args()
    if args.acao == "push":
        print(json.dumps(push(args.script, args.slug, args.titulo), ensure_ascii=False))
    elif args.acao == "status":
        print(json.dumps(status(args.slug), ensure_ascii=False))
    else:
        print(saida(args.slug, args.pasta))


if __name__ == "__main__":
    main()
