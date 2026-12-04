(async () => {
  const eu = await Shell.init("painel"); if (!eu) return;
  const $ = (id) => document.getElementById(id);
  let p;
  try { p = await Api.perfil(); } catch (e) { $("recs-condition-note").textContent = e.message; return; }
  const c = p.completude, ac = p.academico, pq = c.progresso_questionario;

  $("card-progress-pct").textContent = c.percentagem + "%";
  $("card-progress-bar").style.width = c.percentagem + "%";
  Shell.progresso(c);
  $("progress-summary-text").textContent = `${c.preenchidas} de 3 dimensões preenchidas` +
    (c.em_falta.length ? ` · Falta concluir: ${c.em_falta_rotulos.join(", ").toLowerCase()}` : " · Perfil pronto para recomendações");

  const OK = "bg-success-container text-on-success-container", EMP = "bg-warning-container text-on-warning-container", POR = "bg-light-surface-container text-light-on-surface-variant";
  function estado(idBadge, completo, feitas, texto) {
    const el = $(idBadge);
    el.className = `inline-flex items-center px-2.5 py-0.5 rounded-full font-label text-label-md ${completo ? OK : feitas ? EMP : POR}`;
    el.textContent = completo ? "Concluído" : feitas ? "Em progresso" : "Por concluir";
  }
  estado("acad-badge", c.dimensoes.academico, ac.n > 0);
  $("acad-desc").textContent = ac.n > 0
    ? `${ac.n} ${ac.n === 1 ? "disciplina registada" : "disciplinas registadas"} com média geral de ${UI.fmt(ac.media)} valores (escala de 0 a 20).` +
      (c.dimensoes.academico ? "" : " Regista pelo menos 3 disciplinas para concluir.")
    : "Ainda não registaste notas. Introduz as tuas disciplinas e notas de 0 a 20.";
  $("acad-link-label").textContent = ac.n > 0 ? "Rever notas" : "Introduzir notas";

  estado("int-badge", c.dimensoes.interesses, pq.interesses[0]);
  $("int-desc").textContent = c.dimensoes.interesses ? "Áreas de actividade que despertam a tua curiosidade e motivação profissional."
    : `Respondeste a ${pq.interesses[0]} de ${pq.interesses[1]} perguntas sobre interesses.`;
  estado("comp-badge", c.dimensoes.competencias, pq.competencias[0]);
  $("comp-desc").textContent = c.dimensoes.competencias ? "Capacidades práticas, raciocínio lógico e características que reconheces em ti."
    : `Respondeste a ${pq.competencias[0]} de ${pq.competencias[1]} perguntas sobre competências.`;

  // Navegação conforme o estado do perfil
  const cont = $("continue-profile-btn"), recs = $("view-recs-btn");
  if (!c.dimensoes.academico) { cont.href = "desempenho.html"; $("continue-label").textContent = "Introduzir as minhas notas"; }
  else if (!c.dimensoes.interesses || !c.dimensoes.competencias) { cont.href = "questionario.html"; $("continue-label").textContent = "Continuar o questionário vocacional"; }
  else { cont.href = "perfil.html"; $("continue-label").textContent = "Rever o meu perfil"; }

  if (c.preenchidas === 3) {
    recs.disabled = false; recs.removeAttribute("title");
    recs.className = "inline-flex items-center justify-center gap-gutter-sm px-5 py-2.5 rounded bg-light-secondary text-light-on-secondary font-label text-label-lg hover:bg-light-primary transition-colors duration-state-change cursor-pointer";
    recs.innerHTML = '<span class="material-symbols-outlined text-title-lg" aria-hidden="true">auto_awesome</span><span>Ver recomendações</span>';
    recs.addEventListener("click", () => { window.location.href = "recomendacoes.html"; });
    $("recs-condition-note").textContent = "O teu perfil está completo. Podes consultar as cinco recomendações de cursos.";
  } else {
    $("recs-condition-note").textContent = "Nota: O botão “Ver recomendações” fica disponível assim que concluíres as notas escolares e o questionário vocacional.";
  }
})();
