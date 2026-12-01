# Desafio: Skill de Refatoração Arquitetural Automatizada (`refactor-arch`)

Skill para **Claude Code** que analisa, audita e refatora projetos backend legados para o padrão **MVC**, independente da stack. Foi executada nos 3 projetos do desafio (2× Python/Flask, 1× Node.js/Express).

> O enunciado original do desafio está em [`docs/ENUNCIADO.md`](docs/ENUNCIADO.md).

| Entregável | Local |
|---|---|
| Skill (idêntica nos 3 projetos) | `*/.claude/skills/refactor-arch/` (`SKILL.md` + 5 referências) |
| Código refatorado | `code-smells-project/`, `ecommerce-api-legacy/`, `task-manager-api/` |
| Relatórios de auditoria (Fase 2) | `reports/audit-project-{1,2,3}.md` |
| Logs de validação (Fase 3) | `reports/validation/project-{1,2,3}.md` |

---

## A) Análise Manual

Feita **antes** de escrever a skill, lendo todo o código dos três projetos. Os achados abaixo alimentaram o catálogo de anti-patterns. (Os relatórios completos gerados pela skill têm mais findings, com linha exata.)

### Projeto 1 — `code-smells-project` (Python/Flask, E-commerce)

| # | Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|---|
| 1 | CRITICAL | **SQL Injection** em quase todas as queries (concatenação de strings) | `models.py:28, 47-50, 109-111, 289-297` | O login aceita `' OR '1'='1' --` como e-mail; qualquer campo permite ler/apagar o banco. |
| 2 | CRITICAL | **Endpoint que executa SQL arbitrário** e reset do banco, sem autenticação | `app.py:47-78` | Qualquer cliente destrói ou exfiltra todos os dados com uma requisição. |
| 3 | CRITICAL | **Segredo hardcoded e exposto** — `SECRET_KEY` no código e devolvido no `/health` | `app.py:7`, `controllers.py:289` | A chave de assinatura vaza para qualquer cliente e para o Git. |
| 4 | CRITICAL | **Senhas em texto puro** e retornadas em `GET /usuarios` | `database.py:75-83`, `models.py:83,99` | Listagem pública das senhas de todos os usuários, inclusive admin. |
| 5 | HIGH | **Conexão SQLite global** compartilhada entre threads (`check_same_thread=False`) | `database.py:4-11` | Estado global mutável: corrida entre requisições e transações "vazando" de uma requisição para outra. |
| 6 | MEDIUM | **N+1**: para cada pedido, uma query de itens; para cada item, uma query de produto | `models.py:171-233` | 1 + N + N×M queries por listagem. |
| 7 | MEDIUM | **`except Exception` + `str(e)`** repetido em todas as funções | `controllers.py` (17×) | Vaza detalhes internos e duplica tratamento de erro. |
| 8 | LOW | **Magic numbers** nas faixas de desconto (`10000/0.1`, `5000/0.05`, `1000/0.02`) | `models.py:256-262` | Regra de negócio escondida em literais. |
| 9 | LOW | **Imports mortos** (`sqlite3` em models, `os` em database) e variável `id` sombreando builtin | `models.py:2`, `database.py:2`, `controllers.py:14` | Ruído e risco de bug sutil. |

### Projeto 2 — `ecommerce-api-legacy` (Node.js/Express, LMS com checkout)

| # | Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|---|
| 1 | CRITICAL | **Credenciais de produção hardcoded** (`pk_live_...`, senha do banco) | `src/utils.js:1-7` | Chave live do gateway de pagamento versionada no Git. |
| 2 | CRITICAL | **Número do cartão completo em log** + "hash" de senha caseiro (base64 truncado) | `src/AppManager.js:45`, `src/utils.js:17-23` | Viola PCI-DSS; senhas trivialmente reversíveis e com colisões. |
| 3 | CRITICAL | **God Class `AppManager`**: cria banco, faz seed, registra rotas e contém toda a regra | `src/AppManager.js:4-139` | Nada é testável isoladamente. |
| 4 | HIGH | **Callback hell sem transação** no checkout (6 níveis); falha no meio deixa matrícula sem pagamento | `src/AppManager.js:37-77` | Inconsistência de dados e erros ignorados em callbacks. |
| 5 | HIGH | **Exclusão de usuário deixa matrículas/pagamentos órfãos** (o próprio código admite) | `src/AppManager.js:131-137` | Relatório financeiro passa a mostrar "Unknown". |
| 6 | MEDIUM | **N+1** no relatório financeiro (query por curso, 2 queries por matrícula) | `src/AppManager.js:83-128` | Escala mal com o volume de matrículas. |
| 7 | MEDIUM | **Estado global mutável** (`globalCache`, `totalRevenue`) | `src/utils.js:9-15` | Compartilhado entre requisições; `totalRevenue` exportado nunca é atualizado. |
| 8 | LOW | **Nomes ruins** (`u`, `e`, `p`, `cid`, `cc`, `badCrypto`, `AppManager`) | `src/AppManager.js:29-33` | Não revelam intenção. |
| 9 | LOW | **Magic strings** (`"4"` aprova cartão, `"PAID"`/`"DENIED"` repetidos) | `src/AppManager.js:46,108` | Regra de pagamento implícita. |

### Projeto 3 — `task-manager-api` (Python/Flask, Task Manager com camadas parciais)

| # | Severidade | Problema | Onde | Por que é relevante |
|---|---|---|---|---|
| 1 | CRITICAL | **MD5 para senha** e **`password` no `to_dict()`** (vaza em GET/POST/PUT `/users` e `/login`) | `models/user.py:16-32` | Hash quebrado em segundos e entregue a qualquer cliente. |
| 2 | CRITICAL | **Credenciais hardcoded** (`SECRET_KEY`, senha SMTP) | `app.py:13`, `services/notification_service.py:7-10` | Segredos versionados. |
| 3 | CRITICAL | **Qualquer um vira admin** (`role` aceito do body sem autorização) + `debug=True` | `routes/user_routes.py:52,71,119`, `app.py:34` | Escalonamento de privilégio e RCE via debugger. |
| 4 | HIGH | **Rotas fazem papel de controller e repositório** (validação, regras, queries, commit) | `routes/*.py` | A separação em pastas é só nominal; regra de "atraso" copiada em 6 lugares. |
| 5 | MEDIUM | **APIs deprecated**: `datetime.utcnow()` (Py 3.12+) e `Query.get()` (SQLAlchemy 2.0) | 33 ocorrências | Quebram em upgrades; o seed já emite `DeprecationWarning`. |
| 6 | MEDIUM | **N+1 e 9 COUNTs separados** nos relatórios; `len(u.tasks)` por usuário | `routes/task_routes.py:41-57`, `routes/report_routes.py:15-68` | Dezenas de queries por requisição. |
| 7 | MEDIUM | **`except:` nu** em 12 lugares | rotas e `utils/helpers.py` | Captura até `KeyboardInterrupt`, mascara bugs. |
| 8 | LOW | **Imports mortos** (`os, sys, json, time, hashlib, math`) e helpers nunca usados | `app.py:7`, `utils/helpers.py` | Ruído; `marshmallow`/`requests` no requirements sem uso. |
| 9 | LOW | **Constantes definidas e ignoradas** (`VALID_STATUSES` etc. em helpers, listas literais nas rotas) | `utils/helpers.py:110-116` | Regras podem divergir. |

---

## B) Construção da Skill

### Estrutura

```
.claude/skills/refactor-arch/
├── SKILL.md                              # o "prompt": 3 fases, regras, formatos de saída
└── references/
    ├── project-analysis.md               # Área 1 — heurísticas de stack, banco, domínio, arquitetura, endpoints
    ├── anti-patterns-catalog.md          # Área 2 — 20 anti-patterns com sinais de detecção e severidade
    ├── report-template.md                # Área 3 — formato do relatório da Fase 2
    ├── mvc-guidelines.md                 # Área 4 — responsabilidades das camadas + layouts por stack
    └── refactoring-playbook.md           # Área 5 — 14 transformações com código antes/depois
```

### Decisões de design

