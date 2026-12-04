"""Testes do núcleo do agente (T01–T08, M01–M05 do documento de especificação)."""
import copy
import json

import pytest

from app.agent import AgenteOrientacao
from app.agent.academico import (analisar_desempenho, calcular_estatisticas, normalizar_disciplina,
                                 pontuacao_academica_curso, validar_nota)
from app.agent.catalogo import CATALOGO, obter_curso
from app.agent.decisao import calcular_compatibilidade, recomendar_cursos
from app.agent.perfil import construir_perfil
from app.agent.requisitos import verificar_requisitos
from app.agent.vocacional import MATRIZ, pontuar_competencias, pontuar_interesses
from app import config

EX = json.load(open(config.DATA_DIR / "exemplo.json", encoding="utf-8"))
NOTAS, RESP = EX["notas"], EX["respostas"]


# ---- T01–T04: análise académica
def test_t01_media_correcta():
    assert calcular_estatisticas([10, 14, 18])["media"] == 14.0


def test_t02_nota_fora_da_escala():
    assert validar_nota(21)[0] is False and validar_nota(-1)[0] is False
    assert validar_nota("abc")[0] is False and validar_nota(None)[0] is False
    assert validar_nota(0)[0] and validar_nota(20)[0]


def test_t03_sem_notas():
    assert "erro" in calcular_estatisticas([])
    ac = analisar_desempenho([])
    assert ac["n"] == 0 and ac["completo"] is False


def test_t04_melhor_e_menor_desempenho():
    ac = analisar_desempenho(NOTAS)
    assert [m["disciplina"] for m in ac["melhores"]] == ["Informática", "Matemática", "Física"]
    assert [m["disciplina"] for m in ac["melhoria"]] == ["Biologia", "Química"]
    assert ac["media"] == 15.43


def test_normalizacao_de_nomes():
    assert normalizar_disciplina("matematica") == "Matemática"
    assert normalizar_disciplina("  PORTUGUES ") == "Língua Portuguesa"


# ---- T05–T06: questionário
def test_t05_pontuacoes_por_matriz():
    i, c = pontuar_interesses(RESP), pontuar_competencias(RESP)
    assert i["tecnologia"] == 100 and i["saude"] == 25 and i["ciencias"] == 75
    assert c["resolucao_problemas"] == 100 and c["comunicacao_equipa"] == 75
    assert len(i) == 8 and len(c) == 6


def test_t06_dimensao_incompleta_nao_vira_zero():
    parcial = {k: v for k, v in RESP.items() if k.startswith("I")}      # sem competências
    p = construir_perfil(NOTAS, parcial)
    assert p["competencias"]["completo"] is False and p["competencias"]["scores"] == {}
    comp = calcular_compatibilidade(p, obter_curso("informatica"))
    assert comp["C"] is None and comp["parcial"] and comp["definitivo"] is False


# ---- M01: fórmula = cálculo manual
def test_m01_formula_igual_ao_calculo_manual():
    p = construir_perfil(NOTAS, RESP)
    curso = obter_curso("informatica")
    # A manual: Mat 17*.35 + Inf 18*.25 + Fís 16*.2 + Ing 15*.1 + Port 15*.1 = 16.65 -> 83.25%
    a = (17 * .35 + 18 * .25 + 16 * .2 + 15 * .1 + 15 * .1) / 20 * 100
    i = 100 * .7 + 75 * .3                                               # tecnologia, ciências
    c = 100 * .3 + 100 * .3 + 100 * .2 + 75 * .2                         # raciocínio, problemas, práticas, organização
    esperado = round(0.40 * a + 0.35 * i + 0.25 * c, 1)
    comp = calcular_compatibilidade(p, curso)
    assert comp["A"] == pytest.approx(a, abs=0.05) and comp["I"] == pytest.approx(i) and comp["C"] == pytest.approx(c)
    assert comp["score"] == esperado


