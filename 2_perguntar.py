"""Passo 2: quais medicamentos e reações aparecem juntos com mais frequência?"""
import sqlite3

SQL = """
SELECT m.nome AS medicamento, r.nome AS reacao, COUNT(DISTINCT m.relato_id) AS relatos
FROM medicamento m
JOIN reacao r ON r.relato_id = m.relato_id
WHERE m.suspeito = 1 AND m.nome <> ''
GROUP BY m.nome, r.nome
ORDER BY relatos DESC
LIMIT 15
"""

for medicamento, reacao, relatos in sqlite3.connect("openfda.db").execute(SQL):
    print(f"{relatos:>6}  {medicamento}  ->  {reacao}")