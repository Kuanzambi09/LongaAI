"""Testes da API (autenticação, isolamento entre estudantes, fluxo completo)."""
import json

from app import config
from .conftest import entrar

EX = json.load(open(config.DATA_DIR / "exemplo.json", encoding="utf-8"))


def preencher(client, h):
    assert client.put("/api/notas", json={"notas": EX["notas"]}, headers=h).status_code == 200
    r = client.put("/api/respostas", json={"respostas": [{"codigo": k, "valor": v} for k, v in EX["respostas"].items()]}, headers=h)
    assert r.status_code == 200
    return r.json()


def test_sem_sessao_401(client):
    assert client.get("/api/perfil").status_code == 401
    assert client.get("/api/notas", headers={"Authorization": "Bearer invalido"}).status_code == 401


def test_nome_invalido_422(client):
    assert client.post("/api/entrar", json={"nome": "a"}).status_code == 422
    assert client.post("/api/entrar", json={"nome": "   "}).status_code == 422
    assert client.post("/api/entrar", json={"nome": "<script>"}).status_code == 422
    assert client.post("/api/entrar", json={}).status_code == 422


def test_entrada_por_nome_aceita_acentos(client):
    r = client.post("/api/entrar", json={"nome": "  Ngoma  da Silva "})
    assert r.status_code == 200 and r.json()["estudante"] == {"nome": "Ngoma da Silva", "demo": False}
    assert client.post("/api/entrar", json={"nome": "João António"}).status_code == 200


def test_fluxo_completo(client):
    h = entrar(client)
    assert client.get("/api/eu", headers=h).json()["completude"]["percentagem"] == 0
    assert preencher(client, h)["completude"]["percentagem"] == 100
    res = client.get("/api/recomendacoes", headers=h).json()
    assert len(res["recomendacoes"]) == 5 and res["parcial"] is False and res["demonstrativo"] is True
    det = client.get("/api/recomendacoes/informatica", headers=h).json()
    assert det["compat"]["definitivo"] and det["requisitos"]["itens"]
    assert client.get("/api/recomendacoes/inexistente", headers=h).status_code == 404


def test_validacao_de_notas_devolve_erros_por_linha(client):
    h = entrar(client)
    r = client.put("/api/notas", json={"notas": [{"disciplina": "Matemática", "valor": 25}, {"disciplina": "matematica", "valor": 10}]}, headers=h)
    assert r.status_code == 422
    erros = r.json()["detail"]["erros"]
    assert any(e["campo"] == "valor" and e["linha"] == 0 for e in erros)
    assert any("repetida" in e["mensagem"] for e in erros)


def test_t09_isolamento_entre_estudantes(client):
    a, b = entrar(client, "Aluno A"), entrar(client, "Aluno B")
    preencher(client, a)
    assert client.get("/api/notas", headers=b).json()["notas"] == []
    assert client.get("/api/respostas", headers=b).json()["respostas"] == {}
    assert len(client.get("/api/notas", headers=a).json()["notas"]) == 7


def test_mesmo_nome_nao_partilha_dados_e_demo_e_isolada(client):
    h1, h2 = entrar(client, "Maria"), entrar(client, "Maria")      # homónimos: espaços separados
    preencher(client, h1)
    assert client.get("/api/notas", headers=h2).json()["notas"] == []
    d1, d2 = entrar(client), entrar(client)                        # duas demonstrações não partilham dados
    preencher(client, d1)
    assert client.get("/api/notas", headers=d2).json()["notas"] == []
    assert client.get("/api/eu", headers=d1).json()["demo"] is True


def test_sessao_mantem_os_dados_entre_pedidos(client):
    h = entrar(client, "Paulo"); preencher(client, h)
    assert len(client.get("/api/notas", headers=h).json()["notas"]) == 7      # o mesmo token volta a ver os dados


def test_progresso_parcial_do_questionario(client):
    h = entrar(client)
    client.put("/api/notas", json={"notas": EX["notas"]}, headers=h)
    r = client.put("/api/respostas", json={"respostas": [{"codigo": f"I0{i}", "valor": 4} for i in range(1, 9)]}, headers=h).json()
    c = r["completude"]
    assert c["preenchidas"] == 2 and c["percentagem"] == 67 and c["em_falta"] == ["competencias"]
    rec = client.get("/api/recomendacoes", headers=h).json()
    assert rec["parcial"] is True and all(x["parcial"] for x in rec["recomendacoes"])


def test_resposta_invalida_e_pergunta_desconhecida(client):
    h = entrar(client)
    assert client.put("/api/respostas", json={"respostas": [{"codigo": "I01", "valor": 9}]}, headers=h).status_code == 422
    assert client.put("/api/respostas", json={"respostas": [{"codigo": "X99", "valor": 3}]}, headers=h).status_code == 422


def test_assistente_regras_e_feedback_e_sair(client):
    h = entrar(client); preencher(client, h)
    r = client.post("/api/assistente", json={"pergunta": "O que me falta para ser elegível?", "curso_id": "medicina"}, headers=h).json()
    assert r["origem"] == "regras" and "Biologia" in r["resposta"]
    r = client.post("/api/assistente", json={"pergunta": "Como foi calculada a pontuação?", "curso_id": "informatica"}, headers=h).json()
    assert "0,40" in r["resposta"]
    assert client.post("/api/feedback", json={"utilidade": 5, "clareza": 4, "comentario": "Claro"}, headers=h).status_code == 200
    assert client.post("/api/feedback", json={"utilidade": 7, "clareza": 4}, headers=h).status_code == 422
    assert client.post("/api/sair", headers=h).status_code == 200
    assert client.get("/api/perfil", headers=h).status_code == 401


def test_info_e_questionario_publicos(client):
    assert client.get("/api/info").json()["n_cursos"] == 12
    assert len(client.get("/api/questionario").json()["perguntas"]) == 14
