"""Construtor do perfil académico-vocacional (representação de estado do agente)."""
from datetime import datetime, timezone

from .academico import analisar_desempenho
from .vocacional import (interpretar, pontuar_competencias, pontuar_interesses, progresso, _lista)

ROT_DIM = {"academico": "Desempenho académico", "interesses": "Interesses pessoais",
           "competencias": "Competências percebidas"}


def _dimensao(dim: str, respostas: dict) -> dict:
    scores = pontuar_interesses(respostas) if dim == "interesses" else pontuar_competencias(respostas)
    feitas, total = progresso(respostas, dim)
    return {"scores": scores, "lista": _lista(scores, dim), "respondidas": feitas, "total": total,
            "completo": feitas == total}


def construir_perfil(notas: list[dict], respostas: dict, nome: str = "") -> dict:
    ac = analisar_desempenho(notas)
    inter, comp = _dimensao("interesses", respostas), _dimensao("competencias", respostas)
    dims = {"academico": bool(ac["completo"]), "interesses": inter["completo"], "competencias": comp["completo"]}
    feitas = sum(dims.values())
    return {
        "nome": nome, "academico": ac, "interesses": inter, "competencias": comp,
        "textos": interpretar(inter["scores"], comp["scores"]),
        "completude": {
            "dimensoes": dims, "preenchidas": feitas, "total": 3,
            "percentagem": round(feitas / 3 * 100),
            "em_falta": [d for d, ok in dims.items() if not ok],
            "em_falta_rotulos": [ROT_DIM[d] for d, ok in dims.items() if not ok],
            "progresso_questionario": {"interesses": [inter["respondidas"], inter["total"]],
                                       "competencias": [comp["respondidas"], comp["total"]]},
        },
        "atualizado_em": datetime.now(timezone.utc).isoformat(timespec="seconds"),
    }
