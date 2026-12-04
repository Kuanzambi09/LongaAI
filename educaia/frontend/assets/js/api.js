// Cliente da API do EducaIA (único ponto de contacto do front-end com o back-end).
class ApiError extends Error {
  constructor(message, status, data) { super(message); this.status = status; this.data = data; }
}

const Api = (() => {
  const base = (window.EDUCAIA && window.EDUCAIA.API_BASE) || "";
  const KEY = "educaia_token";
  const token = () => { try { return localStorage.getItem(KEY); } catch (e) { return null; } };
  const setToken = (t) => { try { t ? localStorage.setItem(KEY, t) : localStorage.removeItem(KEY); } catch (e) {} };

  function mensagem(data, status) {
    const d = data && data.detail;
    if (d && typeof d === "object" && !Array.isArray(d) && d.mensagem) return d.mensagem;
    if (typeof d === "string") return d;
    if (Array.isArray(d)) return "Dados inválidos. Verifica os campos preenchidos.";
    return status >= 500 ? "Ocorreu um erro no servidor. Tenta novamente dentro de instantes." : "Não foi possível concluir o pedido.";
  }

  async function req(method, path, body) {
    const headers = { "Content-Type": "application/json" };
    if (token()) headers.Authorization = "Bearer " + token();
    let res;
    try {
      res = await fetch(base + path, { method, headers, body: body === undefined ? undefined : JSON.stringify(body) });
    } catch (e) {
      throw new ApiError("Não foi possível ligar ao servidor. Verifica a ligação à internet e tenta novamente.", 0);
    }

    let data = null;
    let jsonOk = false;
    try { data = await res.json(); jsonOk = true; } catch (e) {}

    if (!res.ok) {
      if (res.status === 401 && path !== "/api/entrar") {
        setToken(null);                       // sessão inválida/expirada: volta à entrada (sem laço se já lá estiver)
        if (!/(^|\/)(index\.html)?$/.test(window.location.pathname)) window.location.href = "index.html";
      }
      throw new ApiError(mensagem(data, res.status), res.status, data && data.detail);
    }

    if (!jsonOk) {
      throw new ApiError(
        "O servidor respondeu com um formato inesperado (HTML em vez de JSON). " +
        "Verifica se a API está a ser chamada no endereço correto (config.js → API_BASE).",
        res.status
      );
    }
    return data;
  }

  return {
    token, setToken,
    entrar: (nome) => req("POST", "/api/entrar", { nome }),
    entrarDemo: () => req("POST", "/api/entrar", { demo: true }),
    sair: () => req("POST", "/api/sair"),
    eu: () => req("GET", "/api/eu"),
    nome: (nome) => req("PATCH", "/api/eu", { nome }),
    exemplo: () => req("GET", "/api/exemplo"),
    notas: () => req("GET", "/api/notas"),
    guardarNotas: (notas) => req("PUT", "/api/notas", { notas }),
    questionario: () => req("GET", "/api/questionario"),
    respostas: () => req("GET", "/api/respostas"),
    guardarRespostas: (respostas) => req("PUT", "/api/respostas", { respostas }),
    perfil: () => req("GET", "/api/perfil"),
    recomendacoes: () => req("GET", "/api/recomendacoes"),
    detalhe: (id) => req("GET", "/api/recomendacoes/" + encodeURIComponent(id)),
    perguntar: (pergunta, curso_id) => req("POST", "/api/assistente", { pergunta, curso_id }),
    feedback: (f) => req("POST", "/api/feedback", f),
    info: () => req("GET", "/api/info"),
  };
})();
