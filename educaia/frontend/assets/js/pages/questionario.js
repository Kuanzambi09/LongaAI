(async () => {
  const eu = await Shell.init("questionario"); if (!eu) return;
  const $ = (id) => document.getElementById(id);
  let perguntas, escala, answers = {}, cur = 0;
  try {
    const [q, s] = await Promise.all([Api.questionario(), Api.respostas()]);
    perguntas = q.perguntas; escala = q.escala; answers = { ...s.respostas };
    const primeira = perguntas.findIndex((p) => !s.respostas[p.codigo]);
    cur = primeira === -1 ? 0 : primeira;
    if (!Object.keys(answers).length && eu.demo) {
      answers = { ...(await Api.exemplo()).respostas }; cur = 0;
      $("demo-note").classList.remove("hidden");
    }
  } catch (e) { $("q-text").textContent = e.message; return; }

  const OPC = "rounded-md p-gutter-md flex items-center justify-between gap-gutter-sm cursor-pointer transition-colors duration-state-change";
  const prev = $("prev-btn"), next = $("next-btn"), hint = $("q-hint");

  function render() {
    const q = perguntas[cur], atual = answers[q.codigo];
    $("q-dimension").textContent = q.rotulo;
    $("q-counter").textContent = `Pergunta ${cur + 1} de ${perguntas.length}`;
    $("q-progress-bar").style.width = Math.round(((cur + 1) / perguntas.length) * 100) + "%";
    $("q-text").textContent = q.texto;
    hint.classList.add("hidden");
    $("q-options").innerHTML = escala.map((o) => {
      const sel = atual === o.valor;
      return `<div role="radio" aria-checked="${sel}" tabindex="0" data-valor="${o.valor}" class="${OPC} ${sel ? "bg-primary-95 border-2 border-light-primary" : "bg-light-surface border border-light-outline-variant hover:border-light-primary hover:bg-light-surface-container-low"}">
        <span class="font-title text-title-md text-light-on-surface">${UI.esc(o.rotulo)}</span>
        <span class="material-symbols-outlined text-title-lg ${sel ? "text-light-primary" : "text-light-outline"}" aria-hidden="true">${sel ? "radio_button_checked" : "radio_button_unchecked"}</span></div>`;
    }).join("");
    prev.disabled = cur === 0;
    prev.className = "inline-flex items-center gap-gutter-xs px-4 py-2.5 rounded border border-light-outline-variant font-label text-label-lg " +
      (cur === 0 ? "bg-light-surface-container-low text-light-on-surface-variant cursor-not-allowed" : "bg-light-surface text-light-primary hover:bg-light-surface-container-low cursor-pointer");
    $("next-btn-label").textContent = cur === perguntas.length - 1 ? "Concluir questionário" : "Continuar";
  }
  function escolher(el) { answers[perguntas[cur].codigo] = +el.dataset.valor; render(); $("q-options").querySelector(`[data-valor="${el.dataset.valor}"]`).focus(); }
  $("q-options").addEventListener("click", (e) => { const el = e.target.closest("[data-valor]"); if (el) escolher(el); });
  $("q-options").addEventListener("keydown", (e) => {
    const el = e.target.closest("[data-valor]"); if (!el) return;
    if (e.key === "Enter" || e.key === " ") { e.preventDefault(); escolher(el); }
    const v = +el.dataset.valor;
    if ((e.key === "ArrowDown" || e.key === "ArrowRight") && v < 5) { e.preventDefault(); $("q-options").querySelector(`[data-valor="${v + 1}"]`).focus(); }
    if ((e.key === "ArrowUp" || e.key === "ArrowLeft") && v > 1) { e.preventDefault(); $("q-options").querySelector(`[data-valor="${v - 1}"]`).focus(); }
  });
  prev.addEventListener("click", () => { if (cur > 0) { cur--; render(); } });
  next.addEventListener("click", async () => {
    const q = perguntas[cur];
    if (!answers[q.codigo]) { hint.classList.remove("hidden"); return; }
    next.disabled = true;
    try {
      const r = await Api.guardarRespostas([{ codigo: q.codigo, valor: answers[q.codigo] }]);   // guarda a cada passo
      Shell.progresso(r.completude);
      if (cur < perguntas.length - 1) { cur++; render(); } else window.location.href = "perfil.html";
    } catch (e) { hint.textContent = e.message; hint.classList.remove("hidden"); }
    finally { next.disabled = false; }
  });
  render();
})();
