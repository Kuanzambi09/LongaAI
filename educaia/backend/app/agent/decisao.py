"""Motor de decisão: compatibilidade P = 0,40·A + 0,35·I + 0,25·C e ordenação por utilidade."""
from ..config import PESOS, TOP_N
from .academico import pontuacao_academica_curso
from .requisitos import verificar_requisitos

NOMES_DIM = {"A": "Desempenho académico", "I": "Interesses", "C": "Competências"}


def _soma_ponderada(scores: dict, pesos_curso: dict):
    usados = {a: p for a, p in pesos_curso.items() if a in scores}
    if not usados:
        return None
    return sum(scores[a] * p for a, p in usados.items()) / sum(usados.values())


def calcular_compatibilidade(perfil: dict, curso: dict, pesos: dict | None = None) -> dict:
    pesos = pesos or PESOS
    ac = perfil["academico"]
    det_ac, avisos = None, []
    dims = {"A": None, "I": None, "C": None}
    if ac["completo"]:
        det_ac = pontuacao_academica_curso(ac["por_disciplina"], curso)
        dims["A"] = det_ac["score"]
        if det_ac["score"] is None:
            avisos.append("Não há notas nas disciplinas relevantes para este curso.")
        elif det_ac["cobertura"] < 0.5:
            avisos.append("Menos de metade das disciplinas relevantes têm nota; a componente académica é pouco representativa.")
    if perfil["interesses"]["completo"]:
        dims["I"] = _soma_ponderada(perfil["interesses"]["scores"], curso["interesses"])
    if perfil["competencias"]["completo"]:
        dims["C"] = _soma_ponderada(perfil["competencias"]["scores"], curso["competencias"])

    usadas = [d for d, v in dims.items() if v is not None]
    em_falta = [d for d in dims if dims[d] is None]
    score = contrib = None
    if usadas:
        tot = sum(pesos[d] for d in usadas)
        score = sum(pesos[d] * dims[d] for d in usadas) / tot       # renormalizado se faltar dimensão
        contrib = {d: round(pesos[d] * dims[d] / tot, 2) for d in usadas}
    return {
        "score": None if score is None else round(score, 1),
        "A": None if dims["A"] is None else round(dims["A"], 1),
        "I": None if dims["I"] is None else round(dims["I"], 1),
        "C": None if dims["C"] is None else round(dims["C"], 1),
        "pesos": pesos, "dimensoes_usadas": usadas, "dimensoes_em_falta": em_falta,
        "parcial": bool(em_falta), "definitivo": not em_falta,
        "contribuicoes": contrib, "detalhe_academico": det_ac, "avisos": avisos,
    }


def avaliar_curso(perfil: dict, curso: dict, pesos: dict | None = None) -> dict:
    comp = calcular_compatibilidade(perfil, curso, pesos)
    req = verificar_requisitos(perfil["academico"]["por_disciplina"], curso)
    return {"curso": curso, "compat": comp, "elegibilidade": req}


def recomendar_cursos(perfil: dict, catalogo: list[dict], top_n: int = TOP_N, pesos: dict | None = None) -> list[dict]:
    """Ordena por compatibilidade (desc.); cursos sem pontuação ficam no fim. Não oculta não-elegíveis."""
    avaliados = [avaliar_curso(perfil, c, pesos) for c in catalogo]
    avaliados.sort(key=lambda a: (a["compat"]["score"] is None, -(a["compat"]["score"] or 0), a["curso"]["nome"]))
    for pos, a in enumerate(avaliados, 1):
        a["posicao"] = pos
    return avaliados[:top_n] if top_n else avaliados
