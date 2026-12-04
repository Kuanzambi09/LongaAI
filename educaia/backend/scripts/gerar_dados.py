"""Gera app/data/*.json a partir de definições compactas (os JSON resultantes são editáveis à mão)."""
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "app" / "data"
FONTE = "Exemplo demonstrativo — requisitos a confirmar com a instituição"


def curso(id, nome, inst, area, desc, interesses, competencias, disciplinas, requisitos):
    return {
        "id": id, "nome": nome, "instituicao": inst, "nivel": "Licenciatura", "area": area,
        "descricao": desc, "interesses": interesses, "competencias": competencias,
        "disciplinas": disciplinas,
        "requisitos": [{"disciplina": d, "nota_min": m, "obrigatorio": True} for d, m in requisitos],
        "fonte": FONTE, "verificado_em": None, "demonstrativo": True,
    }


UNIKIVI = "Universidade Kimpa Vita — Uíge"
TBC = "Instituição a confirmar"
catalogo = [
    curso("informatica", "Engenharia Informática", UNIKIVI, "Tecnologia",
          "Programação, sistemas e redes, com forte componente de matemática e lógica.",
          {"tecnologia": .7, "ciencias": .3},
          {"raciocinio_logico": .3, "resolucao_problemas": .3, "atividades_praticas": .2, "organizacao_analise": .2},
          {"Matemática": .35, "Informática": .25, "Física": .2, "Língua Inglesa": .1, "Língua Portuguesa": .1},
          [("Matemática", 12), ("Física", 10)]),
    curso("gestao", "Gestão e Informática Aplicada", "Instituto Superior Politécnico do Uíge", "Gestão e Tecnologia",
          "Organização de projectos e recursos com apoio de ferramentas digitais.",
          {"gestao": .6, "tecnologia": .4},
          {"organizacao_analise": .35, "comunicacao_equipa": .25, "resolucao_problemas": .2, "raciocinio_logico": .2},
          {"Matemática": .3, "Língua Portuguesa": .25, "Informática": .25, "Língua Inglesa": .2},
          [("Matemática", 10), ("Língua Portuguesa", 10)]),
    curso("agronomia", "Engenharia Agronómica", UNIKIVI, "Agricultura e Ambiente",
          "Produção agrícola, solos e gestão sustentável de recursos naturais.",
          {"agricultura": .6, "ciencias": .4},
          {"atividades_praticas": .35, "resolucao_problemas": .25, "organizacao_analise": .2, "raciocinio_logico": .2},
          {"Biologia": .3, "Química": .25, "Matemática": .25, "Física": .1, "Língua Portuguesa": .1},
          []),   # sem requisitos registados -> "não confirmado" (demonstra a regra)
    curso("matematica", "Licenciatura em Ensino de Matemática", "Instituto Superior de Ciências da Educação do Uíge", "Educação",
          "Formação de professores de Matemática para o ensino secundário.",
          {"educacao": .6, "ciencias": .4},
          {"comunicacao_equipa": .3, "raciocinio_logico": .3, "organizacao_analise": .2, "criatividade": .2},
          {"Matemática": .55, "Física": .15, "Língua Portuguesa": .3},
          [("Matemática", 12)]),
    curso("medicina", "Medicina", "Faculdade de Medicina — referência nacional", "Saúde",
          "Formação médica com forte base em biologia e química.",
          {"saude": .7, "ciencias": .3},
          {"organizacao_analise": .3, "resolucao_problemas": .25, "raciocinio_logico": .2, "comunicacao_equipa": .25},
          {"Biologia": .35, "Química": .35, "Matemática": .15, "Física": .15},
          [("Biologia", 14), ("Química", 14)]),
    curso("enfermagem", "Enfermagem", TBC, "Saúde",
          "Cuidados de saúde, prevenção e acompanhamento de pessoas.",
          {"saude": .8, "ciencias": .2},
          {"comunicacao_equipa": .35, "organizacao_analise": .25, "resolucao_problemas": .2, "atividades_praticas": .2},
          {"Biologia": .4, "Química": .25, "Língua Portuguesa": .2, "Matemática": .15},
          [("Biologia", 10), ("Química", 10)]),
    curso("direito", "Direito", TBC, "Direito e Sociedade",
          "Estudo das leis, das instituições e da justiça.",
          {"direito": .7, "comunicacao": .3},
          {"comunicacao_equipa": .3, "organizacao_analise": .3, "raciocinio_logico": .2, "criatividade": .2},
          {"Língua Portuguesa": .5, "História": .25, "Língua Inglesa": .15, "Filosofia": .1},
          [("Língua Portuguesa", 12)]),
    curso("economia", "Economia", TBC, "Gestão e Negócios",
          "Análise de mercados, finanças e políticas económicas.",
          {"gestao": .7, "direito": .3},
          {"raciocinio_logico": .3, "organizacao_analise": .3, "resolucao_problemas": .2, "comunicacao_equipa": .2},
          {"Matemática": .5, "Língua Portuguesa": .2, "Língua Inglesa": .15, "Informática": .15},
          [("Matemática", 12)]),
    curso("civil", "Engenharia Civil", TBC, "Engenharia",
          "Projecto e construção de edifícios, estradas e infra-estruturas.",
          {"ciencias": .5, "tecnologia": .3, "gestao": .2},
          {"raciocinio_logico": .3, "resolucao_problemas": .3, "atividades_praticas": .3, "organizacao_analise": .1},
          {"Matemática": .4, "Física": .4, "Química": .1, "Língua Portuguesa": .1},
          [("Matemática", 12), ("Física", 12)]),
    curso("comunicacao", "Comunicação Social", TBC, "Comunicação e Criatividade",
          "Jornalismo, produção de conteúdos e comunicação institucional.",
          {"comunicacao": .8, "direito": .2},
          {"comunicacao_equipa": .35, "criatividade": .35, "organizacao_analise": .15, "atividades_praticas": .15},
          {"Língua Portuguesa": .55, "Língua Inglesa": .25, "Informática": .1, "História": .1},
          [("Língua Portuguesa", 12)]),
    curso("educacao", "Ciências da Educação", TBC, "Educação",
          "Ensino, pedagogia e apoio à aprendizagem.",
          {"educacao": .7, "comunicacao": .3},
          {"comunicacao_equipa": .4, "organizacao_analise": .3, "criatividade": .3},
          {"Língua Portuguesa": .5, "Língua Inglesa": .2, "Matemática": .15, "História": .15},
          [("Língua Portuguesa", 10)]),
    curso("ambiente", "Engenharia do Ambiente", TBC, "Agricultura e Ambiente",
          "Gestão ambiental, recursos hídricos e sustentabilidade.",
          {"agricultura": .6, "ciencias": .4},
          {"atividades_praticas": .3, "resolucao_problemas": .3, "raciocinio_logico": .2, "organizacao_analise": .2},
          {"Biologia": .3, "Química": .3, "Matemática": .25, "Física": .15},
          [("Matemática", 10), ("Biologia", 10)]),
]

