(() => {
  const $ = (id) => document.getElementById(id);
  const form = $("login-form"), input = $("student-name"), err = $("name-error"), demo = $("demo-btn");
  const submit = form.querySelector("button[type=submit]"), cont = $("continue-btn");

  function mostrarErro(texto) {
    err.textContent = texto; err.classList.remove("hidden");
    input.setAttribute("aria-invalid", "true"); input.classList.add("border-light-error"); input.focus();
  }
  function limparErro() { err.classList.add("hidden"); input.removeAttribute("aria-invalid"); input.classList.remove("border-light-error"); }
  function ocupado(sim) { [submit, demo, cont].forEach((b) => { b.disabled = sim; b.style.opacity = sim ? ".7" : ""; }); }

  async function entrar(pedido) {
    limparErro(); ocupado(true);
    try {
      const r = await pedido();
      if (!r || typeof r.token !== "string") {
        throw new Error("Resposta inválida do servidor. Verifica se a API está no endereço correto.");
      }
      Api.setToken(r.token);
      window.location.href = "painel.html";
    } catch (e) { mostrarErro(e.message); ocupado(false); }
  }

  form.addEventListener("submit", (e) => {
    e.preventDefault();
    const nome = input.value.trim();
    if (nome.length < 2) return mostrarErro("Escreve o teu primeiro nome (mínimo 2 letras).");
    entrar(() => Api.entrar(nome));
  });
  demo.addEventListener("click", () => entrar(() => Api.entrarDemo()));
  input.addEventListener("input", limparErro);

  // Sessão já existente neste browser: oferece continuar em vez de recomeçar
  if (Api.token()) {
    Api.eu().then((eu) => {
      $("continue-label").textContent = "Continuar como " + eu.nome + (eu.completude.percentagem ? " · perfil " + eu.completude.percentagem + "%" : "");
      $("continue-box").classList.remove("hidden");
      cont.addEventListener("click", () => { window.location.href = "painel.html"; });
    }).catch(() => {});
  }
})();