- **SKILL.md como orquestrador, referências como conhecimento.** O `SKILL.md` diz *o que* fazer e *quando* ler cada referência (carregamento progressivo: a Fase 1 só lê a análise; o catálogo só entra na Fase 2; guidelines e playbook só na Fase 3). Isso mantém o contexto enxuto.
- **Formatos de saída fixos.** Os blocos `PHASE 1`, `ARCHITECTURE AUDIT REPORT` e `PHASE 3` são literais no SKILL.md/template, para o resultado ser comparável entre projetos.
- **Inventário de endpoints na Fase 1.** A skill mapeia método + rota + handler antes de auditar. Esse inventário vira o **contrato** que a Fase 3 precisa preservar.
- **Baseline antes de refatorar.** A Fase 3 começa subindo a aplicação *original* e chamando cada endpoint; a validação final repete as mesmas chamadas e compara os status. "Funciona depois" passa a ser verificável, não opinião.
- **Pausa obrigatória.** A Fase 2 termina com `Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]` e a instrução explícita de encerrar a resposta sem tocar em nenhum arquivo. A única escrita permitida antes disso é o relatório, quando o caminho é passado como argumento (`/refactor-arch ../reports/audit-project-1.md`).
- **Mudanças de contrato só por segurança, e documentadas.** Remover senha das respostas e proteger endpoints admin é permitido; mudar rotas, status ou chaves de resposta, não.

### Anti-patterns do catálogo (20)

| Severidade | IDs | Por que entraram |
|---|---|---|
| CRITICAL | AP-01 Segredos hardcoded · AP-02 SQL Injection · AP-03 God Class · AP-04 Senha/dados sensíveis inseguros · AP-05 Endpoints admin/debug expostos | Os 3 projetos têm pelo menos 3 deles; são os problemas que causam incidente real. |
| HIGH | AP-06 Regra de negócio em rotas · AP-07 Estado global · AP-08 Acoplamento sem DI · AP-09 Multi-escrita sem transação / callback hell · AP-10 Exclusão gerando órfãos | Violações de MVC/SOLID que travam testes e manutenção. AP-09 cobre o Node (callbacks); AP-10 apareceu nos 3 projetos. |
| MEDIUM | AP-11 N+1 · AP-12 Validação ausente/duplicada · AP-13 Erro genérico · **AP-14 APIs deprecated** · AP-15 print/console.log · AP-16 CORS aberto | AP-14 traz uma tabela de API deprecated → substituto por stack (Python, SQLAlchemy, Flask, Node, Express). |
| LOW | AP-17 Magic numbers · AP-18 Nomes ruins · AP-19 Código morto · AP-20 Condicionais verbosas | Legibilidade; fáceis de detectar por grep. |

Cada entrada tem **sinais objetivos** (regex para grep) e **sinais estruturais** (o que procurar lendo o código), seguindo a dica do enunciado: "query SQL dentro de loop for" em vez de "código ruim". O catálogo termina com um checklist de greps que a Fase 3 reexecuta para provar que os problemas sumiram.

### Como a skill ficou agnóstica de tecnologia

1. **Detecção por evidência**: tabelas de manifesto → linguagem/framework/banco cobrindo Python, Node, Go, Java, Ruby, PHP e .NET.
2. **Sinais de detecção em duas linguagens**: os regex cobrem sintaxe Python e JavaScript (`execute(... +`, template strings em SQL, `console.log`/`print`).
3. **Playbook com exemplos Python e Node** para os mesmos padrões (ex.: P-04 com `werkzeug.security` e `crypto.scrypt`; P-10 com `with db:` e `async/await` + `BEGIN/COMMIT`).
4. **Layouts de referência por contexto**: Flask monolítico → `src/` completo; Flask já em camadas → reaproveitar pastas e só acrescentar o que falta; Express → `src/` com `server.js` + `app.js`.
5. **Regra explícita para projetos parcialmente organizados**: "reaproveite o que estiver correto e mova apenas o que viola as responsabilidades das camadas". Por isso no projeto 3 a skill manteve `models/`, `routes/`, `services/` e `utils/` e adicionou `controllers/`, `config/`, `middlewares/`.

### Desafios e como foram resolvidos

