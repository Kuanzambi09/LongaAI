# EducaIA — Orientação académica e vocacional (Uíge)

Agente de apoio à decisão que cruza **notas**, **interesses** e **competências** de um estudante com um catálogo de cursos e devolve até 5 sugestões ordenadas, com explicação, requisitos de acesso e limitações.

```
educaia/
├── backend/                  API + agente (Python / FastAPI / SQLite)
│   ├── app/
│   │   ├── main.py           rotas da API
│   │   ├── agent/            o agente (núcleo determinístico)
│   │   │   ├── academico.py  validação e análise de notas
│   │   │   ├── vocacional.py interesses e competências (questionário)
│   │   │   ├── perfil.py     perfil integrado e completude
│   │   │   ├── decisao.py    P = 0,40·A + 0,35·I + 0,25·C e ordenação
│   │   │   ├── requisitos.py elegível / não elegível / não confirmado
│   │   │   ├── explicacao.py justificação, limitações, melhorias
│   │   │   ├── agente.py     ciclo percepção → estado → deliberação → acção
│   │   │   └── assistente.py camada conversacional OPCIONAL
│   │   └── data/             catalogo.json · questionario.json · exemplo.json
│   ├── tests/                29 testes (T01–T09, M01–M05 do documento)
│   └── scripts/              gerar_dados.py · exportar_feedback.py
└── frontend/                 HTML + CSS + JS (Tailwind por CDN, design do Stitch)
    ├── index.html … sobre.html   8 páginas
    └── assets/js/            config · api · ui · layout · pages/*.js
```

## Executar

```bash
cd backend
python -m venv .venv && source .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --reload --port 8000
```
Abrir **http://localhost:8000** — o back-end serve também o front-end (um só endereço).
Testes: `cd backend && python -m pytest -q`

**Front-end separado** (opcional): `EDUCAIA_SERVE_FRONTEND=0` no back-end, servir `frontend/` em qualquer host estático e pôr o URL da API em `frontend/assets/js/config.js` (`API_BASE`). Em `EDUCAIA_CORS` restringir as origens.

## Entrada
Sem código nem palavra-passe: o estudante escreve o primeiro nome e começa (ou usa a demonstração). Cada entrada cria um espaço privado identificado por um token aleatório guardado no browser (30 dias); ao voltar, a página inicial oferece **“Continuar como …”**. Limitação assumida: o progresso fica no dispositivo/browser.

## API
| Método | Rota | Função |
|---|---|---|
| POST | `/api/entrar` | `{nome}` ou `{demo:true}` → token |
| GET/PATCH | `/api/eu` | sessão, nome, completude do perfil |
| GET/PUT | `/api/notas` | notas (valida 0–20, nomes canónicos, duplicados) |
| GET | `/api/questionario` | 14 perguntas + escala |
| GET/PUT | `/api/respostas` | respostas (guardadas a cada passo) |
| GET | `/api/perfil` | perfil integrado |
| GET | `/api/recomendacoes` | ciclo completo do agente (top 5 + trace) |
| GET | `/api/recomendacoes/{curso}` | detalhe: cálculo, requisitos, explicação |
| POST | `/api/assistente` | pergunta sobre um curso (regras; LLM opcional) |
| POST | `/api/feedback` | utilidade/clareza 1–5 + comentário |

Autenticação: `Authorization: Bearer <token>`. Cada estudante só acede aos seus dados.

## O que o agente faz (e não faz)
* **Determinístico e reproduzível** — sem ML no MVP; cada número tem rasto (página de detalhes).
* Compatibilidade `P = 0,40·A + 0,35·I + 0,25·C`; se faltar uma dimensão, pesos renormalizados e resultado **marcado como parcial** (nunca se trata a falta como zero).
* **Elegibilidade separada** da compatibilidade; cursos não elegíveis não são escondidos.
* Camada de linguagem natural **opcional**: com `ANTHROPIC_API_KEY` o assistente reformula os resultados; sem chave (ou se falhar) responde por regras. Nunca calcula nem decide.

## ⚠️ Antes da defesa (importante)
1. **O catálogo é demonstrativo.** `app/data/catalogo.json` tem 12 cursos com requisitos de exemplo (`"demonstrativo": true`). Substituir por dados reais das instituições do Uíge, com `fonte` e `verificado_em`, e pôr `demonstrativo: false`. Sem fonte e data, o curso fica “não confirmado”.
2. Os pesos 40/35/25, o limiar de “nota elevada” e a escala 0–20 são **hipóteses de concepção** — dizê-lo no relatório.
3. **Hospedagem** (Render, Railway, Fly…): comando de arranque `python -m uvicorn app.main:app --host 0.0.0.0 --port $PORT`, com a pasta `backend` como raiz. O SQLite do plano gratuito pode ser apagado a cada reinício: exportar o feedback com `python scripts/exportar_feedback.py` durante os testes, ou usar disco persistente.
4. Definir `EDUCAIA_SALT` em produção.
5. O front-end usa Tailwind e fontes por CDN: precisa de internet na primeira carga.

## Simplificações face à documentação
Uma nota por disciplina (sem períodos/histórico); sem registo com palavra-passe; sem painel de administração. Tabelas: `students, sessions, grades, responses, analyses (rastreio das sugestões), feedback`.