INTERESSES = {
    "tecnologia": ("Tecnologia e computadores", "Gosto de explorar como funcionam computadores, aplicações ou sistemas digitais."),
    "saude": ("Saúde e bem-estar", "Interesso-me por temas ligados à saúde, prevenção de doenças e cuidado com as pessoas."),
    "ciencias": ("Ciências e investigação", "Sinto curiosidade em investigar fenómenos naturais, fazer experiências e compreender causas."),
    "educacao": ("Educação e ensino", "Gosto de explicar conteúdos a colegas e ajudar outras pessoas a aprender."),
    "gestao": ("Gestão e negócios", "Interesso-me por organizar projectos, gerir recursos ou planear iniciativas económicas."),
    "agricultura": ("Agricultura e ambiente", "Tenho interesse por produção agrícola sustentável, solos e preservação do ambiente."),
    "direito": ("Direito e sociedade", "Acompanho questões sociais, leis, cidadania e funcionamento das instituições."),
    "comunicacao": ("Comunicação e criatividade", "Gosto de escrever, apresentar ideias ou criar conteúdos visuais e comunicativos."),
}
COMPETENCIAS = {
    "resolucao_problemas": ("Resolução de problemas", "Consigo manter a calma e procurar soluções quando encontro um problema difícil."),
    "raciocinio_logico": ("Raciocínio lógico", "Tenho facilidade em seguir sequências lógicas, padrões numéricos ou argumentos estruturados."),
    "comunicacao_equipa": ("Comunicação e trabalho em equipa", "Comunico as minhas ideias com clareza e colaboro bem em trabalhos de grupo."),
    "criatividade": ("Criatividade", "Costumo propor formas diferentes ou originais de realizar uma tarefa."),
    "organizacao_analise": ("Organização e análise", "Organizo os meus estudos por etapas e analiso informações antes de decidir."),
    "atividades_praticas": ("Actividades práticas", "Aprendo melhor quando aplico a teoria em exercícios práticos ou projectos reais."),
}
perguntas = []
for i, (area, (rot, txt)) in enumerate(INTERESSES.items(), 1):
    perguntas.append({"codigo": f"I{i:02d}", "dimensao": "interesses", "area": area, "texto": txt})
for i, (area, (rot, txt)) in enumerate(COMPETENCIAS.items(), 1):
    perguntas.append({"codigo": f"C{i:02d}", "dimensao": "competencias", "area": area, "texto": txt})

questionario = {
    "escala": [{"valor": 1, "rotulo": "Discordo"}, {"valor": 2, "rotulo": "Discordo parcialmente"},
               {"valor": 3, "rotulo": "Neutro"}, {"valor": 4, "rotulo": "Concordo"},
               {"valor": 5, "rotulo": "Concordo totalmente"}],
    "rotulos_interesses": {a: r for a, (r, _) in INTERESSES.items()},
    "rotulos_competencias": {a: r for a, (r, _) in COMPETENCIAS.items()},
    "perguntas": perguntas,
}
exemplo = {
    "notas": [{"disciplina": d, "valor": v} for d, v in
              [("Matemática", 17), ("Física", 16), ("Informática", 18), ("Língua Portuguesa", 15),
               ("Química", 14), ("Biologia", 13), ("Língua Inglesa", 15)]],
    "respostas": dict(zip([p["codigo"] for p in perguntas], [5, 2, 4, 4, 4, 3, 2, 3, 5, 5, 4, 4, 4, 5])),
}
for nome, obj in (("catalogo", catalogo), ("questionario", questionario), ("exemplo", exemplo)):
    (OUT / f"{nome}.json").write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
print("ok:", len(catalogo), "cursos,", len(perguntas), "perguntas")