| Desafio | Solução |
|---|---|
| Garantir que "a aplicação continua funcionando" não fosse só boot | Baseline do app original + replay das mesmas chamadas após a refatoração, com comparação de status. |
| Endpoints perigosos que o enunciado exige que "continuem respondendo" (`/admin/query`, `DELETE /api/users/:id`) | Mantidos, mas protegidos por `X-Admin-Token` vindo do ambiente; `/admin/query` limitado a `SELECT` em conexão read-only. |
| Linhas exatas no relatório | O SKILL.md exige ler todos os arquivos (sem amostragem) e reler o trecho antes de citar a linha; o template traz um exemplo bom e um ruim de finding. |
| `sqlite3` do Node sem binário pré-compilado para Node 26 (ambiente local) | Execução com Node 22 LTS via `mise`; `engines` adicionado ao `package.json` e nota no README do projeto. |
| `datetime.utcnow()` → `datetime.now(timezone.utc)` quebra comparação com colunas naive do SQLite | Helper `utils/time.utcnow()` que devolve UTC naive (documentado no playbook P-11). |
| **Correção pós-avaliação: proteção parcial de conta no projeto 3.** Na Execução 1 o P-14 só exigia admin para mudar `role`; `PUT /users/<id>` continuou aberto e um anônimo trocava a senha de `joao@email.com` (admin no seed) e entrava na conta. `DELETE /users/<id>` também estava aberto. | A skill foi corrigida e executada de novo no projeto 3 (Execução 2). **AP-05** ganhou a "armadilha da proteção parcial" e o grep de rotas de conta. **P-14** ganhou os passos 4–6: token Bearer assinado e com expiração; autorização do **recurso inteiro** (dono ou admin, anônimo → 401, outro usuário → 403); `role`/`active` só por admin. A **Fase 2** agora monta uma matriz de acesso ("quem pode chamar hoje × quem deveria") e a **Fase 3.4** exige teste de autorização reproduzindo o ataque. Log: `reports/validation/project-3-rerun.md`. |
| Senhas de seed passando a ser hash sem quebrar o login | Seeds re-hasheiam as senhas; as credenciais de exemplo continuam valendo (validado: `POST /login` com `joao@email.com` retorna 200 nos dois projetos Python). |

---

## C) Resultados

### Resumo dos relatórios de auditoria

| Projeto | Stack | CRITICAL | HIGH | MEDIUM | LOW | Total | Deprecated APIs |
|---|---|---|---|---|---|---|---|
| 1 — code-smells-project | Python + Flask 3.1.1 | 5 | 5 | 5 | 4 | **19** | nenhuma (declarado no relatório) |
| 2 — ecommerce-api-legacy | Node.js + Express 4.18 | 4 | 5 | 4 | 3 | **16** | nenhuma chamada deprecated; estilo só-callback anotado |
| 3 — task-manager-api | Python + Flask 3.0 + SQLAlchemy | 3 | 3 | 6 | 3 | **15** | `datetime.utcnow()` e `Query.get()` (33 ocorrências) |
| 3 — task-manager-api, **Execução 2** (após correção do P-14) | Python + Flask 3.0 + SQLAlchemy | 2 | 1 | 1 | 1 | **5** | nenhuma (corrigidas na Execução 1) |

Todos os problemas da análise manual aparecem nos relatórios da skill.

### Antes × depois

**Projeto 1 — code-smells-project**

```
ANTES                         DEPOIS
app.py        (88 linhas)     app.py                        # entry point (8 linhas)
controllers.py (292)          .env.example
models.py     (314)           src/
database.py   (86)            ├── app.py                    # composition root: create_app()
                              ├── config/settings.py
                              ├── errors.py
                              ├── database/connection.py, schema.py
                              ├── models/produto_model.py, usuario_model.py, pedido_model.py, admin_model.py
                              ├── controllers/produto_, usuario_, pedido_, relatorio_, admin_, health_controller.py
                              ├── views/produto_, usuario_, pedido_, relatorio_, admin_, health_routes.py
                              ├── services/notification_service.py
                              └── middlewares/error_handler.py, auth.py
```

**Projeto 2 — ecommerce-api-legacy**

