"""Camada conversacional OPCIONAL. Nunca calcula nem decide: apenas reformula resultados já calculados.
Sem chave de API (ou se a chamada falhar) usa respostas por regras — o sistema funciona offline."""
import json
import unicodedata

import httpx

from .. import config

SISTEMA = ("És o assistente do EducaIA, um sistema de apoio à decisão para estudantes do Uíge (Angola). "
           "Responde em português, em linguagem simples e em no máximo 120 palavras. Usa APENAS os dados JSON fornecidos; "
           "não inventes requisitos, notas, cursos ou instituições. Nunca garantas admissão nem sucesso. "
           "Distingue compatibilidade (ajuste ao perfil) de elegibilidade (requisitos formais). "
           "Se a pergunta não puder ser respondida com os dados, di-lo e sugere falar com um professor ou orientador.")

SUGESTOES = ["Porque é que este curso aparece nas minhas sugestões?", "O que me falta para ser elegível?",
             "Como posso melhorar as minhas hipóteses?", "Como foi calculada a pontuação?"]


def _k(t: str) -> str:
    return unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()


def _intencao(p: str) -> str:
    p = _k(p)
    for nome, chaves in (("requisitos", ("requisit", "eleg", "admiss", "acesso", "nota minima", "falta")),
                         ("melhorar", ("melhor", "subir", "aumentar", "estudar", "preciso", "como posso")),
                         ("calculo", ("calcul", "formula", "pontuacao", "percent", "peso")),
                         ("porque", ("porque", "por que", "motivo", "razao", "explica", "aparece"))):
        if any(c in p for c in chaves):
            return nome
    return "ajuda"


def _regras(pergunta: str, ctx: dict) -> str:
    cur = ctx.get("curso")
    if not cur:
        top = ctx.get("top", [])
        if not top:
            return "Completa as notas e o questionário para eu poder sugerir cursos."
        return ("Os cursos mais compatíveis com o teu perfil são: " + "; ".join(f'{t["nome"]} ({round(t["score"])}%)' for t in top if t["score"] is not None)
                + ". Abre um curso para veres a explicação detalhada.")
    exp, comp, req = cur["explicacao"], cur["compat"], cur["requisitos"]
    it = _intencao(pergunta)
    if it == "requisitos":
        linhas = [f'{i["disciplina"]}: mínimo {i["nota_min"]:g}, a tua nota {"—" if i["nota_aluno"] is None else format(i["nota_aluno"], "g")}' for i in req["itens"]]
        extra = (" Requisitos: " + "; ".join(linhas) + ".") if linhas else ""
        return f'Estado de elegibilidade: {req["mensagem"]}{extra} Confirma sempre os critérios oficiais com a instituição.'
    if it == "melhorar":
        return " ".join(exp["melhorias"]) + " Estas sugestões não garantem melhoria de notas; fala com o teu professor."
    if it == "calculo":
        p = comp["pesos"]
        partes = [f'{n} {comp[k]:g} × {int(p[k] * 100)}%' for k, n in (("A", "académico"), ("I", "interesses"), ("C", "competências")) if comp[k] is not None]
        return "A compatibilidade é P = 0,40·A + 0,35·I + 0,25·C. No teu caso: " + "; ".join(partes) + f' → {comp["score"]:g}%.'
    if it == "porque":
        texto = " ".join(exp["fatores_positivos"]) or "Este curso aparece pelo ajuste geral ao teu perfil."
        if exp["fatores_negativos"]:
            texto += " Pontos de atenção: " + " ".join(exp["fatores_negativos"])
        return texto
    return "Posso explicar porque este curso foi sugerido, os requisitos de acesso, como foi calculada a pontuação ou o que podes melhorar."


def _llm(pergunta: str, ctx: dict) -> str | None:
    if not config.LLM_API_KEY:
        return None
    try:
        r = httpx.post("https://api.anthropic.com/v1/messages", timeout=20, headers={
            "x-api-key": config.LLM_API_KEY, "anthropic-version": "2023-06-01", "content-type": "application/json"},
            json={"model": config.LLM_MODEL, "max_tokens": 400, "system": SISTEMA,
                  "messages": [{"role": "user", "content": f"DADOS:\n{json.dumps(ctx, ensure_ascii=False)[:6000]}\n\nPERGUNTA: {pergunta}"}]})
        r.raise_for_status()
        return "".join(b.get("text", "") for b in r.json().get("content", [])).strip() or None
    except Exception:
        return None


def responder(pergunta: str, ctx: dict) -> dict:
    texto = _llm(pergunta, ctx)
    if texto:
        return {"resposta": texto, "origem": "llm"}
    return {"resposta": _regras(pergunta, ctx), "origem": "regras"}
