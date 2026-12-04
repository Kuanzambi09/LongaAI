"""Verificador de requisitos formais — separado da compatibilidade (elegível / não elegível / não confirmado)."""


def verificar_requisitos(por_disciplina: dict, curso: dict) -> dict:
    reqs = curso.get("requisitos", [])
    fonte, data, demo = curso.get("fonte"), curso.get("verificado_em"), bool(curso.get("demonstrativo"))
    itens = []
    for r in reqs:
        nota = por_disciplina.get(r["disciplina"])
        estado = "sem_nota" if nota is None else ("cumprido" if nota >= r["nota_min"] else "nao_cumprido")
        itens.append({"disciplina": r["disciplina"], "nota_min": r["nota_min"],
                      "obrigatorio": r.get("obrigatorio", True), "nota_aluno": nota, "estado": estado})
    obrig = [i for i in itens if i["obrigatorio"]]
    nao_cumpridos = [i for i in obrig if i["estado"] == "nao_cumprido"]
    sem_nota = [i for i in obrig if i["estado"] == "sem_nota"]

    if not (demo or (fonte and data)):
        estado, msg = "nao_confirmado", "Requisitos sem fonte ou data de verificação; não é possível confirmar a elegibilidade."
    elif not reqs:
        estado, msg = "nao_confirmado", "Os requisitos de acesso deste curso ainda não estão registados no catálogo."
    elif nao_cumpridos:
        i = nao_cumpridos[0]
        estado, msg = "nao_elegivel", f"{i['disciplina']}: nota {i['nota_aluno']:g} abaixo do mínimo de {i['nota_min']:g}."
    elif sem_nota:
        estado, msg = "nao_confirmado", "Falta nota em: " + ", ".join(i["disciplina"] for i in sem_nota) + "."
    else:
        estado, msg = "elegivel", "Os requisitos registados são satisfeitos pelas notas introduzidas."
    return {"estado": estado, "mensagem": msg, "itens": itens, "fonte": fonte,
            "verificado_em": data, "demonstrativo": demo}
