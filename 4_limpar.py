"""Passo 4: cria uma tabela limpa usando a substância ativa. As tabelas originais não mudam."""
import json
import sqlite3
import zipfile
from pathlib import Path

# 1. Lê os arquivos já baixados e guarda só a versão mais nova de cada relato
relatos = {}
for arquivo in sorted(Path("dados").glob("*.zip")):
    with zipfile.ZipFile(arquivo) as z:
        for r in json.loads(z.read(z.namelist()[0]))["results"]:
            rid = r["safetyreportid"]
            versao = int(r.get("safetyreportversion") or 1)
            if rid not in relatos or versao >= relatos[rid][0]:
                relatos[rid] = (versao, r)

# 2. Monta as linhas, com o nome original e a substância ativa
linhas = []
for rid, (_, r) in relatos.items():
    for m in r.get("patient", {}).get("drug", []):
        nome = (m.get("medicinalproduct") or "").strip().upper()
        substancia = (m.get("activesubstance") or {}).get("activesubstancename") or ""
        substancia = substancia.strip().upper().rstrip(".,")
        linhas.append((rid, nome, substancia, int(m.get("drugcharacterization") == "1")))

banco = sqlite3.connect("openfda.db")
with banco:
    banco.execute("DROP TABLE IF EXISTS medicamento_limpo")
    banco.execute("CREATE TABLE medicamento_limpo (relato_id TEXT, nome_original TEXT, substancia TEXT, suspeito INTEGER)")
    banco.executemany("INSERT INTO medicamento_limpo VALUES (?, ?, ?, ?)", linhas)

# 3. Quanto dá para aproveitar do campo?
com = sum(1 for linha in linhas if linha[2])
print(f"Linhas: {len(linhas)}")
print(f"Com substância ativa: {com} ({com / max(len(linhas), 1):.1%})")

# 4. A mesma pergunta de antes, agora por substância (só quem tem o campo)
SQL = """
SELECT m.substancia, r.nome, COUNT(DISTINCT m.relato_id) AS relatos
FROM medicamento_limpo m
JOIN reacao r ON r.relato_id = m.relato_id
WHERE m.suspeito = 1 AND m.substancia <> ''
GROUP BY m.substancia, r.nome
ORDER BY relatos DESC
LIMIT 15
"""

print("\nTop 15 por substância:")
for substancia, reacao, total in banco.execute(SQL):
    print(f"{total:>6}  {substancia}  ->  {reacao}")