```
ANTES                         DEPOIS
src/app.js        (14)        src/server.js                 # entry point
src/AppManager.js (141)       src/app.js                    # composition root: createApp()
src/utils.js      (25)        src/config/index.js
                              src/database/connection.js (wrapper Promise + transaction), schema.js
                              src/models/user, course, enrollment, payment, auditLog Model.js
                              src/controllers/checkout, report, user Controller.js
                              src/routes/checkout, admin, user Routes.js + index.js
                              src/services/paymentService, passwordHasher, cacheService, logger.js
                              src/middlewares/errorHandler, asyncHandler, requireAdmin.js
                              src/errors/AppError.js
```

**Projeto 3 — task-manager-api**

```
ANTES                                   DEPOIS
app.py (app global + config literal)    app.py (create_app + entry point)
database.py                             database.py
models/ (MD5, password no to_dict)      models/ (werkzeug hash, to_dict seguro, is_overdue, constantes)
routes/ (regra + queries + categorias   routes/ (Blueprints finos) + category_routes.py
         misturadas em report_routes)   controllers/ task, user, report, category   ← NOVO
services/ (SMTP hardcoded, sem uso)     services/ (config injetada, usado na criação de task)
utils/helpers.py (código morto)         utils/time.py, validators.py
                                        config/settings.py, middlewares/, errors.py ← NOVOS
```

### Mudanças de contrato intencionais

| Projeto | Mudança | Motivo |
|---|---|---|
| 1 | `senha` removida das respostas de `/usuarios`; `secret_key`, `debug` e `db_path` removidos de `/health` | Dados sensíveis |
| 1 | `/admin/*` exige `X-Admin-Token` (403 sem ele); `/admin/query` só aceita `SELECT` | Segurança |
| 1 | Validação nova retorna 400 (antes 500) para body ausente, preço não numérico, itens inválidos; `PUT /pedidos/<id>/status` de pedido inexistente → 404; e-mail duplicado → 409; `DELETE /produtos` é exclusão lógica | Correção |
| 2 | Erros passam de texto puro para JSON `{"error": "<mesma mensagem>"}` (mesmos status) | Error handler central |
| 2 | Relatório financeiro e `DELETE /api/users/:id` exigem `X-Admin-Token`; delete remove matrículas/pagamentos e responde 404 se o usuário não existe | Segurança / integridade |
| 2 | Pagamento recusado não cria mais o usuário antes de recusar | Transação |
| 3 | `password` removido das respostas; `token` agora é assinado (itsdangerous) e expira (`TOKEN_MAX_AGE_SECONDS`, padrão 8 h) | Segurança |
| 3 | `PUT` e `DELETE /users/<id>` exigem o próprio dono (`Authorization: Bearer <token do /login>`) ou um admin (usuário com papel admin ou `X-Admin-Token`): anônimo → 401, outro usuário → 403. Atribuir `role` admin/manager e alterar `active` só por admin (403) | Account takeover / escalonamento de privilégio (Execução 2) |
| 3 | Entradas inválidas que davam 500 (priority string, `int('abc')`, body ausente) agora dão 400; delete de categoria desvincula as tasks | Correção |

### Checklist de validação

