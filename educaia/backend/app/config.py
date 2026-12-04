"""Configuração central do EducaIA (valores podem ser alterados por variáveis de ambiente)."""
import os
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent          # backend/app
BASE_DIR = APP_DIR.parent                          # backend/
ROOT_DIR = BASE_DIR.parent                         # raiz do projecto
DATA_DIR = APP_DIR / "data"

DB_PATH = Path(os.getenv("EDUCAIA_DB", BASE_DIR / "educaia.db"))
FRONTEND_DIR = Path(os.getenv("EDUCAIA_FRONTEND", ROOT_DIR / "frontend"))
SERVE_FRONTEND = os.getenv("EDUCAIA_SERVE_FRONTEND", "1") == "1"
CORS_ORIGINS = [o.strip() for o in os.getenv("EDUCAIA_CORS", "*").split(",") if o.strip()]
SALT = os.getenv("EDUCAIA_SALT", "educaia-dev-salt")  # em produção, definir EDUCAIA_SALT

DEMO_CODE = "UIGE-2026-DEMO"
DEMO_NOME = "Mateus António"

ESCALA = 20                 # escala de notas 0–20 (hipótese a confirmar)
MIN_DISCIPLINAS = 3         # mínimo de disciplinas para a dimensão académica ficar completa
PESOS = {"A": 0.40, "I": 0.35, "C": 0.25}   # P = 0,40A + 0,35I + 0,25C (hipótese de concepção)
TOP_N = 5
SESSAO_DIAS = 30

# Camada opcional de linguagem natural (o núcleo do agente NÃO depende dela)
LLM_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
LLM_MODEL = os.getenv("EDUCAIA_LLM_MODEL", "claude-sonnet-5-5")
