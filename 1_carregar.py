"""Passo 1: baixa UM arquivo real da openFDA e carrega em um banco SQLite (openfda.db)."""
import io
import json
import re
import sqlite3
import urllib.request
import zipfile
from pathlib import Path


def abrir(url):
    pedido = urllib.request.Request(url, headers={"User-Agent": "projeto-estudo-openfda"})
    return urllib.request.urlopen(pedido, timeout=300)


print("Comecei. Buscando a lista de arquivos da openFDA...", flush=True)

# 1. A openFDA publica uma lista com todos os arquivos disponíveis
with abrir("https://api.fda.gov/download.json") as r:
    lista = json.load(r)["results"]["drug"]["event"]["partitions"]

# 2. Escolhe o primeiro arquivo do trimestre mais recente
trimestres = {}
for item in lista:
    achou = re.search(r"/(\d{4}q\d)/", item["file"])
    if achou:
        trimestres.setdefault(achou.group(1), []).append(item["file"])
trimestre = max(trimestres)
url = sorted(trimestres[trimestre])[0]

# 3. Baixa (se ainda não baixou) e guarda o original
arquivo = Path("dados") / f"{trimestre}_{url.split('/')[-1]}"
arquivo.parent.mkdir(exist_ok=True)
if not arquivo.exists():
    print("Baixando", url, "(pode demorar)", flush=True)
    with abrir(url) as r:
        conteudo = r.read()
    arquivo.write_bytes(conteudo)

print("Carregando no banco...", flush=True)
with zipfile.ZipFile(io.BytesIO(arquivo.read_bytes())) as z:
    relatos = json.loads(z.read(z.namelist()[0]))["results"]

# 4. Cria três tabelas: relato, medicamento e reação
banco = sqlite3.connect("openfda.db")
banco.executescript("""
CREATE TABLE IF NOT EXISTS relato (id TEXT PRIMARY KEY, versao INTEGER, data TEXT, grave INTEGER);
CREATE TABLE IF NOT EXISTS medicamento (relato_id TEXT, nome TEXT, suspeito INTEGER);
CREATE TABLE IF NOT EXISTS reacao (relato_id TEXT, nome TEXT);
CREATE INDEX IF NOT EXISTS i_med ON medicamento (relato_id);
CREATE INDEX IF NOT EXISTS i_rea ON reacao (relato_id);
""")

with banco:
    for r in relatos:
        rid = r["safetyreportid"]
        versao = int(r.get("safetyreportversion") or 1)
        antigo = banco.execute("SELECT versao FROM relato WHERE id = ?", (rid,)).fetchone()
        if antigo and antigo[0] > versao:
            continue  # já existe uma versão mais nova
        # apaga e insere de novo: assim rodar duas vezes não duplica
        banco.execute("DELETE FROM medicamento WHERE relato_id = ?", (rid,))
        banco.execute("DELETE FROM reacao WHERE relato_id = ?", (rid,))
        banco.execute("INSERT OR REPLACE INTO relato VALUES (?, ?, ?, ?)",
                      (rid, versao, r.get("receivedate"), int(r.get("serious") == "1")))
        paciente = r.get("patient", {})
        banco.executemany("INSERT INTO medicamento VALUES (?, ?, ?)", [
            (rid, (m.get("medicinalproduct") or "").strip().upper(),
             int(m.get("drugcharacterization") == "1"))
            for m in paciente.get("drug", [])])
        banco.executemany("INSERT INTO reacao VALUES (?, ?)", [
            (rid, (x.get("reactionmeddrapt") or "").strip().upper())
            for x in paciente.get("reaction", [])])

for tabela in ("relato", "medicamento", "reacao"):
    print(tabela, banco.execute(f"SELECT COUNT(*) FROM {tabela}").fetchone()[0])