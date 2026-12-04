"""Exporta o feedback dos testes com utilizadores para CSV (evidência para o relatório).
Uso:  python scripts/exportar_feedback.py [caminho_da_bd] > feedback.csv"""
import csv
import sqlite3
import sys
from pathlib import Path

bd = sys.argv[1] if len(sys.argv) > 1 else Path(__file__).resolve().parent.parent / "educaia.db"
con = sqlite3.connect(str(bd))
w = csv.writer(sys.stdout)
w.writerow(["data", "estudante", "demo", "utilidade_1a5", "clareza_1a5", "comentario"])
for r in con.execute("SELECT f.created_at, s.nome, s.is_demo, f.utilidade, f.clareza, f.comentario "
                     "FROM feedback f JOIN students s ON s.id = f.student_id ORDER BY f.id"):
    w.writerow(r)
