"""Catálogo de cursos (ficheiro JSON com fonte e data de verificação por curso)."""
import json
from pathlib import Path

from ..config import DATA_DIR


def carregar_catalogo(caminho: Path | None = None) -> list[dict]:
    with open(caminho or DATA_DIR / "catalogo.json", encoding="utf-8") as f:
        return json.load(f)


CATALOGO = carregar_catalogo()


def obter_curso(curso_id: str, catalogo: list[dict] | None = None) -> dict | None:
    return next((c for c in (catalogo or CATALOGO) if c["id"] == curso_id), None)
