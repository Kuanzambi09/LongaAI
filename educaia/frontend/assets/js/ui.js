// Componentes e utilitários de interface (classes de design do Stitch).
const UI = (() => {
  const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
  const fmt = (n, d = 1) => Number(n).toFixed(d).replace(".", ",");
  const fmtNota = (n) => (Number.isInteger(Number(n)) ? String(Number(n)) : fmt(n, 1));

  const ESTADOS = {
    elegivel: { label: "Elegível", icon: "check_circle", cls: "bg-success-container text-on-success-container" },
    nao_confirmado: { label: "Não confirmado", icon: "help", cls: "bg-warning-container text-on-warning-container" },
    nao_elegivel: { label: "Não elegível", icon: "cancel", cls: "bg-light-error-container text-light-on-error-container" },
  };
  const badgeEstado = (e) => {
    const s = ESTADOS[e] || ESTADOS.nao_confirmado;
    return `<span role="status" class="inline-flex items-center gap-gutter-xs px-3 py-1 rounded-full ${s.cls} font-label text-label-md"><span class="material-symbols-outlined text-body-md" aria-hidden="true">${s.icon}</span><span>${s.label}</span></span>`;
  };
  const badge = (texto, cls) => `<span class="inline-flex items-center px-2.5 py-0.5 rounded-full ${cls} font-label text-label-md">${esc(texto)}</span>`;

  const barra = (p, cor = "bg-light-secondary", h = "h-2") =>
    `<div class="w-full ${h} rounded-full bg-light-surface-container-high overflow-hidden"><div class="h-full ${cor} rounded-full" style="width:${Math.max(0, Math.min(100, p))}%"></div></div>`;
  const corBarra = (p) => (p >= 80 ? "bg-light-secondary" : p >= 70 ? "bg-light-tertiary" : "bg-light-outline");
  const corTexto = (p) => (p >= 80 ? "text-light-secondary" : p >= 70 ? "text-light-tertiary" : "text-light-on-surface-variant");

  const TIPOS = {
    success: ["bg-success-container border border-success text-on-success-container", "check_circle"],
    error: ["bg-light-error-container border border-light-error text-light-on-error-container", "error"],
    warning: ["bg-warning-container border border-warning text-on-warning-container", "warning"],
    info: ["bg-tertiary-95 border border-light-outline-variant text-light-on-tertiary-container", "info"],
  };
  // `html` deve vir já escapado (use esc() nos dados do utilizador).
  const aviso = (tipo, html) => {
    const [cls, icon] = TIPOS[tipo];
    return `<div role="${tipo === "error" ? "alert" : "status"}" class="${cls} rounded-md p-gutter-md flex items-start gap-gutter-sm"><span class="material-symbols-outlined text-title-lg shrink-0" aria-hidden="true">${icon}</span><div class="font-body text-body-md">${html}</div></div>`;
  };
  const vazio = (titulo, texto, href, cta) =>
    `<div class="bg-light-surface border border-light-outline-variant rounded-md p-gutter-xl shadow-sm flex flex-col items-start gap-gutter-sm">
      <h2 class="font-headline text-title-lg text-light-on-surface">${esc(titulo)}</h2>
      <p class="font-body text-body-md text-light-on-surface-variant max-w-prose">${esc(texto)}</p>
      <a href="${href}" class="inline-flex items-center gap-gutter-sm px-5 py-2.5 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-tertiary">${esc(cta)}<span class="material-symbols-outlined text-title-lg" aria-hidden="true">arrow_forward</span></a>
    </div>`;
  const carregando = (texto = "A carregar…") =>
    `<div class="font-body text-body-md text-light-on-surface-variant py-gutter-lg" role="status">${esc(texto)}</div>`;
  const CARTAO = "bg-light-surface border border-light-outline-variant rounded-md p-gutter-lg shadow-sm flex flex-col gap-gutter-md";
  const BTN_PRIMARIO = "inline-flex items-center justify-center gap-gutter-sm px-5 py-2.5 rounded bg-light-primary text-light-on-primary font-label text-label-lg hover:bg-light-tertiary transition-colors duration-state-change cursor-pointer";
  const BTN_SECUNDARIO = "inline-flex items-center justify-center gap-gutter-sm px-4 py-2.5 rounded bg-light-surface border border-light-outline-variant text-light-primary font-label text-label-lg hover:bg-light-surface-container-low transition-colors duration-state-change cursor-pointer";
  const lista = (itens) => `<ul class="flex flex-col gap-gutter-xs list-disc pl-5 font-body text-body-md text-light-on-surface">${itens.map((i) => `<li>${esc(i)}</li>`).join("")}</ul>`;

  return { esc, fmt, fmtNota, ESTADOS, badgeEstado, badge, barra, corBarra, corTexto, aviso, vazio, carregando, lista, CARTAO, BTN_PRIMARIO, BTN_SECUNDARIO };
})();
