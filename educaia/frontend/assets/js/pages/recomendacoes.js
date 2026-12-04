(async () => {
  const eu = await Shell.init("recomendacoes"); if (!eu) return;
  const $ = (id) => document.getElementById(id);
  const raiz = $("lista"), avisos = $("avisos");
  let d;
  try { d = await Api.recomendacoes(); } catch (e) { raiz.innerHTML = UI.aviso("error", UI.esc(e.message)); return; }
  const itens = d.recomendacoes, c = d.perfil.completude;

  if (!itens.length || itens.every((i) => i.score == null)) {
    raiz.innerHTML = UI.vazio("Ainda não há dados suficientes", "Introduz as tuas notas e responde ao questionário para o EducaIA poder sugerir cursos.", c.dimensoes.academico ? "questionario.html" : "desempenho.html", c.dimensoes.academico ? "Responder ao questionário" : "Introduzir notas");
    return;
  }
  if (d.parcial) avisos.innerHTML += UI.aviso("warning", `<strong>Compatibilidade parcial:</strong> faltam ${UI.esc(c.em_falta_rotulos.join(", ").toLowerCase())}. As pontuações abaixo não são definitivas — <a class="underline font-bold" href="${c.dimensoes.academico ? "questionario.html" : "desempenho.html"}">completa o teu perfil</a>.`);
  if (d.demonstrativo) avisos.innerHTML += UI.aviso("info", "<strong>Dados demonstrativos:</strong> as instituições, cursos e estados de elegibilidade abaixo são exemplos ilustrativos de apoio à decisão e não constituem requisitos oficiais nem garantia de admissão.");

  raiz.innerHTML = itens.map((r, i) => {
    const s = r.score == null ? null : Math.round(r.score);
    return `<article class="${UI.CARTAO}">
      <div class="flex flex-wrap items-start justify-between gap-gutter-md">
        <div class="flex flex-col gap-gutter-xs">
          <h2 class="font-headline text-title-lg text-light-primary">${i + 1}. ${UI.esc(r.nome)}</h2>
          <p class="font-body text-body-md text-light-on-surface-variant">${UI.esc(r.instituicao)}${r.elegibilidade.demonstrativo ? " (Exemplo demonstrativo)" : ""}</p>
        </div>
        <div class="flex flex-wrap items-center gap-gutter-md">
          <div class="flex flex-col items-end gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface-variant">Compatibilidade${r.parcial ? " (parcial)" : ""}</span>
            <div class="flex items-center gap-gutter-sm"><div class="w-24">${UI.barra(s ?? 0, UI.corBarra(s ?? 0), "h-2.5")}</div>
              <span class="font-mono text-title-lg ${UI.corTexto(s ?? 0)} tabular-nums">${s == null ? "—" : s + "%"}</span></div></div>
          <div class="flex flex-col items-end gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface-variant">Elegibilidade</span>${UI.badgeEstado(r.elegibilidade.estado)}</div>
        </div>
      </div>
      <p class="font-body text-body-md text-light-on-surface">${UI.esc(r.resumo)}</p>
      <footer class="flex items-center justify-end pt-gutter-sm border-t border-light-surface-container-high">
        <a href="detalhes.html?curso=${encodeURIComponent(r.curso_id)}" class="${UI.BTN_PRIMARIO}">Ver detalhes<span class="material-symbols-outlined text-body-lg" aria-hidden="true">arrow_forward</span></a>
      </footer></article>`;
  }).join("");

  $("trace-lista").innerHTML = d.trace.map((t) => `<li>${UI.esc(t)}</li>`).join("");
  $("extras").classList.remove("hidden");

  $("feedback-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    const f = new FormData(e.target), msg = $("feedback-msg");
    try {
      await Api.feedback({ utilidade: +f.get("utilidade"), clareza: +f.get("clareza"), comentario: f.get("comentario") || null });
      msg.innerHTML = UI.aviso("success", "Obrigado! A tua opinião ajuda a melhorar o EducaIA.");
      e.target.querySelector("button").disabled = true;
    } catch (err) { msg.innerHTML = UI.aviso("error", UI.esc(err.message)); }
  });
})();
