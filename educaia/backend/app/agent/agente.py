"""Agente de orientação académico-vocacional (híbrido: modelo + objectivos + utilidade + regras).

Ciclo percepção → estado → deliberação → acção:
  perceber()          recebe notas e respostas do estudante (sensores)
  atualizar_estado()  constrói o perfil integrado (modelo interno do estudante)
  deliberar()         compara o perfil com o catálogo (utilidade P) e verifica requisitos (regras)
  agir()              ordena, explica e sinaliza limitações (actuadores)
Sem aprendizagem automática no MVP: o resultado é determinístico e reproduzível.
"""
from ..config import PESOS, TOP_N
from .catalogo import CATALOGO, obter_curso
from .decisao import avaliar_curso, recomendar_cursos
from .explicacao import explicar_recomendacao
from .perfil import construir_perfil


def _item(av: dict, perfil: dict, completo: bool = False) -> dict:
    c, comp, req = av["curso"], av["compat"], av["elegibilidade"]
    exp = explicar_recomendacao(comp, req, perfil, c)
    base = {"curso_id": c["id"], "nome": c["nome"], "instituicao": c["instituicao"], "area": c["area"],
            "posicao": av.get("posicao"), "score": comp["score"], "parcial": comp["parcial"],
            "elegibilidade": {"estado": req["estado"], "mensagem": req["mensagem"], "demonstrativo": req["demonstrativo"]},
            "resumo": exp["resumo"]}
    if completo:
        base.update({"descricao": c["descricao"], "compat": comp, "requisitos": req, "explicacao": exp,
                     "formula": "P = 0,40·A + 0,35·I + 0,25·C"})
    return base


class AgenteOrientacao:
    def __init__(self, catalogo: list[dict] | None = None, pesos: dict | None = None, top_n: int = TOP_N):
        self.catalogo = catalogo or CATALOGO
        self.pesos = pesos or PESOS
        self.top_n = top_n
        self.notas, self.respostas, self.nome = [], {}, ""
        self.perfil: dict | None = None
        self.trace: list[str] = []

    # --- ciclo ---------------------------------------------------------------
    def perceber(self, notas: list[dict], respostas: dict, nome: str = ""):
        self.notas, self.respostas, self.nome = notas, respostas, nome
        self.trace = [f"Percepção: {len(notas)} notas e {len(respostas)} respostas recebidas."]
        return self

    def atualizar_estado(self) -> dict:
        self.perfil = construir_perfil(self.notas, self.respostas, self.nome)
        c = self.perfil["completude"]
        falta = f" Em falta: {', '.join(c['em_falta_rotulos'])}." if c["em_falta"] else ""
        self.trace.append(f"Estado: perfil integrado construído ({c['preenchidas']} de 3 dimensões, {c['percentagem']}% completo).{falta}")
        return self.perfil

    def deliberar(self) -> list[dict]:
        if self.perfil is None:
            self.atualizar_estado()
        av = recomendar_cursos(self.perfil, self.catalogo, top_n=0, pesos=self.pesos)
        self.trace.append(f"Deliberação: {len(av)} cursos avaliados com P = 0,40·A + 0,35·I + 0,25·C "
                          "(pesos renormalizados se faltar uma dimensão).")
        cont = {}
        for a in av:
            cont[a["elegibilidade"]["estado"]] = cont.get(a["elegibilidade"]["estado"], 0) + 1
        self.trace.append("Verificação de requisitos (separada da compatibilidade): "
                          f"elegíveis: {cont.get('elegivel', 0)} · não elegíveis: {cont.get('nao_elegivel', 0)} · "
                          f"por confirmar: {cont.get('nao_confirmado', 0)}.")
        return av

    def agir(self, avaliados: list[dict]) -> list[dict]:
        itens = [_item(a, self.perfil) for a in avaliados[: self.top_n]]
        self.trace.append(f"Acção: {len(itens)} sugestões ordenadas por compatibilidade, cada uma com explicação e limitações.")
        return itens

    def ciclo(self, notas: list[dict], respostas: dict, nome: str = "") -> dict:
        self.perceber(notas, respostas, nome)
        self.atualizar_estado()
        itens = self.agir(self.deliberar())
        return {"perfil": self.perfil, "recomendacoes": itens, "trace": self.trace,
                "parcial": self.perfil["completude"]["preenchidas"] < 3}

    def detalhar(self, curso_id: str) -> dict | None:
        curso = obter_curso(curso_id, self.catalogo)
        if curso is None:
            return None
        if self.perfil is None:
            self.atualizar_estado()
        todos = recomendar_cursos(self.perfil, self.catalogo, top_n=0, pesos=self.pesos)
        av = next(a for a in todos if a["curso"]["id"] == curso_id)
        item = _item(av, self.perfil, completo=True)
        item["total_cursos"] = len(todos)
        return item
