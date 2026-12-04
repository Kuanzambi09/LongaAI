(async () => {
  const eu = await Shell.init("recomendacoes"); if (!eu) return;
  const $ = (id) => document.getElementById(id);
  const id = new URLSearchParams(location.search).get("curso") || (() => { try { return localStorage.getItem("educaia_selected_course"); } catch (e) { return null; } })();
  const raiz = $("detalhe");
  if (!id) { raiz.innerHTML = UI.vazio("Nenhum curso seleccionado", "Escolhe um curso na lista de recomendações.", "recomendacoes.html", "Ver recomendações"); return; }
  let r;
  try { r = await Api.detalhe(id); } catch (e) { raiz.innerHTML = UI.aviso("error", UI.esc(e.message)) + `<a class="${UI.BTN_SECUNDARIO} self-start" href="recomendacoes.html">Voltar às recomendações</a>`; return; }

  const { compat: cp, requisitos: rq, explicacao: ex } = r;
  const s = cp.score == null ? null : Math.round(cp.score);
  const th = (t, cls = "") => `<th scope="col" class="py-2 pr-4 font-label text-label-md text-light-on-surface-variant ${cls}">${t}</th>`;
  const td = (t, cls = "") => `<td class="py-2 pr-4 font-body text-body-md text-light-on-surface ${cls}">${t}</td>`;
  const mono = "font-mono tabular-nums text-right";
  const seccao = (titulo, corpo) => `<section class="${UI.CARTAO}"><h2 class="font-headline text-title-lg text-light-on-surface">${titulo}</h2>${corpo}</section>`;
  const tabela = (cab, linhas) => `<div class="overflow-x-auto"><table class="w-full text-left"><thead><tr class="border-b border-light-outline-variant">${cab}</tr></thead><tbody>${linhas}</tbody></table></div>`;

  document.title = `EducaIA — ${r.nome}`;
  let h = `<a href="recomendacoes.html" class="inline-flex items-center gap-gutter-xs font-label text-label-lg text-light-tertiary hover:text-light-primary self-start"><span class="material-symbols-outlined text-body-lg" aria-hidden="true">arrow_back</span>Voltar às recomendações</a>
  <header class="${UI.CARTAO}">
    <div class="flex flex-wrap items-start justify-between gap-gutter-md">
      <div class="flex flex-col gap-gutter-xs max-w-prose"><h1 class="font-headline text-headline-lg text-light-primary">${UI.esc(r.nome)}</h1>
        <p class="font-body text-body-md text-light-on-surface-variant">${UI.esc(r.instituicao)}${rq.demonstrativo ? " (Exemplo demonstrativo)" : ""} · ${UI.esc(r.area)}</p>
        <p class="font-body text-body-md text-light-on-surface">${UI.esc(r.descricao)}</p></div>
      <div class="flex flex-wrap items-center gap-gutter-md">
        <div class="flex flex-col items-end gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface-variant">Compatibilidade${cp.parcial ? " (parcial)" : ""}</span>
          <div class="flex items-center gap-gutter-sm"><div class="w-24">${UI.barra(s ?? 0, UI.corBarra(s ?? 0), "h-2.5")}</div><span class="font-mono text-title-lg ${UI.corTexto(s ?? 0)} tabular-nums">${s == null ? "—" : s + "%"}</span></div></div>
        <div class="flex flex-col items-end gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface-variant">Elegibilidade</span>${UI.badgeEstado(rq.estado)}</div>
      </div>
    </div>
    <p class="font-body text-label-md text-light-on-surface-variant">Posição ${r.posicao} de ${r.total_cursos} cursos avaliados.</p>
  </header>`;

  // Porquê
  let por = "";
  if (ex.fatores_positivos.length) por += `<div class="flex flex-col gap-gutter-xs"><h3 class="font-label text-label-md text-light-secondary">O que favorece esta sugestão</h3>${UI.lista(ex.fatores_positivos)}</div>`;
  if (ex.fatores_negativos.length) por += `<div class="flex flex-col gap-gutter-xs"><h3 class="font-label text-label-md text-warning">Pontos de atenção</h3>${UI.lista(ex.fatores_negativos)}</div>`;
  if (!por) por = `<p class="font-body text-body-md text-light-on-surface-variant">Esta sugestão resulta do ajuste geral do teu perfil; não há factores particularmente fortes ou fracos a destacar.</p>`;
  h += seccao("Porque aparece nas tuas sugestões", por);

  // Cálculo
  const dims = [["A", "Desempenho académico"], ["I", "Interesses"], ["C", "Competências"]];
  const linhasCalc = dims.map(([k, n]) => cp[k] == null
    ? `<tr class="border-b border-light-surface-container-high">${td(n)}${td("Sem dados", "text-light-on-surface-variant")}${td(Math.round(cp.pesos[k] * 100) + "%", mono)}${td("—", mono)}</tr>`
    : `<tr class="border-b border-light-surface-container-high">${td(n)}${td(UI.fmt(cp[k]) + "%", mono)}${td(Math.round(cp.pesos[k] * 100) + "%", mono)}${td(UI.fmt(cp.contribuicoes[k]), mono)}</tr>`).join("");
  let calc = `<p class="font-body text-body-md text-light-on-surface-variant">${r.formula}${cp.parcial ? " (pesos renormalizados porque falta uma dimensão)" : ""}${cp.score != null ? ` → <strong class="font-mono">${UI.fmt(cp.score)}%</strong>` : ""}</p>`;
  calc += tabela(th("Dimensão") + th("Pontuação", "text-right") + th("Peso", "text-right") + th("Contributo", "text-right"), linhasCalc);
  const da = cp.detalhe_academico;
  if (da && da.detalhes.length) {
    calc += `<details class="font-body text-body-md"><summary class="cursor-pointer font-label text-label-lg text-light-tertiary">Ver disciplinas consideradas</summary><div class="pt-gutter-sm flex flex-col gap-gutter-sm">` +
      tabela(th("Disciplina") + th("Nota", "text-right") + th("Peso no curso", "text-right"), da.detalhes.map((x) => `<tr class="border-b border-light-surface-container-high">${td(UI.esc(x.disciplina))}${td(UI.fmtNota(x.nota), mono)}${td(Math.round(x.peso * 100) + "%", mono)}</tr>`).join("")) +
      (da.em_falta.length ? `<p class="text-light-on-surface-variant">Sem nota (não contam como zero): ${UI.esc(da.em_falta.join(", "))}.</p>` : "") + `</div></details>`;
  }
  h += seccao("Como foi calculada a compatibilidade", calc);

  // Requisitos
  const EST = { cumprido: "✓ Cumprido", nao_cumprido: "✗ Não cumprido", sem_nota: "— Sem nota" };
  let req = `<p class="font-body text-body-md text-light-on-surface">${UI.esc(rq.mensagem)}</p>`;
  if (rq.itens.length) req += tabela(th("Disciplina") + th("Mínimo", "text-right") + th("A tua nota", "text-right") + th("Estado"),
    rq.itens.map((i) => `<tr class="border-b border-light-surface-container-high">${td(UI.esc(i.disciplina))}${td(UI.fmtNota(i.nota_min), mono)}${td(i.nota_aluno == null ? "—" : UI.fmtNota(i.nota_aluno), mono)}${td(EST[i.estado], i.estado === "nao_cumprido" ? "text-light-error" : i.estado === "cumprido" ? "text-success" : "text-light-on-surface-variant")}</tr>`).join(""));
  req += `<p class="font-body text-label-md text-light-on-surface-variant">Fonte: ${UI.esc(rq.fonte || "não indicada")} · Verificado em: ${UI.esc(rq.verificado_em || "data não registada")}. Confirma sempre os critérios oficiais com a instituição.</p>`;
  h += seccao("Requisitos de acesso (elegibilidade)", req);

  h += seccao("O que podes fazer", UI.lista(ex.melhorias));
  h += seccao("Limitações a ter em conta", UI.lista(ex.limitacoes));

  // Assistente
  h += `<section class="${UI.CARTAO}" aria-labelledby="chat-titulo"><h2 id="chat-titulo" class="font-headline text-title-lg text-light-on-surface">Perguntar sobre este curso</h2>
    <p class="font-body text-body-md text-light-on-surface-variant">O assistente apenas explica os resultados acima; não decide nem garante admissão.</p>
    <div id="chat-sugestoes" class="flex flex-wrap gap-gutter-sm"></div>
    <div id="chat-log" class="flex flex-col gap-gutter-sm" aria-live="polite"></div>
    <form id="chat-form" class="flex flex-wrap gap-gutter-sm"><label class="flex-1 min-w-[12rem]"><span class="sr-only">A tua pergunta</span>
      <input id="chat-input" type="text" maxlength="300" placeholder="Escreve a tua pergunta…" class="w-full px-3.5 py-2.5 rounded bg-light-surface border border-light-outline-variant text-light-on-surface font-body text-body-md"></label>
      <button type="submit" class="${UI.BTN_PRIMARIO}">Perguntar</button></form></section>`;
  raiz.innerHTML = h;

  const log = $("chat-log");
  const bolha = (texto, eu_, nota) => {
    const el = document.createElement("div");
    el.className = `max-w-prose rounded-md p-gutter-md font-body text-body-md ${eu_ ? "self-end bg-primary-95 text-light-on-surface" : "self-start bg-light-surface-container-low text-light-on-surface"}`;
    el.textContent = texto;
    if (nota) { const n = document.createElement("p"); n.className = "pt-gutter-xs font-body text-label-md text-light-on-surface-variant"; n.textContent = nota; el.appendChild(n); }
    log.appendChild(el); return el;
  };
  async function perguntar(texto) {
    texto = texto.trim(); if (texto.length < 2) return;
    bolha(texto, true); const espera = bolha("A pensar…", false);
    try {
      const a = await Api.perguntar(texto, r.curso_id);
      espera.remove();
      bolha(a.resposta, false, a.origem === "llm" ? "Resposta gerada por modelo de linguagem a partir dos dados desta página." : "Resposta gerada pelas regras do sistema a partir dos dados desta página.");
    } catch (e) { espera.remove(); bolha(e.message, false); }
  }
  ["Porque é que este curso aparece nas minhas sugestões?", "O que me falta para ser elegível?", "Como posso melhorar as minhas hipóteses?", "Como foi calculada a pontuação?"].forEach((q) => {
    const b = document.createElement("button"); b.type = "button"; b.textContent = q;
    b.className = "px-3 py-1.5 rounded-full border border-light-outline-variant bg-light-surface text-light-primary font-label text-label-md hover:bg-light-surface-container-low cursor-pointer";
    b.onclick = () => perguntar(q); $("chat-sugestoes").appendChild(b);
  });
  $("chat-form").addEventListener("submit", (e) => { e.preventDefault(); const i = $("chat-input"); const t = i.value; i.value = ""; perguntar(t); });
})();
