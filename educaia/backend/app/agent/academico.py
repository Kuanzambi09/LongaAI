"""Motor de análise académica: validação de notas, estatísticas e compatibilidade por disciplina."""
import math
import unicodedata

from ..config import ESCALA, MIN_DISCIPLINAS

ALIASES = {
    "matematica": "Matemática", "fisica": "Física", "quimica": "Química", "biologia": "Biologia",
    "informatica": "Informática", "tic": "Informática", "lingua portuguesa": "Língua Portuguesa",
    "portugues": "Língua Portuguesa", "lingua inglesa": "Língua Inglesa", "ingles": "Língua Inglesa",
    "historia": "História", "geografia": "Geografia", "filosofia": "Filosofia",
    "educacao fisica": "Educação Física", "lingua francesa": "Língua Francesa", "frances": "Língua Francesa",
    "desenho": "Desenho", "economia": "Economia", "empreendedorismo": "Empreendedorismo",
}
SUGESTOES = ["Matemática", "Física", "Química", "Biologia", "Informática", "Língua Portuguesa",
             "Língua Inglesa", "História", "Geografia", "Filosofia", "Educação Física", "Desenho"]


def _chave(texto: str) -> str:
    sem = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return " ".join(sem.lower().split())


def normalizar_disciplina(nome: str) -> str:
    """Devolve o nome canónico (ex.: 'matematica' -> 'Matemática'); desconhecidas ficam como escritas."""
    limpo = " ".join(nome.split())
    return ALIASES.get(_chave(limpo), limpo[:1].upper() + limpo[1:])


def validar_nota(valor, escala: int = ESCALA):
    """(ok, mensagem). Rejeita valores em falta, não numéricos ou fora de 0..escala."""
    if valor is None or valor == "":
        return False, "Nota em falta."
    try:
        v = float(valor)
    except (TypeError, ValueError):
        return False, "A nota deve ser um número."
    if math.isnan(v) or not (0 <= v <= escala):
        return False, f"A nota deve estar entre 0 e {escala}."
    return True, ""


def calcular_estatisticas(notas: list[float]) -> dict:
    if not notas:
        return {"erro": "Sem notas para analisar."}
    return {"media": round(sum(notas) / len(notas), 2), "maxima": max(notas),
            "minima": min(notas), "n": len(notas)}


def analisar_desempenho(registos: list[dict]) -> dict:
    """registos: [{'disciplina': str, 'valor': float}]. Identifica melhores e piores disciplinas."""
    if not registos:
        return {"n": 0, "media": None, "maxima": None, "minima": None, "por_disciplina": {},
                "melhores": [], "melhoria": [], "completo": False, "erro": "Sem notas para analisar."}
    por_disc = {normalizar_disciplina(r["disciplina"]): float(r["valor"]) for r in registos}
    est = calcular_estatisticas(list(por_disc.values()))
    ordenadas = sorted(por_disc.items(), key=lambda kv: (-kv[1], kv[0]))
    melhores = [{"disciplina": d, "valor": v} for d, v in ordenadas[:3]]
    nomes_top = {m["disciplina"] for m in melhores}
    fracas = sorted((kv for kv in por_disc.items() if kv[0] not in nomes_top and kv[1] < est["media"]),
                    key=lambda kv: (kv[1], kv[0]))[:2]
    return {"n": est["n"], "media": est["media"], "maxima": est["maxima"], "minima": est["minima"],
            "por_disciplina": por_disc, "melhores": melhores,
            "melhoria": [{"disciplina": d, "valor": v} for d, v in fracas],
            "completo": est["n"] >= MIN_DISCIPLINAS}


def pontuacao_academica_curso(por_disciplina: dict, curso: dict) -> dict:
    """Média ponderada (0–100) das notas nas disciplinas relevantes do curso.
    Disciplinas sem nota NÃO contam como zero: os pesos são renormalizados e a cobertura é reportada."""
    rel = curso["disciplinas"]
    usadas = [(d, p, por_disciplina[d]) for d, p in rel.items() if d in por_disciplina]
    em_falta = [d for d in rel if d not in por_disciplina]
    if not usadas:
        return {"score": None, "cobertura": 0.0, "detalhes": [], "em_falta": em_falta}
    soma = sum(p for _, p, _ in usadas)
    score = sum(p * v for _, p, v in usadas) / soma / ESCALA * 100
    return {"score": score, "cobertura": soma / sum(rel.values()), "em_falta": em_falta,
            "detalhes": [{"disciplina": d, "nota": v, "peso": round(p / soma, 4)} for d, p, v in usadas]}
