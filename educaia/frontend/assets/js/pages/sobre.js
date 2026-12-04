(async () => {
  await Shell.init("sobre", { publico: true });
  try {
    const i = await Api.info();
    document.getElementById("estado-catalogo").textContent =
      `Catálogo actual: ${i.n_cursos} cursos${i.demonstrativo ? " — dados demonstrativos, ainda por validar com as instituições" : ""}. ` +
      `Camada de linguagem natural: ${i.llm ? "activa" : "desligada (respostas por regras)"}.`;
  } catch (e) { document.getElementById("estado-catalogo").textContent = "Não foi possível obter o estado do sistema."; }
})();
