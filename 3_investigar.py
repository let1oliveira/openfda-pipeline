"""Passo 3: de quantas formas o mesmo medicamento aparece escrito?"""
import sqlite3

banco = sqlite3.connect("openfda.db")

total = banco.execute("SELECT COUNT(DISTINCT nome) FROM medicamento").fetchone()[0]
print("Nomes diferentes na tabela:", total)

SQL = """
SELECT nome, COUNT(*) AS linhas
FROM medicamento
WHERE nome LIKE ?
GROUP BY nome
ORDER BY linhas DESC
LIMIT 10
"""

for busca in ("ZEPBOUND", "DUPIXENT", "ACETAMINOPHEN", "RITUXIMAB", "PREDNISONE"):
    print(f"\n--- nomes que contêm {busca} ---")
    for nome, linhas in banco.execute(SQL, (f"%{busca}%",)):
        print(f"{linhas:>6}  {nome}")