| Item | P1 | P2 | P3 |
|---|---|---|---|
| **Fase 1** — Linguagem detectada corretamente | ✅ Python | ✅ JavaScript/Node | ✅ Python |
| Framework detectado corretamente | ✅ Flask 3.1.1 | ✅ Express 4.18 | ✅ Flask 3.0 + SQLAlchemy |
| Domínio descrito corretamente | ✅ E-commerce | ✅ LMS com checkout | ✅ Task Manager |
| Número de arquivos condiz com a realidade | ✅ 4 | ✅ 3 | ✅ 12 (+3 `__init__` vazios) |
| **Fase 2** — Relatório segue o template | ✅ | ✅ | ✅ |
| Cada finding tem arquivo e linhas exatos | ✅ | ✅ | ✅ |
| Findings ordenados CRITICAL → LOW | ✅ | ✅ | ✅ |
| Mínimo de 5 findings | ✅ 19 | ✅ 16 | ✅ 15 |
| Detecção de APIs deprecated incluída | ✅ (nenhuma, declarado) | ✅ (nenhuma, declarado) | ✅ 2 APIs, 33 locais |
| Skill pausa e pede confirmação antes da Fase 3 | ✅ | ✅ | ✅ |
| **Fase 3** — Estrutura segue MVC | ✅ | ✅ | ✅ |
| Configuração extraída (sem hardcoded) | ✅ `src/config/settings.py` | ✅ `src/config/index.js` | ✅ `config/settings.py` |
| Models abstraem os dados | ✅ | ✅ | ✅ |
| Views/Routes separadas | ✅ `src/views/` | ✅ `src/routes/` | ✅ `routes/` |
| Controllers concentram o fluxo | ✅ | ✅ | ✅ |
| Error handling centralizado | ✅ | ✅ | ✅ |
| Entry point claro | ✅ `app.py` | ✅ `src/server.js` | ✅ `app.py` |
| Aplicação inicia sem erros | ✅ | ✅ | ✅ |
| Endpoints originais respondem corretamente | ✅ 22/22 | ✅ 8/8 | ✅ 31/31 |
| Controle de acesso (Fase 3.4, adicionado na Execução 2 da skill) | ✅ `/admin/*` sem token → 403 | ✅ relatório e `DELETE /api/users/:id` sem token → 403 | ✅ `PUT`/`DELETE /users/<id>`: anônimo → 401, conta alheia → 403 |

### Screenshots das aplicações rodando após a refatoração

Cada app foi iniciado com o código refatorado e exercitado com `curl` (terminal + log do servidor). Arquivos em `reports/screenshots/`.

**Projeto 1 — code-smells-project (Flask):** login com payload de SQL injection rejeitado (401), `/admin/query` sem token → 403 e com token → 200.

![Projeto 1 rodando](reports/screenshots/project-1-running.png)

**Projeto 2 — ecommerce-api-legacy (Express):** checkout aprovado/recusado, relatório financeiro exige token, exclusão de usuário inexistente → 404 e cartão mascarado no log.

![Projeto 2 rodando](reports/screenshots/project-2-running.png)

**Projeto 3 — task-manager-api (Flask + SQLAlchemy), Execução 2:** o ataque do revisor (anônimo trocando a senha do admin `joao@email.com`) agora dá 401 e o login com a senha nova falha; outro usuário → 403; o dono altera a própria conta com o token do `/login`; um admin altera o `role` de outro usuário.

![Projeto 3 rodando](reports/screenshots/project-3-running.png)

### Logs das aplicações rodando após a refatoração

Os logs completos (comparação de status com o baseline, respostas e log do servidor) estão em `reports/validation/`. Trechos:

**Projeto 1** (`reports/validation/project-1.md`)
```
GET /produtos/999 -> 404                                refatorado: 404 ✓
POST /login -> 200                                      refatorado: 200 ✓
POST /pedidos -> 201                                    refatorado: 201 ✓
GET /relatorios/vendas -> 200                           refatorado: 200 ✓
# extras: SQLi no login ("' OR '1'='1' --") -> 401 · /admin/query sem token -> 403 · DELETE via /admin/query -> 400
```

**Projeto 2** (`reports/validation/project-2.md`)
```
POST /api/checkout -> 200                               refatorado: 200 ✓
POST /api/checkout -> 400                               refatorado: 400 ✓   {"error":"Pagamento recusado"}
GET /api/admin/financial-report -> 200                  refatorado: 200 ✓
DELETE /api/users/1 -> 200                              refatorado: 200 ✓
[...] INFO Processando pagamento de 497 com cartão ****4444     ← antes: número completo + chave do gateway
```

**Projeto 3, Execução 2** (`reports/validation/project-3-rerun.md`): ataque do revisor antes e depois
```
ANTES  ATAQUE: anônimo PUT /users/1 {password}            -> 200
ANTES  ATAQUE: login joao@email.com com a senha nova       -> 200   ← conta admin tomada
DEPOIS ATAQUE: anônimo PUT /users/1 {password}            -> 401
DEPOIS ATAQUE: login joao@email.com com a senha nova       -> 401
DEPOIS maria (user) PUT /users/1 (conta alheia)           -> 403
DEPOIS maria (user) PUT /users/2 {name,password} (própria) -> 200
DEPOIS joao (admin) PUT /users/3 {role:manager}           -> 200
# baseline: 31/31 com o mesmo status
```

