"""Carga do AdventureWorks oficial (Microsoft) no Databricks para o TCC.

Etapas executadas:
  1. Baixa o `instawdb.sql` e os 41 CSVs oficiais no commit fixado (`sql-server-samples`, licença MIT);
  2. Confere o SHA-256 de cada arquivo com `carga/SHA256SUMS` e interrompe a carga se algum divergir;
  3. Extrai do `instawdb.sql` nomes, tipos e separadores das tabelas usadas pelo dbt (`esquema_tabelas.json`);
  4. Cria o schema `tcc.raw` e o volume `tcc.raw.arquivos_oficiais`, enviando os arquivos originais,
     `LICENSE.txt` e `SHA256SUMS`;
  5. Importa o notebook `carga/transform_csv_oficial_to_delta.py` em `/Users/<usuario>/tcc/` e o
     executa uma vez para criar as tabelas Delta `tcc.raw.raw_db_<schema>_<tabela>`.

Credenciais lidas do `.env` (ou caminho em `TCC_ENV`): `DATABRICKS_HOST`, `DATABRICKS_TOKEN` e
`DATABRICKS_HTTP_PATH`.

Uso (na raiz do repositório):
    python carga/carregar_adventureworks_oficial.py
"""
import base64
import hashlib
import json
import re
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
import dbx  # noqa: E402

COMMIT = "348bbbc25079785f93ea74be3dd0d6369a59358f"
BASE_URL = (
    f"https://raw.githubusercontent.com/microsoft/sql-server-samples/{COMMIT}/"
    "samples/databases/adventure-works/oltp-install-script/"
)
LOCAL = AQUI / "oficial"
VOLUME = "/Volumes/tcc/raw/arquivos_oficiais/adventureworks_oltp"
NOTEBOOK = AQUI / "transform_csv_oficial_to_delta.py"


def baixar(nome: str) -> Path:
    """Baixa um arquivo do repositório oficial da Microsoft caso ainda não exista localmente."""
    LOCAL.mkdir(exist_ok=True)
    alvo = LOCAL / nome
    if not alvo.exists():
        urllib.request.urlretrieve(BASE_URL + nome, alvo)
    return alvo


def listar_fontes_dbt() -> list[str]:
    """Lê todos os nomes de tabelas `raw_*` declarados nos `sources.yml` do dbt."""
    fontes = []
    for arq in sorted((RAIZ / "dbt" / "models" / "staging").glob("*/sources.yml")):
        texto = arq.read_text(encoding="utf-8")
        fontes.extend(re.findall(r"^\s*-\s*name:\s*(raw_\w+)\s*$", texto, flags=re.M))
    return fontes


def conferir_somas(nomes: list[str]) -> None:
    """Interrompe a carga se algum arquivo baixado divergir do SHA-256 fixado em `SHA256SUMS`."""
    esperadas = {}
    for linha in (AQUI / "SHA256SUMS").read_text(encoding="utf-8").splitlines():
        if linha.strip():
            soma, nome = linha.split(maxsplit=1)
            esperadas[nome] = soma
    divergentes = [
        nome for nome in nomes if hashlib.sha256((LOCAL / nome).read_bytes()).hexdigest() != esperadas.get(nome)
    ]
    if divergentes:
        sys.exit(
            "SHA-256 diferente do fixado em carga/SHA256SUMS: " + ", ".join(divergentes)
            + ". Apague esses arquivos de carga/oficial/ e rode de novo."
        )


