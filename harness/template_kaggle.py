# Template de execução dos modelos abertos no Kaggle (Ollama, GPU 2x NVIDIA T4).
# Montado por harness/kaggle_script.py com contextos, perguntas, prompt, ordem e chaves já feitas embutidos.
# Cada resposta é impressa no log como "REG {json}" com a resposta bruta ("texto") e o SQL extraído,
# e gravada em /kaggle/working/geracoes.jsonl. Falhas transitórias são repetidas (até 4 tentativas) e
# marcadas com "falha_infra": true caso persistam. Chaves em DADOS["feitas"] são puladas.
import hashlib, json, os, re, subprocess, time, urllib.error, urllib.request

DADOS = json.loads(__DADOS__)
MODELOS = DADOS["modelos"]
env = dict(os.environ, OLLAMA_CONTEXT_LENGTH="16384", OLLAMA_NUM_PARALLEL="1", OLLAMA_KEEP_ALIVE="30m")
t0 = time.time()
VERSAO_OLLAMA = DADOS.get("versao_ollama")   # versão fixa do Ollama; None = a mais recente
subprocess.run("apt-get install -y -qq zstd > /dev/null && curl -fsSL https://ollama.com/install.sh | "
               + (f"OLLAMA_VERSION={VERSAO_OLLAMA} " if VERSAO_OLLAMA else "") + "sh", shell=True, check=True)
FEITAS = set(DADOS.get("feitas", []))
SAIDA = open("/kaggle/working/geracoes.jsonl", "a", encoding="utf-8")

def registrar(reg):
    linha = json.dumps(reg, ensure_ascii=False)
    print("REG " + linha, flush=True)
    SAIDA.write(linha + "\n"); SAIDA.flush()
serv = subprocess.Popen(["ollama", "serve"], env=env, stdout=open("/kaggle/working/ollama.log", "w"), stderr=subprocess.STDOUT)
time.sleep(8)
print("REG " + json.dumps({"tipo": "ambiente", "instalacao_s": round(time.time() - t0, 1),
      "gpu": subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip(),
      "ollama": subprocess.run(["ollama", "--version"], capture_output=True, text=True).stdout.strip()}), flush=True)

def api(caminho, corpo):
    r = urllib.request.Request("http://127.0.0.1:11434" + caminho, data=json.dumps(corpo).encode(), headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(r, timeout=3600) as x:
        return json.loads(x.read())

def extrair(texto):
    texto = re.sub(r"(?s)<think>.*?</think>", "", texto or "")
    b = re.findall(r"```sql\s*\n?(.*?)```", texto, re.S | re.I)
    if b: return b[-1].strip().rstrip(";").strip(), "bloco sql"
    b = re.findall(r"```[a-zA-Z]*\s*\n?(.*?)```", texto, re.S)
    if b: return b[-1].strip().rstrip(";").strip(), "bloco sem linguagem"
    t = texto.strip()
    if re.match(r"(?is)^(select|with)\b", t): return t.rstrip(";").strip(), "texto puro"
    return None, "sem SQL"

for m in MODELOS:
    nome = m["tag"]
    t = time.time()
    for tentativa in range(6):   # o registro do Ollama às vezes responde 503 (19/11): tenta de novo antes de desistir
        if subprocess.run(["ollama", "pull", nome], env=env, stdout=subprocess.DEVNULL).returncode == 0: break
        print(f"pull de {nome} falhou (tentativa {tentativa + 1}); nova tentativa em 60 s", flush=True); time.sleep(60)
    else:
        raise SystemExit(f"pull de {nome} falhou 6 vezes")
    show = api("/api/show", {"model": nome})
    with urllib.request.urlopen("http://127.0.0.1:11434/api/tags", timeout=60) as x:
        digest = next((t.get("digest") for t in json.loads(x.read()).get("models", []) if t.get("name") == nome or t.get("model") == nome), None)
    registrar({"tipo": "modelo", "modelo": nome, "pull_s": round(time.time() - t, 1), "digest": digest,
          "quantizacao": show.get("details", {}).get("quantization_level"), "parametros": show.get("details", {}).get("parameter_size"),
          "familia": show.get("details", {}).get("family")})
    if DADOS.get("ordem", "execucao") == "contexto":
        celulas = [(c, p, e) for c in DADOS["contextos"] for p in DADOS["perguntas"] for e in range(1, m["execucoes"] + 1)]
    else:   # execução > contexto > pergunta: cada rodada completa todas as células antes da seguinte
        celulas = [(c, p, e) for e in range(1, m["execucoes"] + 1) for c in DADOS["contextos"] for p in DADOS["perguntas"]]
    for ctx_nome, p, e in celulas:
        ctx = DADOS["contextos"][ctx_nome]
        chave = f"{nome}|{p['id']}|{ctx_nome}|{e}"
        if chave in FEITAS:
            continue
        corpo = {"model": nome, "stream": False, "options": dict(m["opcoes"], num_predict=m.get("max_saida", 4096)),
                 "messages": [{"role": "system", "content": DADOS["sistema"]},
                              {"role": "user", "content": f"Esquema do banco de dados:\n\n{ctx}\n\nPergunta: {p['pergunta']}"}]}
        if "think" in m: corpo["think"] = m["think"]
        t = time.time()
        infra = False
        for tentativa in range(4):
            try:
                r = api("/api/chat", corpo); erro = None; infra = False; break
            except urllib.error.HTTPError as ex:
                r, erro = {}, f"HTTP {ex.code}: {ex.read()[:300].decode(errors='ignore')}"
                infra = ex.code >= 500 or ex.code == 429
                if not infra:
                    break                       # 4xx é determinístico: não adianta repetir
            except Exception as ex:             # rede, servidor do Ollama caído, tempo esgotado
                r, erro, infra = {}, str(ex)[:300], True
            if tentativa < 3:
                time.sleep(10 * 2 ** tentativa)
        texto = (r.get("message") or {}).get("content", "")
        sql, como = extrair(texto)
        usuario = corpo["messages"][1]["content"]
        registrar({"tipo": "geracao", "chave": chave, "modelo": nome, "digest": digest,
              "prompt_hash": hashlib.sha256((DADOS["sistema"] + usuario).encode()).hexdigest()[:12],
              "contexto_hash": hashlib.sha256(ctx.encode()).hexdigest()[:12],
              "falha_infra": infra, "erro_api": bool(erro) and not infra, "texto": texto,
              "pergunta": p["id"], "contexto": ctx_nome, "execucao": e, "parede_s": round(time.time() - t, 2),
              "carga_s": round(r.get("load_duration", 0) / 1e9, 2), "tokens_entrada": r.get("prompt_eval_count"),
              "leitura_s": round(r.get("prompt_eval_duration", 0) / 1e9, 2), "tokens_saida": r.get("eval_count"),
              "geracao_s": round(r.get("eval_duration", 0) / 1e9, 2), "fim": r.get("done_reason"),
              "pensou": bool((r.get("message") or {}).get("thinking")) or "<think>" in texto or len(texto) > 1500,
              "sql": sql, "extracao": como, "erro": erro})
    subprocess.run(["ollama", "rm", nome], env=env, stdout=subprocess.DEVNULL)   # libera disco para o próximo
registrar({"tipo": "fim", "total_s": round(time.time() - t0, 1)})
serv.terminate()
