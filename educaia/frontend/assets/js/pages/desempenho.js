(async () => {
  const eu = await Shell.init("desempenho"); if (!eu) return;
  const $ = (id) => document.getElementById(id);
  const list = $("subjects-list"), count = $("subject-count"), okBox = $("save-success"), badBox = $("save-error"), dl = $("sugestoes");
  const INPUT = "w-full px-3 py-2 rounded bg-light-surface border border-light-outline-variant text-light-on-surface focus:border-light-primary focus:ring-1 focus:ring-light-primary";
  let rows = [];

  try {
    const r = await Api.notas();
    dl.innerHTML = r.sugestoes.map((s) => `<option value="${UI.esc(s)}"></option>`).join("");
    if (r.notas.length) rows = r.notas.map((n) => ({ name: n.disciplina, grade: String(n.valor) }));
    else if (eu.demo) {
      const ex = await Api.exemplo();
      rows = ex.notas.map((n) => ({ name: n.disciplina, grade: String(n.valor) }));
      $("demo-note").classList.remove("hidden");
    } else rows = r.sugestoes.slice(0, 7).map((s) => ({ name: s, grade: "" }));
  } catch (e) { badBox.querySelector("span:last-child").textContent = e.message; badBox.classList.remove("hidden"); }

  function render() {
    count.textContent = rows.length + (rows.length === 1 ? " disciplina" : " disciplinas");
    list.innerHTML = rows.map((r, i) => `
      <div class="grid grid-cols-1 sm:grid-cols-12 gap-gutter-sm items-start p-gutter-sm rounded bg-light-surface-container-low border border-light-outline-variant" data-row="${i}">
        <label class="sm:col-span-7 flex flex-col gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface-variant">Disciplina</span>
          <input type="text" list="sugestoes" maxlength="60" value="${UI.esc(r.name)}" placeholder="Ex.: Matemática" data-field="name" class="subj-name ${INPUT} font-body text-body-md">
          <span class="name-err hidden font-body text-label-md text-light-error"></span></label>
        <label class="sm:col-span-3 flex flex-col gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface-variant">Nota (0–20)</span>
          <input type="number" inputmode="decimal" min="0" max="20" step="0.5" value="${UI.esc(r.grade)}" placeholder="0 a 20" data-field="grade" class="subj-grade ${INPUT} font-mono text-mono-md tabular-nums">
          <span class="grade-err hidden font-body text-label-md text-light-error">Valor entre 0 e 20</span></label>
        <div class="sm:col-span-2 flex sm:justify-end sm:pt-6">
          <button type="button" data-remove="${i}" aria-label="Remover disciplina ${UI.esc(r.name)}" class="inline-flex items-center gap-gutter-xs px-3 py-2 rounded border border-light-outline-variant bg-light-surface text-light-error hover:bg-light-error-container font-label text-label-md cursor-pointer">
            <span class="material-symbols-outlined text-body-lg" aria-hidden="true">delete</span><span class="sm:hidden">Remover</span></button></div>
      </div>`).join("");
  }
  list.addEventListener("input", (e) => {
    const row = e.target.closest("[data-row]"); if (!row) return;
    rows[+row.dataset.row][e.target.dataset.field] = e.target.value;
  });
  list.addEventListener("click", (e) => {
    const b = e.target.closest("[data-remove]"); if (!b || rows.length <= 1) return;
    rows.splice(+b.dataset.remove, 1); render();
  });
  $("add-subject-btn").addEventListener("click", () => { rows.push({ name: "", grade: "" }); render(); list.querySelector("[data-row]:last-child .subj-name").focus(); });

  function marcar(i, campo, texto) {
    const el = list.children[i]; if (!el) return;
    const inp = el.querySelector(campo === "name" ? ".subj-name" : ".subj-grade"), msg = el.querySelector(campo === "name" ? ".name-err" : ".grade-err");
    inp.classList.add("border-light-error"); inp.setAttribute("aria-invalid", "true");
    if (texto) msg.textContent = texto; msg.classList.remove("hidden");
  }

  $("grades-form").addEventListener("submit", async (e) => {
    e.preventDefault();
    okBox.classList.add("hidden"); badBox.classList.add("hidden");
    list.querySelectorAll("input").forEach((x) => { x.classList.remove("border-light-error"); x.removeAttribute("aria-invalid"); });
    list.querySelectorAll(".name-err,.grade-err").forEach((x) => x.classList.add("hidden"));

    const envio = [], mapa = [];            // linhas totalmente vazias são ignoradas
    let valido = true;
    rows.forEach((r, i) => {
      const nome = r.name.trim(), g = r.grade.trim();
      if (!nome && !g) return;
      const n = parseFloat(g);
      if (!nome) { marcar(i, "name", "Indica a disciplina"); valido = false; }
      if (g === "" || isNaN(n) || n < 0 || n > 20) { marcar(i, "grade"); valido = false; }
      envio.push({ disciplina: nome, valor: n }); mapa.push(i);
    });
    const showErr = (t) => { badBox.querySelector("span:last-child").textContent = t; badBox.classList.remove("hidden"); };
    if (!valido) return showErr("Existem campos inválidos. Verifica se todas as disciplinas têm nome e nota entre 0 e 20.");
    if (!envio.length) return showErr("Introduz pelo menos uma disciplina com nota.");

    const btn = e.submitter; if (btn) btn.disabled = true;
    try {
      const r = await Api.guardarNotas(envio);
      Shell.progresso(r.completude);
      const completo = r.completude.dimensoes.academico;
      okBox.querySelector("span:last-child").innerHTML = completo
        ? 'Desempenho académico guardado com sucesso! Podes avançar para o <a class="underline font-bold" href="questionario.html">questionário vocacional</a>.'
        : "Notas guardadas. Regista pelo menos 3 disciplinas para concluir esta dimensão.";
      okBox.classList.remove("hidden");
    } catch (err) {
      const lista = err.data && err.data.erros;
      if (lista) lista.forEach((x) => marcar(mapa[x.linha], x.campo === "disciplina" ? "name" : "grade", x.mensagem));
      showErr(err.message);
    } finally { if (btn) btn.disabled = false; }
  });
  render();
})();
