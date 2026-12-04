"""Módulo de explicação: justifica cada recomendação, indica limitações e orientações de melhoria."""
from .vocacional import ROT_COMPETENCIAS, ROT_INTERESSES


def _n(x) -> str:
    return str(int(x)) if float(x).is_integer() else f"{x:.1f}".replace(".", ",")


def _lista(itens: list[str]) -> str:
    return itens[0] if len(itens) == 1 else ", ".join(itens[:-1]) + " e " + itens[-1]


def explicar_recomendacao(comp: dict, req: dict, perfil: dict, curso: dict) -> dict:
    pos, neg, melhorias = [], [], []

    # interesses
    if perfil["interesses"]["completo"]:
        sc = perfil["interesses"]["scores"]
        altos = [f'{ROT_INTERESSES[a]} ({round(sc[a])}%)' for a in curso["interesses"] if sc.get(a, 0) >= 75]
        baixos = [ROT_INTERESSES[a] for a in curso["interesses"] if sc.get(a, 100) <= 25]
        if altos:
            pos.append(f"Forte afinidade com {_lista(altos)}, {'áreas associadas' if len(altos) > 1 else 'área associada'} a este curso.")
        if baixos:
            neg.append(f"Baixo interesse declarado em {_lista(baixos)}, que é relevante para este curso.")
    # desempenho
    det = (comp.get("detalhe_academico") or {}).get("detalhes", [])
    altas = sorted((d for d in det if d["nota"] >= 14), key=lambda d: -d["nota"] * d["peso"])[:3]
    if altas:
        pos.append("Notas elevadas em " + _lista([f'{d["disciplina"]} ({_n(d["nota"])})' for d in altas])
                   + ", disciplinas relevantes para este curso.")
    for d in det:
        if d["nota"] < 13 and d["peso"] >= 0.15:
            neg.append(f'A nota a {d["disciplina"]} ({_n(d["nota"])}) é baixa numa disciplina com peso relevante neste curso.')
            melhorias.append(f'Reforçar {d["disciplina"]}: rever conteúdos, resolver exercícios de dificuldade progressiva e pedir apoio ao professor.')
    # competências
    if perfil["competencias"]["completo"]:
        sc = perfil["competencias"]["scores"]
        fortes = [ROT_COMPETENCIAS[a].lower() for a in curso["competencias"] if sc.get(a, 0) >= 75]
        fracas = [ROT_COMPETENCIAS[a].lower() for a in curso["competencias"] if sc.get(a, 100) <= 50]
        if fortes:
            pos.append(f"Competências que reconheces em ti e que se alinham com o curso: {_lista(fortes)}.")
        if fracas:
            neg.append(f"Autoavaliação mais baixa em {_lista(fracas)}, competências úteis neste curso.")
    # requisitos
    for i in req["itens"]:
        if i["estado"] == "nao_cumprido":
            melhorias.append(f'Para cumprir o requisito de {i["disciplina"]} (mínimo {_n(i["nota_min"])}, nota actual {_n(i["nota_aluno"])}), '
                             "podes rever conteúdos, praticar com exercícios e procurar apoio docente.")
        elif i["estado"] == "sem_nota" and i["obrigatorio"]:
            melhorias.append(f'Introduz a tua nota a {i["disciplina"]} para confirmar este requisito.')
    if not melhorias:
        melhorias.append("Não foram identificadas fragilidades nas disciplinas relevantes; mantém a regularidade do estudo.")

    if pos and neg:        # equilibra: um ponto forte e o principal ponto de atenção
        resumo = f"{pos[0]} Ponto de atenção: {neg[0][0].lower() + neg[0][1:]}"
    else:
        resumo = " ".join(pos[:2]) if pos else "Compatibilidade moderada com base nos dados disponíveis."
    if req["estado"] == "nao_elegivel":
        resumo += f' Requisito não cumprido — {req["mensagem"]}'
    elif req["estado"] == "nao_confirmado":
        resumo += " Elegibilidade por confirmar."

    limitacoes = [
        "Compatibilidade e elegibilidade são avaliadas em separado: uma não garante a outra.",
        "A sugestão é exploratória; não substitui professores, orientadores nem os critérios oficiais da instituição, e não garante admissão.",
        "Os pesos (40% académico, 35% interesses, 25% competências) são parâmetros de concepção do protótipo, não valores validados cientificamente.",
    ]
    if comp["parcial"]:
        nomes = {"A": "desempenho académico", "I": "interesses", "C": "competências"}
        limitacoes.insert(0, "Cálculo parcial: faltam " + _lista([nomes[d] for d in comp["dimensoes_em_falta"]]) + "; a pontuação não é definitiva.")
    limitacoes += comp["avisos"]
    if req["demonstrativo"]:
        limitacoes.append("Os dados deste curso (instituição e requisitos) são demonstrativos e ainda não foram verificados oficialmente.")
    return {"resumo": resumo, "fatores_positivos": pos, "fatores_negativos": neg,
            "melhorias": melhorias, "limitacoes": limitacoes}
