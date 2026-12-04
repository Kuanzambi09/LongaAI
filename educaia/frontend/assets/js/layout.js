// Estrutura comum (barra lateral, gaveta móvel, cabeçalho, definições). Cada página declara apenas o seu <main id="content">.
const Shell = (() => {
  const NAV = [
    ["painel", "painel.html", "dashboard", "Painel inicial"],
    ["desempenho", "desempenho.html", "school", "Meu desempenho"],
    ["questionario", "questionario.html", "quiz", "Questionário vocacional"],
    ["perfil", "perfil.html", "person", "Meu perfil"],
    ["recomendacoes", "recomendacoes.html", "auto_awesome", "Recomendações"],
    ["sobre", "sobre.html", "info", "Sobre o EducaIA"],
  ];
  const LOGO = `<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 10v6M2 10l10-5 10 5-10 5z"></path><path d="M6 12v5c3 3 9 3 12 0v-5"></path></svg>`;

  const nav = (ativa) => NAV.map(([id, href, icon, label]) => {
    const on = id === ativa;
    return `<a href="${href}" ${on ? 'aria-current="page"' : ""} class="flex items-center gap-gutter-sm px-3 py-2.5 rounded font-label text-label-lg transition-colors duration-state-change ${on ? "bg-primary-95 text-light-primary" : "text-light-on-surface-variant hover:bg-light-surface-container-low hover:text-light-primary"}">
      <span class="material-symbols-outlined text-title-lg" ${on ? `style="font-variation-settings:'FILL' 1;"` : ""} aria-hidden="true">${icon}</span><span>${label}</span></a>`;
  }).join("");

  const logout = `<a href="index.html" data-logout class="inline-flex items-center gap-gutter-xs font-label text-label-md text-light-tertiary hover:text-light-primary"><span class="material-symbols-outlined text-body-md" aria-hidden="true">logout</span><span>Terminar sessão</span></a>`;

  function progresso(c) {
    const pct = c ? c.percentagem : 0;
    const t = document.getElementById("header-progress-pct"), b = document.getElementById("header-progress-bar");
    if (t) t.textContent = pct + "%";
    if (b) b.style.width = pct + "%";
  }

  async function init(pagina, opcoes = {}) {
    const main = document.getElementById("content");
    if (!Api.token()) {
      if (!opcoes.publico) { window.location.href = "index.html"; return null; }
      main.remove();
      document.body.innerHTML = `<header class="bg-light-surface border-b border-light-outline-variant px-gutter-lg py-gutter-md flex items-center justify-between"><a href="index.html" class="flex items-center gap-gutter-sm font-headline text-title-lg text-light-primary"><span class="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center">${LOGO}</span>EducaIA</a><a href="index.html" class="font-label text-label-lg text-light-tertiary hover:text-light-primary">Voltar à entrada</a></header><div id="slot"></div>`;
      document.getElementById("slot").replaceWith(main);
      return null;
    }
    let eu;
    try { eu = await Api.eu(); } catch (e) { return null; }
    main.remove();
    document.body.innerHTML = `
    <div class="min-h-screen flex bg-light-background">
      <aside class="hidden lg:flex lg:flex-col lg:w-64 lg:shrink-0 bg-light-surface border-r border-light-outline-variant justify-between p-gutter-lg">
        <div class="flex flex-col gap-gutter-xl">
          <a href="painel.html" class="flex items-center gap-gutter-sm"><div class="w-9 h-9 rounded bg-light-primary text-light-on-primary flex items-center justify-center shrink-0" aria-hidden="true">${LOGO}</div>
            <div><span class="font-headline text-title-lg text-light-primary block">EducaIA</span><span class="font-body text-label-md text-light-on-surface-variant block">Orientação Vocacional</span></div></a>
          <nav aria-label="Navegação principal" class="flex flex-col gap-gutter-xs">${nav(pagina)}</nav>
        </div>
        <div class="pt-gutter-md border-t border-light-outline-variant flex flex-col gap-gutter-xs">
          <span class="font-label text-label-md text-light-on-surface-variant">Província do Uíge · MVP</span>${logout}
        </div>
      </aside>
      <div id="mobile-drawer" class="fixed inset-0 z-50 hidden lg:hidden" role="dialog" aria-modal="true" aria-label="Menu de navegação">
        <div id="drawer-backdrop" class="fixed inset-0 bg-light-inverse-surface opacity-40"></div>
        <div class="relative w-72 max-w-full bg-light-surface min-h-screen p-gutter-lg flex flex-col justify-between shadow-lg">
          <div class="flex flex-col gap-gutter-lg">
            <div class="flex items-center justify-between"><span class="font-headline text-title-lg text-light-primary">EducaIA</span>
              <button id="close-drawer-btn" type="button" aria-label="Fechar menu" class="w-10 h-10 rounded flex items-center justify-center text-light-on-surface-variant hover:bg-light-surface-container-low"><span class="material-symbols-outlined text-title-lg" aria-hidden="true">close</span></button></div>
            <nav class="flex flex-col gap-gutter-xs">${nav(pagina)}</nav>
          </div>${logout}
        </div>
      </div>
      <div class="flex-1 flex flex-col min-w-0">
        <header class="bg-light-surface border-b border-light-outline-variant px-gutter-md sm:px-gutter-lg py-gutter-md flex flex-wrap items-center justify-between gap-gutter-md">
          <div class="flex items-center gap-gutter-sm">
            <button id="open-drawer-btn" type="button" aria-label="Abrir menu" class="lg:hidden inline-flex items-center justify-center w-10 h-10 rounded border border-light-outline-variant text-light-on-surface hover:bg-light-surface-container-low"><span class="material-symbols-outlined text-title-lg" aria-hidden="true">menu</span></button>
            <div><p class="font-title text-title-md text-light-on-surface" id="header-greeting">Olá, ${UI.esc(eu.nome)}</p>
              <p class="font-body text-label-md text-light-on-surface-variant">${eu.demo ? "Conta de demonstração · Uíge" : "Estudante · Uíge"}</p></div>
          </div>
          <div class="flex items-center gap-gutter-md">
            <div class="flex items-center gap-gutter-sm bg-light-surface-container-low px-3 py-1.5 rounded-full border border-light-outline-variant">
              <span class="font-label text-label-md text-light-on-surface-variant">Perfil:</span>
              <span id="header-progress-pct" class="font-mono text-label-md text-light-secondary tabular-nums">0%</span>
              <div class="w-16 h-2 rounded-full bg-light-surface-container-high overflow-hidden"><div id="header-progress-bar" class="h-full bg-light-secondary rounded-full" style="width:0%"></div></div>
            </div>
            <button id="settings-btn" type="button" aria-label="Abrir definições básicas" class="inline-flex items-center justify-center w-10 h-10 rounded bg-light-surface border border-light-outline-variant text-light-on-surface-variant hover:bg-light-surface-container-low hover:text-light-primary cursor-pointer"><span class="material-symbols-outlined text-title-lg" aria-hidden="true">settings</span></button>
          </div>
        </header>
        <div id="slot" class="flex-1 flex flex-col"></div>
      </div>
    </div>
    <div id="settings-modal" class="fixed inset-0 z-50 hidden flex items-center justify-center p-gutter-md" role="dialog" aria-modal="true" aria-labelledby="settings-title">
      <div id="settings-backdrop" class="fixed inset-0 bg-light-inverse-surface opacity-40"></div>
      <div class="relative bg-light-surface border border-light-outline-variant rounded-md p-gutter-lg w-full max-w-md shadow-lg flex flex-col gap-gutter-md">
        <div class="flex items-center justify-between"><h2 id="settings-title" class="font-headline text-title-lg text-light-on-surface">Definições básicas</h2>
          <button id="close-settings-btn" type="button" aria-label="Fechar definições" class="w-9 h-9 rounded flex items-center justify-center text-light-on-surface-variant hover:bg-light-surface-container-low"><span class="material-symbols-outlined text-title-lg" aria-hidden="true">close</span></button></div>
        <label class="flex flex-col gap-gutter-xs"><span class="font-label text-label-md text-light-on-surface">Nome de exibição</span>
          <input id="settings-name-input" type="text" maxlength="60" value="${UI.esc(eu.nome)}" class="w-full px-3.5 py-2 rounded bg-light-surface border border-light-outline-variant text-light-on-surface font-body text-body-md"></label>
        <p id="settings-msg" class="hidden font-body text-label-md text-light-error" role="alert"></p>
        <div class="flex items-center justify-end gap-gutter-sm pt-gutter-sm border-t border-light-surface-container-high">
          <button id="save-settings-btn" type="button" class="px-4 py-2 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-tertiary cursor-pointer">Guardar alterações</button></div>
      </div>
    </div>`;
    document.getElementById("slot").replaceWith(main);
    progresso(eu.completude);

    const $ = (id) => document.getElementById(id);
    const drawer = $("mobile-drawer"), modal = $("settings-modal");
    $("open-drawer-btn").onclick = () => drawer.classList.remove("hidden");
    $("close-drawer-btn").onclick = $("drawer-backdrop").onclick = () => drawer.classList.add("hidden");
    $("settings-btn").onclick = () => { modal.classList.remove("hidden"); $("settings-name-input").focus(); };
    $("close-settings-btn").onclick = $("settings-backdrop").onclick = () => modal.classList.add("hidden");
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") { modal.classList.add("hidden"); drawer.classList.add("hidden"); } });
    $("save-settings-btn").onclick = async () => {
      const msg = $("settings-msg"); msg.classList.add("hidden");
      try {
        const r = await Api.nome($("settings-name-input").value);
        $("header-greeting").textContent = "Olá, " + r.nome;
        modal.classList.add("hidden");
      } catch (e) { msg.textContent = e.message; msg.classList.remove("hidden"); }
    };
    document.querySelectorAll("[data-logout]").forEach((a) => a.addEventListener("click", async (ev) => {
      ev.preventDefault();
      try { await Api.sair(); } catch (e) {}
      Api.setToken(null);
      window.location.href = "index.html";
    }));
    return eu;
  }
  return { init, progresso };
})();
