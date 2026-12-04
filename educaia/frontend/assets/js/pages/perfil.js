(async () => {
  const eu = await Shell.init("perfil"); if (!eu) return;
  const $ = (id) => document.getElementById(id);
  let p;
  try { p = await Api.perfil(); } catch (e) { $("perfil-corpo").innerHTML = UI.aviso("error", UI.esc(e.message)); return; }
  const c = p.completude, ac = p.academico, t = p.textos;

  $("perfil-badge").className = "inline-flex items-center gap-gutter-xs px-3 py-1 rounded-full font-label text-label-md " +
    (c.percentagem === 100 ? "bg-success-container text-on-success-container" : "bg-warning-container text-on-warning-container");
  $("perfil-badge").innerHTML = `<span class="material-symbols-outlined text-body-md" aria-hidden="true">${c.percentagem === 100 ? "check_circle" : "pending"}</span><span>${c.percentagem}% completo</span>`;
  $("btn-recs").classList.toggle("hidden", c.preenchidas === 0);

  const titulo = (txt, cls = "text-light-secondary") => `<h3 class="font-label text-label-md ${cls}">${txt}</h3>`;
  const linha = (nome, val, ult) => `<li class="flex items-center justify-between py-1.5 ${ult ? "" : "border-b border-light-surface-container-low"}"><span class="font-body text-body-md text-light-on-surface">${UI.esc(nome)}</span><span class="font-mono text-body-md tabular-nums">${val}</span></li>`;
  const paragrafo = (txt) => `<p class="font-body text-body-md text-light-on-surface-variant text-pretty">${UI.esc(txt)}</p>`;
  const pendente = (txt, href, cta) => `<div class="flex flex-col gap-gutter-sm">${paragrafo(txt)}<a href="${href}" class="font-label text-label-lg text-light-tertiary hover:text-light-primary inline-flex items-center gap-gutter-xs">${cta}<span class="material-symbols-outlined text-body-lg" aria-hidden="true">chevron_right</span></a></div>`;
  const cabecalho = (icone, cls, nome) => `<header class="flex items-center gap-gutter-sm pb-gutter-sm border-b border-light-surface-container-high"><span class="w-9 h-9 rounded ${cls} flex items-center justify-center" aria-hidden="true"><span class="material-symbols-outlined text-title-lg">${icone}</span></span><h2 class="font-headline text-title-md text-light-on-surface">${nome}</h2></header>`;

  // 1. Desempenho académico
  let a = cabecalho("school", "bg-primary-95 text-light-primary", "Desempenho académico");
  if (ac.n === 0) a += pendente("Ainda não registaste notas.", "desempenho.html", "Introduzir notas");
  else {
    a += `<div class="bg-light-surface-container-low rounded p-gutter-md flex items-center justify-between"><span class="font-label text-label-lg text-light-on-surface-variant">Média geral</span><span class="font-mono text-headline-md text-light-primary tabular-nums">${UI.fmt(ac.media)} / 20</span></div>`;
    if (!c.dimensoes.academico) a += UI.aviso("warning", "Regista pelo menos 3 disciplinas para concluir esta dimensão.");
    a += `<div class="flex flex-col gap-gutter-xs">${titulo("Disciplinas com melhor desempenho")}<ul>${ac.melhores.map((m, i) => linha(m.disciplina, `<span class="text-light-primary">${UI.fmt(m.valor)}</span>`, i === ac.melhores.length - 1)).join("")}</ul></div>`;
    if (ac.melhoria.length) a += `<div class="flex flex-col gap-gutter-xs pt-gutter-xs">${titulo("Podem necessitar de melhoria", "text-warning")}<ul>${ac.melhoria.map((m, i) => linha(m.disciplina, `<span class="text-light-on-surface-variant">${UI.fmt(m.valor)}</span>`, i === ac.melhoria.length - 1)).join("")}</ul></div>`;
  }

  // 2. Interesses
  const I = p.interesses; let b = cabecalho("interests", "bg-secondary-95 text-light-secondary", "Interesses pessoais");
  if (!I.lista.length) b += pendente("Ainda não respondeste às perguntas sobre interesses.", "questionario.html", "Responder questionário");
  else {
    if (!I.completo) b += UI.aviso("warning", `Questionário em curso: ${I.respondidas} de ${I.total} respostas sobre interesses.`);
    const barraI = (x, i) => `<div class="flex flex-col gap-gutter-xs"><div class="flex justify-between"><span class="font-body text-body-md text-light-on-surface">${UI.esc(x.rotulo)}</span><span class="font-mono text-label-md ${i < 2 ? "text-light-secondary" : "text-light-tertiary"} tabular-nums">${Math.round(x.score)}%</span></div>${UI.barra(x.score, i < 2 ? "bg-light-secondary" : "bg-light-tertiary")}</div>`;
    b += `<div class="flex flex-col gap-gutter-sm">${titulo("Áreas com maior afinidade")}${I.lista.slice(0, 3).map(barraI).join("")}</div>`;
    if (I.lista.length > 3) b += `<details class="font-body text-body-md"><summary class="cursor-pointer font-label text-label-lg text-light-tertiary">Ver todas as áreas</summary><div class="flex flex-col gap-gutter-sm pt-gutter-sm">${I.lista.slice(3).map((x) => barraI(x, 3)).join("")}</div></details>`;
    if (t.preferencias) b += `<div class="flex flex-col gap-gutter-xs pt-gutter-xs">${titulo("Preferências identificadas", "text-light-on-surface-variant")}${paragrafo(t.preferencias)}</div>`;
  }

  // 3. Competências
  const C = p.competencias; let d = cabecalho("psychology", "bg-tertiary-95 text-light-tertiary", "Competências percebidas");
  if (!C.lista.length) d += pendente("Ainda não respondeste às perguntas sobre competências.", "questionario.html", "Avaliar competências");
  else {
    if (!C.completo) d += UI.aviso("warning", `Questionário em curso: ${C.respondidas} de ${C.total} respostas sobre competências.`);
    const CH = ["bg-primary-95 text-light-primary", "bg-secondary-95 text-light-secondary", "bg-tertiary-95 text-light-tertiary"];
    const fortes = C.lista.filter((x) => x.score >= 75);
    d += `<div class="flex flex-col gap-gutter-xs">${titulo("Competências mais destacadas")}<div class="flex flex-wrap gap-gutter-xs">${fortes.length ? fortes.map((x, i) => `<span class="px-3 py-1 rounded-full ${CH[i % 3]} font-label text-label-md">${UI.esc(x.rotulo)}</span>`).join("") : '<span class="font-body text-body-md text-light-on-surface-variant">Nenhuma com autoavaliação elevada.</span>'}</div></div>`;
    if (t.caracteristicas) d += `<div class="flex flex-col gap-gutter-xs">${titulo("Características identificadas", "text-light-on-surface-variant")}${paragrafo(t.caracteristicas)}</div>`;
    if (t.desenvolvimento) d += `<div class="flex flex-col gap-gutter-xs">${titulo("Áreas de desenvolvimento", "text-warning")}${paragrafo(t.desenvolvimento)}</div>`;
  }

  const sec = (h) => `<section class="${UI.CARTAO} h-full">${h}</section>`;
  $("perfil-corpo").innerHTML = sec(a) + sec(b) + sec(d);
  $("perfil-nota").innerHTML = "Os textos desta página resumem as tuas respostas e notas; não constituem diagnóstico psicológico nem teste de aptidão.";
})();