# ---- M02: sem dimensão essencial não há pontuação definitiva
def test_m02_sem_dimensao_essencial():
    p = construir_perfil([], RESP)
    comp = calcular_compatibilidade(p, obter_curso("informatica"))
    assert comp["definitivo"] is False and comp["dimensoes_em_falta"] == ["A"]
    p2 = construir_perfil([], {})
    assert calcular_compatibilidade(p2, obter_curso("informatica"))["score"] is None


# ---- T07, M03, M04: requisitos separados da compatibilidade
def test_m03_requisito_nao_cumprido_separado_da_compatibilidade():
    p = construir_perfil(NOTAS, RESP)
    med = next(r for r in recomendar_cursos(p, CATALOGO, top_n=0) if r["curso"]["id"] == "medicina")
    assert med["compat"]["score"] is not None                       # tem compatibilidade...
    assert med["elegibilidade"]["estado"] == "nao_elegivel"         # ...mas não cumpre Biologia ≥ 14
    assert "Biologia" in med["elegibilidade"]["mensagem"]


def test_t07_curso_sem_requisitos_nao_confirmado():
    r = verificar_requisitos({"Matemática": 17}, obter_curso("agronomia"))
    assert r["estado"] == "nao_confirmado"


def test_m04_curso_sem_fonte_ou_data_nao_confirmado():
    c = copy.deepcopy(obter_curso("informatica"))
    c.update(demonstrativo=False, fonte=None, verificado_em=None)
    assert verificar_requisitos({"Matemática": 17, "Física": 16}, c)["estado"] == "nao_confirmado"
    c.update(fonte="Edital 2026", verificado_em="2026-12-01")
    assert verificar_requisitos({"Matemática": 17, "Física": 16}, c)["estado"] == "elegivel"


def test_nota_em_falta_nos_requisitos_nao_confirmado():
    assert verificar_requisitos({"Matemática": 17}, obter_curso("informatica"))["estado"] == "nao_confirmado"


# ---- T08, M05: recálculo e explicação
def test_t08_alterar_notas_recalcula():
    ag = AgenteOrientacao()
    antes = ag.ciclo(NOTAS, RESP)["recomendacoes"][0]
    notas2 = [dict(n, valor=10) if n["disciplina"] in ("Matemática", "Informática", "Física") else n for n in NOTAS]
    depois = AgenteOrientacao().ciclo(notas2, RESP)["recomendacoes"]
    assert next(r for r in depois if r["curso_id"] == antes["curso_id"])["score"] < antes["score"] or depois[0]["curso_id"] != antes["curso_id"]


def test_m05_recomendacao_com_justificacao_e_limitacoes():
    ag = AgenteOrientacao()
    res = ag.ciclo(NOTAS, RESP)
    assert len(res["recomendacoes"]) == 5 and len(res["trace"]) == 5
    det = ag.detalhar("informatica")
    assert det["explicacao"]["fatores_positivos"] and det["explicacao"]["limitacoes"]
    assert det["formula"].startswith("P =") and det["posicao"] >= 1


def test_ordenacao_determinista_e_nao_oculta_nao_elegiveis():
    a = AgenteOrientacao(top_n=12).ciclo(NOTAS, RESP)["recomendacoes"]
    b = AgenteOrientacao(top_n=12).ciclo(NOTAS, RESP)["recomendacoes"]
    assert [r["curso_id"] for r in a] == [r["curso_id"] for r in b]
    assert {"elegivel", "nao_elegivel", "nao_confirmado"} <= {r["elegibilidade"]["estado"] for r in a}
    scores = [r["score"] for r in a]
    assert scores == sorted(scores, reverse=True)


# ---- integridade do catálogo
def test_catalogo_pesos_somam_um_e_campos_validos():
    for c in CATALOGO:
        for chave in ("interesses", "competencias", "disciplinas"):
            assert sum(c[chave].values()) == pytest.approx(1.0), (c["id"], chave)
        assert set(c["interesses"]) <= {a for d, a in MATRIZ.values() if d == "interesses"}
        assert set(c["competencias"]) <= {a for d, a in MATRIZ.values() if d == "competencias"}
        assert c["fonte"] and "demonstrativo" in c