def main():
    baixar("instawdb.sql")
    conferir_somas(["instawdb.sql"])
    fontes = listar_fontes_dbt()
    esquema_json = AQUI / "esquema_tabelas.json"
    subprocess.run(
        [sys.executable, str(AQUI / "parse_instawdb.py"), str(LOCAL / "instawdb.sql"), str(esquema_json), ",".join(fontes)],
        check=True,
    )
    esquema = json.loads(esquema_json.read_text(encoding="utf-8"))
    esquema = {
        "fonte": {
            "repositorio": "https://github.com/microsoft/sql-server-samples",
            "caminho": "samples/databases/adventure-works/oltp-install-script",
            "commit": COMMIT,
            "licenca": "MIT",
        },
        "tabelas": esquema["tabelas"],
    }
    esquema_json.write_text(json.dumps(esquema, ensure_ascii=False, indent=1), encoding="utf-8", newline="\n")

    arquivos = sorted({t["arquivo"] for t in esquema["tabelas"].values()})
    for nome_arq in arquivos:
        baixar(nome_arq)
    conferir_somas(arquivos)
    print(f"SHA-256 conferido: {len(arquivos)} CSVs e instawdb.sql")

    licenca = LOCAL / "LICENSE.txt"
    if not licenca.exists():
        urllib.request.urlretrieve(
            f"https://raw.githubusercontent.com/microsoft/sql-server-samples/{COMMIT}/license.txt",
            licenca,
        )

    dbx.sql(
        "CREATE SCHEMA IF NOT EXISTS tcc.raw COMMENT 'TCC: tabelas brutas do AdventureWorks oficial "
        "(Microsoft sql-server-samples, MIT). Ver LICENSE.txt e SHA256SUMS no volume arquivos_oficiais.'"
    )
    dbx.sql(
        "CREATE VOLUME IF NOT EXISTS tcc.raw.arquivos_oficiais COMMENT 'TCC: arquivos de origem baixados "
        "sem alteração (AdventureWorks oficial da Microsoft), com licença e checksums.'"
    )

    def enviar(local: Path, remoto: str):
        dbx.api(
            "PUT",
            "/api/2.0/fs/files" + remoto,
            raw=Path(local).read_bytes(),
            q={"overwrite": "true"},
            headers={"Content-Type": "application/octet-stream"},
        )

    for local, nome in [
        (licenca, "LICENSE.txt"),
        (AQUI / "SHA256SUMS", "SHA256SUMS"),
        (esquema_json, "esquema_tabelas.json"),
        (LOCAL / "instawdb.sql", "instawdb.sql"),
    ]:
        enviar(local, f"{VOLUME}/{nome}")

    for nome_arq in arquivos:
        enviar(LOCAL / nome_arq, f"{VOLUME}/csv/{nome_arq}")
    print(f"{len(arquivos)} CSVs enviados para {VOLUME}/csv")

    usuario = dbx.sql("select current_user()")[0][0]
    pasta = f"/Users/{usuario}/tcc"
    dbx.api("POST", "/api/2.0/workspace/mkdirs", {"path": pasta})
    dbx.api(
        "POST",
        "/api/2.0/workspace/import",
        {
            "path": f"{pasta}/transform_csv_oficial_to_delta",
            "format": "SOURCE",
            "language": "PYTHON",
            "content": base64.b64encode(NOTEBOOK.read_bytes()).decode(),
            "overwrite": True,
        },
    )
    execucao = dbx.api(
        "POST",
        "/api/2.1/jobs/runs/submit",
        {
            "run_name": "tcc_carga_adventureworks_oficial",
            "tasks": [
                {
                    "task_key": "csv_oficial_to_delta",
                    "notebook_task": {
                        "notebook_path": f"{pasta}/transform_csv_oficial_to_delta",
                        "source": "WORKSPACE",
                    },
                }
            ],
        },
    )
    while True:
        estado = dbx.api("GET", "/api/2.1/jobs/runs/get", {"run_id": execucao["run_id"]})
        if estado["state"].get("life_cycle_state") in ("TERMINATED", "SKIPPED", "INTERNAL_ERROR"):
            break
        time.sleep(20)
    print("execução do notebook:", estado["state"])
    if estado["state"].get("result_state") != "SUCCESS":
        sys.exit(1)


if __name__ == "__main__":
    main()
