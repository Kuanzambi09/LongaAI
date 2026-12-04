"""Motores de interesses e competências: conversão das respostas (1–5) em pontuações 0–100 por área."""
import json

from ..config import DATA_DIR

with open(DATA_DIR / "questionario.json", encoding="utf-8") as _f:
    QUESTIONARIO = json.load(_f)

ROT_INTERESSES = QUESTIONARIO["rotulos_interesses"]
ROT_COMPETENCIAS = QUESTIONARIO["rotulos_competencias"]
ROT_DIMENSAO = {"interesses": "Interesses pessoais", "competencias": "Competências percebidas"}
# Matriz de pontuação: código da pergunta -> (dimensão, área)
MATRIZ = {p["codigo"]: (p["dimensao"], p["area"]) for p in QUESTIONARIO["perguntas"]}


def rotulos(dimensao: str) -> dict:
    return ROT_INTERESSES if dimensao == "interesses" else ROT_COMPETENCIAS


def perguntas_com_rotulo() -> list[dict]:
    return [{**p, "rotulo": f'{ROT_DIMENSAO[p["dimensao"]]} · {rotulos(p["dimensao"])[p["area"]]}'}
            for p in QUESTIONARIO["perguntas"]]


def validar_resposta(valor) -> bool:
    return isinstance(valor, int) and not isinstance(valor, bool) and 1 <= valor <= 5


def _pontuar(respostas: dict, dimensao: str, matriz: dict) -> dict:
    somas: dict[str, list[float]] = {}
    for codigo, valor in respostas.items():
        dim, area = matriz.get(codigo, (None, None))
        if dim == dimensao and validar_resposta(valor):
            somas.setdefault(area, []).append((valor - 1) / 4 * 100)
    return {a: sum(v) / len(v) for a, v in somas.items()}   # áreas sem resposta ficam ausentes (≠ 0)


def pontuar_interesses(respostas: dict, matriz: dict | None = None) -> dict:
    return _pontuar(respostas, "interesses", matriz or MATRIZ)


def pontuar_competencias(respostas: dict, matriz: dict | None = None) -> dict:
    return _pontuar(respostas, "competencias", matriz or MATRIZ)


def progresso(respostas: dict, dimensao: str) -> tuple[int, int]:
    codigos = [c for c, (d, _) in MATRIZ.items() if d == dimensao]
    return sum(1 for c in codigos if validar_resposta(respostas.get(c))), len(codigos)


def _lista(scores: dict, dimensao: str) -> list[dict]:
    rot = rotulos(dimensao)
    return sorted(({"area": a, "rotulo": rot[a], "score": round(s, 1)} for a, s in scores.items()),
                  key=lambda x: (-x["score"], x["rotulo"]))


def interpretar(inter: dict, comp: dict) -> dict:
    """Textos descritivos simples e transparentes (sem diagnóstico psicológico)."""
    out = {"preferencias": None, "caracteristicas": None, "desenvolvimento": None}
    li, lc = _lista(inter, "interesses"), _lista(comp, "competencias")
    if li:
        altos = [x["rotulo"] for x in li if x["score"] >= 75][:3]
        out["preferencias"] = (f"Pelas tuas respostas, tens maior afinidade com: {', '.join(altos)}." if altos else
                               "Nenhuma área reuniu afinidade elevada nas tuas respostas; podes explorar várias opções.")
    if lc:
        altas = [x["rotulo"].lower() for x in lc if x["score"] >= 75][:4]
        out["caracteristicas"] = (f"Reconheces em ti pontos fortes em: {', '.join(altas)}." if altas else
                                  "Não destacaste competências com autoavaliação elevada.")
        baixas = [x["rotulo"].lower() for x in reversed(lc) if x["score"] <= 50][:2]
        out["desenvolvimento"] = (f"Podes dar mais atenção a: {', '.join(baixas)}." if baixas else
                                  "Nenhuma competência ficou com autoavaliação baixa.")
    return out