**Projeto 3** (`reports/validation/project-3.md`)
```
GET /tasks -> 200                                       refatorado: 200 ✓
POST /tasks -> 400                                      refatorado: 400 ✓
POST /login -> 200                                      refatorado: 200 ✓   (token assinado, sem password)
GET /reports/summary -> 200                             refatorado: 200 ✓
# seed.py executado com -W error::DeprecationWarning sem falhar; servidor com -W always sem warnings
```

### Comportamento da skill em stacks diferentes

- **Monolito Python (P1)**: transformação mais profunda — 4 arquivos viraram uma árvore `src/` completa. O maior risco era SQL Injection espalhado; o grep do AP-02 confirmou zero concatenações no fim.
- **Node/Express (P2)**: o problema dominante não era SQL (já parametrizado), mas callbacks sem transação e God Class. O playbook P-10 (wrapper Promise + `db.transaction()` com fila para serializar transações na conexão única) foi o ponto central. As mensagens de erro foram mantidas, só mudou o formato (texto → JSON).
- **Flask parcialmente organizado (P3)**: a skill **não** recriou a estrutura do zero — manteve as pastas existentes e acrescentou a camada que faltava (controllers). Foi o único projeto com APIs deprecated de fato, e o único em que a auditoria precisou avaliar se cada camada *existente* cumpria seu papel (models vazando senha, service morto com credenciais, categorias dentro de `report_routes`).

---

## D) Como Executar

### Pré-requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado.
- Python 3.10+ (projetos 1 e 3) e Node.js 18–24 (projeto 2; recomendado 22 LTS por causa do binário do `sqlite3`).

### Executar a skill

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch ../reports/audit-project-1.md"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch ../reports/audit-project-2.md"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch ../reports/audit-project-3.md"
```

O argumento é opcional e indica onde salvar o relatório da Fase 2. A skill imprime a Fase 1, a Fase 2 e para em `Proceed with refactoring (Phase 3)? [y/n]`; responda `y` para refatorar.

> Para reexecutar a skill no código **original**, faça checkout do commit inicial (`git checkout 6d1ce62 -- <projeto>`), já que os projetos neste repositório já estão refatorados.

### Validar a refatoração manualmente

```bash
# Projeto 1
cd code-smells-project && pip install -r requirements.txt
ADMIN_TOKEN=dev SECRET_KEY=dev python app.py
curl localhost:5000/produtos
curl -X POST localhost:5000/login -H 'Content-Type: application/json' -d '{"email":"joao@email.com","senha":"123456"}'

# Projeto 2
cd ecommerce-api-legacy && npm install
ADMIN_TOKEN=dev npm start
curl -X POST localhost:3000/api/checkout -H 'Content-Type: application/json' \
  -d '{"usr":"Ana","eml":"ana@x.com","pwd":"s3nha","c_id":2,"card":"4111222233334444"}'
curl localhost:3000/api/admin/financial-report -H 'X-Admin-Token: dev'

# Projeto 3
cd task-manager-api && pip install -r requirements.txt
python seed.py && SECRET_KEY=dev python app.py
curl localhost:5000/tasks
curl localhost:5000/reports/summary
# editar a própria conta: token do /login no header Authorization (anônimo → 401, conta alheia → 403)
TOKEN=$(curl -s -X POST localhost:5000/login -H 'Content-Type: application/json' \
  -d '{"email":"maria@email.com","password":"abcd"}' | python -c 'import sys,json; print(json.load(sys.stdin)["token"])')
curl -X PUT localhost:5000/users/2 -H "Authorization: Bearer $TOKEN" -H 'Content-Type: application/json' -d '{"name":"Maria S."}'
```

O que verificar: a aplicação sobe sem erro, os endpoints respondem com os mesmos status do original (ver `reports/validation/`), e os greps do final de `anti-patterns-catalog.md` não encontram ocorrências.
