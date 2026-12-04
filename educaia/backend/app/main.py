"""EducaIA — API (FastAPI). O front-end fica na pasta /frontend e fala com esta API por JSON."""
import hashlib
import json
import re
import secrets
from contextlib import asynccontextmanager

from fastapi import Depends, FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from . import config
from .agent import AgenteOrientacao
from .agent import assistente
from .agent.academico import SUGESTOES, normalizar_disciplina, validar_nota
from .agent.catalogo import CATALOGO
from .agent.vocacional import MATRIZ, QUESTIONARIO, perguntas_com_rotulo, validar_resposta
from .db import get_conn, init_db
from .schemas import EntrarIn, FeedbackIn, NomeIn, NotasIn, PerguntaIn, RespostasIn

with open(config.DATA_DIR / "exemplo.json", encoding="utf-8") as _f:
    EXEMPLO = json.load(_f)


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    with get_conn() as c:   # limpa contas de demonstração antigas (cada demonstração é isolada)
        c.execute("DELETE FROM students WHERE is_demo = 1 AND created_at < datetime('now', '-7 days')")
    yield


app = FastAPI(title="EducaIA API", version="1.0.0", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=config.CORS_ORIGINS, allow_methods=["*"], allow_headers=["*"])


# ----------------------------------------------------------------- utilitários
def erro(status: int, mensagem: str, **extra):
    return HTTPException(status, detail={"mensagem": mensagem, **extra})


def estudante_atual(authorization: str = Header(default="")) -> dict:
    if not authorization.lower().startswith("bearer "):
        raise erro(401, "Sessão em falta. Entra com o teu código de acesso.")
    token = authorization[7:].strip()
    with get_conn() as c:
        row = c.execute(
            "SELECT s.* FROM sessions se JOIN students s ON s.id = se.student_id "
            "WHERE se.token = ? AND se.created_at >= datetime('now', ?)", (token, f"-{config.SESSAO_DIAS} days")).fetchone()
    if not row:
        raise erro(401, "Sessão inválida ou expirada. Entra novamente.")
    return dict(row)


def _dados(student_id: int):
    with get_conn() as c:
        notas = [dict(r) for r in c.execute("SELECT disciplina, valor FROM grades WHERE student_id = ? ORDER BY id", (student_id,))]
        resp = {r["question_code"]: r["valor"] for r in c.execute("SELECT question_code, valor FROM responses WHERE student_id = ?", (student_id,))}
    return notas, resp


def _agente(est: dict) -> AgenteOrientacao:
    notas, resp = _dados(est["id"])
    ag = AgenteOrientacao(CATALOGO).perceber(notas, resp, est["nome"])
    ag.atualizar_estado()
    return ag


# ----------------------------------------------------------------- sessão
@app.post("/api/entrar")
def entrar(body: EntrarIn):
    """Entrada sem código nem palavra-passe: cada entrada cria um espaço novo e privado, identificado por um
    token aleatório guardado no browser. Pede-se apenas um nome de exibição (ou usa-se a demonstração)."""
    if body.demo:
        nome = config.DEMO_NOME
    else:
        nome = " ".join(body.nome.split())
        if not re.fullmatch(r"[\w'’.\- ]{2,40}", nome):
            raise erro(422, "Escreve o teu primeiro nome (2 a 40 caracteres, só letras).")
    h = hashlib.sha256((config.SALT + secrets.token_hex(16)).encode()).hexdigest()
    with get_conn() as c:
        cur = c.execute("INSERT INTO students (access_hash, nome, is_demo) VALUES (?, ?, ?)", (h, nome, int(body.demo)))
        token = secrets.token_urlsafe(32)
        c.execute("INSERT INTO sessions (token, student_id) VALUES (?, ?)", (token, cur.lastrowid))
    return {"token": token, "estudante": {"nome": nome, "demo": body.demo}}


@app.post("/api/sair")
def sair(authorization: str = Header(default=""), _=Depends(estudante_atual)):
    with get_conn() as c:
        c.execute("DELETE FROM sessions WHERE token = ?", (authorization[7:].strip(),))
    return {"ok": True}


@app.get("/api/eu")
def eu(est=Depends(estudante_atual)):
    p = _agente(est).perfil
    return {"nome": est["nome"], "demo": bool(est["is_demo"]), "completude": p["completude"]}


@app.patch("/api/eu")
def atualizar_nome(body: NomeIn, est=Depends(estudante_atual)):
    nome = " ".join(body.nome.split())
    if not nome:
        raise erro(422, "Introduz um nome de exibição.")
    with get_conn() as c:
        c.execute("UPDATE students SET nome = ? WHERE id = ?", (nome, est["id"]))
    return {"nome": nome}


# ----------------------------------------------------------------- dados do estudante
@app.get("/api/exemplo")
def exemplo(est=Depends(estudante_atual)):
    return EXEMPLO


@app.get("/api/notas")
def ver_notas(est=Depends(estudante_atual)):
    notas, _ = _dados(est["id"])
    return {"notas": notas, "sugestoes": SUGESTOES}


@app.put("/api/notas")
def guardar_notas(body: NotasIn, est=Depends(estudante_atual)):
    erros, vistas, limpas = [], set(), []
    for i, n in enumerate(body.notas):
        nome = normalizar_disciplina(n.disciplina)
        ok, msg = validar_nota(n.valor)
        if not nome:
            erros.append({"linha": i, "campo": "disciplina", "mensagem": "Indica o nome da disciplina."})
        elif nome in vistas:
            erros.append({"linha": i, "campo": "disciplina", "mensagem": f"A disciplina {nome} está repetida."})
        if not ok:
            erros.append({"linha": i, "campo": "valor", "mensagem": msg})
        vistas.add(nome)
        limpas.append((nome, float(n.valor)))
    if erros:
        raise erro(422, "Existem campos inválidos. Verifica o nome e a nota (0 a 20) de cada disciplina.", erros=erros)
    with get_conn() as c:
        c.execute("DELETE FROM grades WHERE student_id = ?", (est["id"],))
        c.executemany("INSERT INTO grades (student_id, disciplina, valor) VALUES (?, ?, ?)", [(est["id"], d, v) for d, v in limpas])
    return {"ok": True, "completude": _agente(est).perfil["completude"]}


@app.get("/api/questionario")
def questionario():
    return {"escala": QUESTIONARIO["escala"], "perguntas": perguntas_com_rotulo()}


@app.get("/api/respostas")
def ver_respostas(est=Depends(estudante_atual)):
    _, resp = _dados(est["id"])
    return {"respostas": resp, "completude": _agente(est).perfil["completude"]}


@app.put("/api/respostas")
def guardar_respostas(body: RespostasIn, est=Depends(estudante_atual)):
    for r in body.respostas:
        if r.codigo not in MATRIZ:
            raise erro(422, f"Pergunta desconhecida: {r.codigo}.")
        if not validar_resposta(r.valor):
            raise erro(422, "As respostas devem ser valores de 1 a 5.")
    with get_conn() as c:
        c.executemany("INSERT INTO responses (student_id, question_code, valor) VALUES (?, ?, ?) "
                      "ON CONFLICT(student_id, question_code) DO UPDATE SET valor = excluded.valor",
                      [(est["id"], r.codigo, r.valor) for r in body.respostas])
    return {"ok": True, "completude": _agente(est).perfil["completude"]}


# ----------------------------------------------------------------- agente
@app.get("/api/perfil")
def perfil(est=Depends(estudante_atual)):
    return _agente(est).perfil


@app.get("/api/recomendacoes")
def recomendacoes(est=Depends(estudante_atual)):
    ag = _agente(est)
    res = ag.ciclo(ag.notas, ag.respostas, ag.nome)
    with get_conn() as c:   # regista a análise (rastreabilidade para testes e avaliação)
        c.execute("INSERT INTO analyses (student_id, payload_json) VALUES (?, ?)", (est["id"], json.dumps(
            [{"curso": r["curso_id"], "score": r["score"], "elegibilidade": r["elegibilidade"]["estado"]} for r in res["recomendacoes"]],
            ensure_ascii=False)))
    res["demonstrativo"] = any(r["elegibilidade"]["demonstrativo"] for r in res["recomendacoes"])
    return res


@app.get("/api/recomendacoes/{curso_id}")
def detalhe_recomendacao(curso_id: str, est=Depends(estudante_atual)):
    det = _agente(est).detalhar(curso_id)
    if det is None:
        raise erro(404, "Curso não encontrado no catálogo.")
    return det


@app.post("/api/assistente")
def perguntar(body: PerguntaIn, est=Depends(estudante_atual)):
    ag = _agente(est)
    ctx: dict = {}
    if body.curso_id:
        det = ag.detalhar(body.curso_id)
        if det is None:
            raise erro(404, "Curso não encontrado no catálogo.")
        ctx["curso"] = det
    else:
        ctx["top"] = ag.ciclo(ag.notas, ag.respostas, ag.nome)["recomendacoes"]
    return {**assistente.responder(body.pergunta, ctx), "sugestoes": assistente.SUGESTOES}


@app.post("/api/feedback")
def feedback(body: FeedbackIn, est=Depends(estudante_atual)):
    with get_conn() as c:
        c.execute("INSERT INTO feedback (student_id, utilidade, clareza, comentario) VALUES (?, ?, ?, ?)",
                  (est["id"], body.utilidade, body.clareza, (body.comentario or "").strip() or None))
    return {"ok": True}


# ----------------------------------------------------------------- público
@app.get("/api/info")
def info():
    return {"versao": app.version, "n_cursos": len(CATALOGO), "demonstrativo": any(c.get("demonstrativo") for c in CATALOGO),
            "llm": bool(config.LLM_API_KEY), "escala": config.ESCALA, "pesos": config.PESOS}


@app.get("/api/saude")
def saude():
    return {"estado": "ok"}


# O front-end estático é servido pela mesma aplicação (um único deploy); em deploy separado, desligar com EDUCAIA_SERVE_FRONTEND=0
if config.SERVE_FRONTEND and config.FRONTEND_DIR.is_dir():
    app.mount("/", StaticFiles(directory=str(config.FRONTEND_DIR), html=True), name="frontend")
