# Audit Report — Projeto 3 (task-manager-api)

> Saída das execuções da skill `/refactor-arch` (Fases 1 e 2) no projeto `task-manager-api/`.
>
> - **Execução 1**: código original (abaixo).
> - **Execução 2**: re-execução após a correção do padrão P-14 (autorização do recurso inteiro, dono ou admin), feita porque a Execução 1 protegeu só o campo `role` e deixou `PUT`/`DELETE /users/<id>` abertos. Ver [Execução 2](#execução-2--re-execução-após-correção-do-p-14).

## Execução 1 — código original

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3 (ambiente: 3.14)
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1 (SQLAlchemy 2.x), flask-cors 4.0.0, marshmallow 3.20.1 (não usado),
               requests 2.31.0 (não usado), python-dotenv 1.0.0 (não usado)
Domain:        Task Manager (tarefas, usuários, categorias, relatórios de produtividade)
Architecture:  Camadas parciais — pacotes models/, routes/, services/, utils/ existem, mas as rotas concentram
               validação, regra de negócio, queries e serialização; não há controllers, config, nem error handler
Entry point:   app.py (python seed.py && python app.py → http://0.0.0.0:5000)
Source files:  12 files analyzed (+3 __init__ vazios) | ~1158 lines of code
DB tables:     users, tasks, categories (SQLite tasks.db via SQLAlchemy)
Endpoints:     22 endpoints mapeados
================================
```

| Método | Rota | Handler |
|---|---|---|
| GET | / | app.py:26 index |
| GET | /health | app.py:22 health |
| GET | /tasks | routes/task_routes.py:11 get_tasks |
| GET | /tasks/<id> | routes/task_routes.py:65 get_task |
| POST | /tasks | routes/task_routes.py:85 create_task |
| PUT | /tasks/<id> | routes/task_routes.py:156 update_task |
| DELETE | /tasks/<id> | routes/task_routes.py:225 delete_task |
| GET | /tasks/search | routes/task_routes.py:240 search_tasks |
| GET | /tasks/stats | routes/task_routes.py:273 task_stats |
| GET | /users | routes/user_routes.py:10 get_users |
| GET | /users/<id> | routes/user_routes.py:27 get_user |
| POST | /users | routes/user_routes.py:42 create_user |
| PUT | /users/<id> | routes/user_routes.py:92 update_user |
| DELETE | /users/<id> | routes/user_routes.py:134 delete_user |
| GET | /users/<id>/tasks | routes/user_routes.py:153 get_user_tasks |
| POST | /login | routes/user_routes.py:185 login |
| GET | /reports/summary | routes/report_routes.py:12 summary_report |
| GET | /reports/user/<id> | routes/report_routes.py:103 user_report |
| GET | /categories | routes/report_routes.py:157 get_categories |
| POST | /categories | routes/report_routes.py:167 create_category |
| PUT | /categories/<id> | routes/report_routes.py:190 update_category |
| DELETE | /categories/<id> | routes/report_routes.py:211 delete_category |

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1
Files:   12 analyzed | ~1158 lines of code
Date:    2026-11-26
```

## Summary
CRITICAL: 3 | HIGH: 3 | MEDIUM: 6 | LOW: 3 | Total: 15

## Findings

### F-01 [CRITICAL] Hardcoded Credentials (AP-01)
File: app.py:11-13, services/notification_service.py:7-10
Description: `SECRET_KEY = 'super-secret-key-123'` e URI do banco literais em `app.py`; `NotificationService` com host, usuário e senha SMTP literais (`email_password = 'senha123'`).
Impact: Segredos versionados; credencial de e-mail exposta; sem configuração por ambiente (o `python-dotenv` está no requirements mas não é usado).
Recommendation: `config/settings.py` lendo variáveis de ambiente (com `load_dotenv`), `.env.example`, service recebendo config por injeção (Playbook P-01).

### F-02 [CRITICAL] Hash MD5 e senha exposta nas respostas (AP-04)
File: models/user.py:27-32, models/user.py:16-25, routes/user_routes.py:33, routes/user_routes.py:85, routes/user_routes.py:129, routes/user_routes.py:209-210, routes/user_routes.py:64, routes/user_routes.py:115
Description: Senhas com `hashlib.md5` sem salt; `User.to_dict()` inclui `'password'`, devolvido em `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`; o login devolve token falso previsível `'fake-jwt-token-' + str(user.id)`; senha mínima de 4 caracteres.
Impact: Hash MD5 quebrado em segundos; qualquer cliente coleta hashes; o "token" é forjável por qualquer um.
Recommendation: `werkzeug.security` para hash, `to_dict()` sem campos sensíveis, token assinado com `itsdangerous` usando `SECRET_KEY` (Playbook P-04, P-05).

### F-03 [CRITICAL] Debug exposto e escalonamento de privilégio (AP-05)
File: app.py:34, routes/user_routes.py:52, routes/user_routes.py:71, routes/user_routes.py:119-122
Description: `app.run(debug=True, host='0.0.0.0')` hardcoded; qualquer cliente anônimo cria usuário com `role: "admin"` ou promove um usuário existente via `PUT /users/<id>`.
Impact: Debugger do Werkzeug permite execução remota de código; qualquer pessoa vira administrador.
Recommendation: `debug`/`host` via config; atribuição de papel diferente de `user` exige `X-Admin-Token` (Playbook P-14).

### F-04 [HIGH] Regra de negócio e acesso a dados nas rotas — camada Controller inexistente (AP-06)
File: routes/task_routes.py:11-299, routes/user_routes.py:10-211, routes/report_routes.py:12-155, routes/report_routes.py:157-223
Description: Os Blueprints validam entrada, calculam atraso, agregam estatísticas, consultam `Model.query` e fazem `db.session.commit()` diretamente. O CRUD de categorias está dentro de `report_routes.py` (responsabilidade misturada).
Impact: Regras não reutilizáveis (as mesmas contas aparecem em 3 arquivos) e não testáveis sem HTTP.
Recommendation: Criar `controllers/` (task, user, report, category); rotas finas; Blueprint próprio para categorias (Playbook P-06, P-03).

### F-05 [HIGH] Acoplamento sem composition root e service com estado/config fixos (AP-08, AP-07)
File: app.py:9-31, seed.py:2, services/notification_service.py:4-10
Description: `app` criado em nível de módulo com `db.create_all()` executado no import; `seed.py` depende de importar esse objeto global. `NotificationService` instancia a própria configuração SMTP e guarda notificações em lista na instância (`self.notifications = []`); não é usado por nenhuma rota.
Impact: Impossível criar app com outra config (testes); service não substituível nem configurável.
Recommendation: `create_app(settings)` como composition root; service recebe config e é injetado; seed usa a factory (Playbook P-07).

### F-06 [HIGH] Exclusão de categoria deixa tasks órfãs (AP-10)
File: routes/report_routes.py:211-223
Description: `db.session.delete(cat)` sem tratar `tasks.category_id`; tasks continuam apontando para id inexistente (SQLite não aplica FK por padrão).
Impact: `category_name` nulo inesperado, filtros e relatórios inconsistentes.
Recommendation: Nulificar `category_id` das tasks na mesma transação do delete (Playbook P-10).

### F-07 [MEDIUM] Queries N+1 e agregações ineficientes (AP-11)
File: routes/task_routes.py:41-57, routes/user_routes.py:13-23, routes/report_routes.py:55-68, routes/report_routes.py:159-164, routes/report_routes.py:15-28, routes/report_routes.py:30-43, routes/task_routes.py:275-287
Description: `User.query.get`/`Category.query.get` por task em `GET /tasks`; `len(u.tasks)` (lazy load) por usuário; `Task.query.filter_by(user_id=...)` por usuário no resumo; `count()` por categoria; 9 `COUNT` separados por status/prioridade; `Task.query.all()` para contar atrasadas em Python.
Impact: Dezenas de queries por requisição, crescendo com o volume.
Recommendation: `joinedload`, `GROUP BY` com `func.count`, filtro de atraso no SQL (Playbook P-09).

### F-08 [MEDIUM] Validação e lógica de domínio duplicadas e inconsistentes (AP-12)
File: routes/task_routes.py:30-39, routes/task_routes.py:71-80, routes/task_routes.py:283-287, routes/report_routes.py:33-43, routes/report_routes.py:132-135, routes/user_routes.py:171-180, models/task.py:38-60, utils/helpers.py:57-108, routes/task_routes.py:110-114, routes/task_routes.py:177-184, routes/task_routes.py:166-170, routes/task_routes.py:260-264, routes/user_routes.py:61, routes/user_routes.py:106, routes/report_routes.py:196-197
Description: A regra "task atrasada" é reimplementada em 6 lugares apesar de existir `Task.is_overdue()`; serialização de task duplicada (task_routes.py:17-28, user_routes.py:162-169); validação de status/prioridade copiada em rotas, model e `helpers.process_task_data` (nunca usado); regex de e-mail duplicada. Inconsistências geram 500: `priority` string (`'3' < 1` → TypeError), `title` não-string no PUT, `int('abc')` na busca, `PUT /categories` sem body (`'name' in None`).
Impact: Regras divergentes e erros 500 para entradas inválidas.
Recommendation: Regras no model (`is_overdue`, constantes) e validação única em `controllers` lançando `ValidationError` (Playbook P-08, P-06).

### F-09 [MEDIUM] Tratamento de erro genérico e sem handler central (AP-13)
File: routes/task_routes.py:62, routes/task_routes.py:137, routes/task_routes.py:204, routes/task_routes.py:236, routes/user_routes.py:130, routes/user_routes.py:149, routes/report_routes.py:186, routes/report_routes.py:207, routes/report_routes.py:221, utils/helpers.py:46, utils/helpers.py:49, utils/helpers.py:88
Description: 12 `except:` nus (capturam até `KeyboardInterrupt`/`SystemExit`); cada rota formata o próprio erro; não há `errorhandler` registrado.
Impact: Bugs mascarados, respostas inconsistentes.
Recommendation: `AppError` + `register_error_handlers` com rollback de sessão em erro inesperado (Playbook P-08).

### F-10 [MEDIUM] APIs deprecated (AP-14)
File: models/task.py:15-16, models/task.py:52, models/category.py:11, models/user.py:14, routes/task_routes.py:31, routes/task_routes.py:72, routes/task_routes.py:215, routes/task_routes.py:285, routes/report_routes.py:35, routes/report_routes.py:42, routes/report_routes.py:45, routes/report_routes.py:71, routes/report_routes.py:133, routes/user_routes.py:172, services/notification_service.py:35, utils/helpers.py:38, seed.py:66-74, routes/task_routes.py:42, routes/task_routes.py:51, routes/task_routes.py:67, routes/task_routes.py:117, routes/task_routes.py:122, routes/task_routes.py:158, routes/task_routes.py:188, routes/task_routes.py:195, routes/task_routes.py:227, routes/user_routes.py:29, routes/user_routes.py:94, routes/user_routes.py:136, routes/user_routes.py:155, routes/report_routes.py:105, routes/report_routes.py:192, routes/report_routes.py:213
Description: `datetime.utcnow()` (deprecated desde Python 3.12 — o `seed.py` já emite `DeprecationWarning`) e `Model.query.get(id)` (API legada no SQLAlchemy 2.0, `LegacyAPIWarning`).
Impact: Quebra em upgrades; warnings em produção.
Recommendation: Helper `utcnow()` com `datetime.now(timezone.utc)` (naive UTC para compatibilidade com as colunas) e `db.session.get(Model, id)` (Playbook P-11).

### F-11 [MEDIUM] Logging com print (AP-15)
File: routes/task_routes.py:149, routes/task_routes.py:153, routes/task_routes.py:219, routes/task_routes.py:234, routes/user_routes.py:83, routes/user_routes.py:89, routes/user_routes.py:147, services/notification_service.py:21, services/notification_service.py:24, utils/helpers.py:39-41
Description: `print()` como log de operações e erros.
Impact: Sem níveis nem destino configurável.
Recommendation: `logging` configurado no composition root (Playbook P-13).

### F-12 [MEDIUM] CORS aberto (AP-16)
File: app.py:15
Description: `CORS(app)` sem restrição de origens.
Impact: Qualquer site chama a API pelo navegador do usuário.
Recommendation: Origens via config `CORS_ORIGINS` (Playbook P-01).

### F-13 [LOW] Magic numbers / strings (AP-17)
File: routes/task_routes.py:96-114, routes/task_routes.py:167-184, routes/user_routes.py:64, routes/user_routes.py:71, routes/user_routes.py:115, routes/user_routes.py:120, routes/report_routes.py:129, routes/report_routes.py:180, utils/helpers.py:110-116
Description: Listas de status/roles, limites de título (3/200), prioridade (1–5, `<= 2` = alta), senha mínima (4) e cor padrão `'#000000'` literais nas rotas, enquanto as constantes `VALID_STATUSES`, `VALID_ROLES`, `MAX_TITLE_LENGTH` etc. existem em `utils/helpers.py` e não são usadas.
Impact: Regras divergentes ao alterar um valor.
Recommendation: Constantes únicas no domínio (Playbook P-12).

### F-14 [LOW] Imports e código mortos (AP-19)
File: app.py:7, routes/task_routes.py:7, routes/user_routes.py:6, routes/report_routes.py:7-8, models/task.py:3, utils/helpers.py:1-7, utils/helpers.py:9-12, utils/helpers.py:25-34, utils/helpers.py:52-108, requirements.txt:4-5
Description: `import os, sys, json, datetime`/`time`/`hashlib`/`math` sem uso; funções `format_date`, `sanitize_string`, `generate_id`, `is_valid_color`, `process_task_data` nunca chamadas; `marshmallow` e `requests` no requirements sem uso.
Impact: Ruído, dependências desnecessárias.
Recommendation: Remover (Playbook P-12).

### F-15 [LOW] Condicionais verbosas e contadores manuais (AP-20)
File: models/task.py:38-60, models/user.py:34-38, utils/helpers.py:52-55, routes/report_routes.py:56-61, routes/report_routes.py:119-135
Description: `if x: return True else: return False`; `is_overdue` com 3 níveis de `if`; contagens com `x = x + 1` em laço.
Impact: Legibilidade.
Recommendation: Expressões booleanas diretas e agregações no banco (Playbook P-12, P-09).

## Deprecated APIs
| Local | API deprecated | Substituto moderno |
|---|---|---|
| models/*, routes/*, services/notification_service.py:35, utils/helpers.py:38, seed.py:66-74 | `datetime.utcnow()` (Python ≥ 3.12) | `datetime.now(timezone.utc)` (helper `utcnow()` naive UTC) |
| routes/task_routes.py (9×), routes/user_routes.py (4×), routes/report_routes.py (3×) | `Model.query.get(id)` (SQLAlchemy 2.0 legacy) | `db.session.get(Model, id)` |

## Architecture Assessment
Current:  Camadas parciais: models e Blueprints existem, mas rotas fazem papel de controller e de repositório; sem config, sem error handler, service morto com credenciais.
Target:   MVC — `config/settings.py`, `models/` (entidades com regras intrínsecas e serialização segura), `controllers/` (task, user, report, category), `routes/` como Views finas (categorias em Blueprint próprio), `services/` configurado por injeção, `middlewares/` (error handler + auth admin), `create_app()` em `app.py`.
Key moves: (1) config via env; (2) extrair controllers das rotas; (3) eliminar N+1/agregações; (4) error handler central; (5) substituir APIs deprecated e hash MD5.

```
================================
Total: 15 findings
================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

---

## Execução 2 — re-execução após correção do P-14

Motivo: na Execução 1, o F-03 recomendou exigir `X-Admin-Token` só para atribuir `role`. O `PUT /users/<id>` continuou aberto para os demais campos: um anônimo trocava a senha de `joao@email.com` (admin no `seed.py`) e fazia login como ele. A skill foi corrigida (catálogo AP-05: "armadilha da proteção parcial" e matriz de acesso obrigatória na Fase 2; playbook P-14: passos 4 a 6, dono ou admin no recurso inteiro; Fase 3.4: teste de autorização obrigatório) e executada de novo sobre o estado atual do projeto.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3 (ambiente: 3.14)
Framework:     Flask 3.0.0
Dependencies:  flask-sqlalchemy 3.1.1, flask-cors 4.0.0, python-dotenv 1.0.0 (itsdangerous via Flask)
Domain:        Task Manager (usuários com papéis user/manager/admin, tasks com prioridade/prazo, categorias, relatórios)
Architecture:  MVC já aplicado na Execução 1 (config/, models/, controllers/, routes/, services/, middlewares/,
               composition root em app.py); autenticação só por X-Admin-Token; /login emite token que nada verifica
Entry point:   app.py (create_app)
Source files:  28 files analyzed | ~1080 lines of code
DB tables:     users, tasks, categories (SQLite via SQLAlchemy, seed.py)
Endpoints:     22 endpoints mapeados
================================
```

**Matriz de acesso (endpoints que alteram dados):**

| Endpoint | Quem pode hoje | Quem deveria poder |
|---|---|---|
| `POST /users` com `role` ≠ user | admin (X-Admin-Token) | admin |
| `POST /users` com `role` user | qualquer um | qualquer um (cadastro público) |
| `PUT /users/<id>` (nome, e-mail, **senha**, active) | **qualquer um, inclusive anônimo** | dono ou admin |
| `PUT /users/<id>` campo `role` | admin (X-Admin-Token) | admin |
| `DELETE /users/<id>` | **qualquer um, inclusive anônimo** | dono ou admin |
| `POST/PUT/DELETE /tasks`, `/categories` | qualquer um | ver R-05 |

Ataque reproduzido no código atual (`reports/validation/project-3-rerun.md`): `PUT /users/1 {"password":"hacked123"}` sem credenciais → 200; `POST /login` com `joao@email.com` / `hacked123` → 200 (conta admin tomada).

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api (Execução 2)
Stack:   Python + Flask 3.0 + Flask-SQLAlchemy 3.1
Files:   28 analyzed | ~1080 lines of code
Date:    2026-11-30
```

## Summary
CRITICAL: 2 | HIGH: 1 | MEDIUM: 1 | LOW: 1 | Total: 5

## Findings

### R-01 [CRITICAL] Edição de conta sem autorização: account takeover (AP-05)
File: routes/user_routes.py:26-29, controllers/user_controller.py:83-104
Description: `PUT /users/<id>` não verifica quem está chamando. Só o campo `role` exige `X-Admin-Token` (proteção parcial); `password`, `email`, `name` e `active` de **qualquer** conta podem ser alterados por um cliente anônimo.
Impact: Anônimo troca a senha de `joao@email.com` (admin no seed) e faz login como ele: escalonamento de privilégio completo, sem tocar no campo `role`. Também desativa ou sequestra o e-mail de qualquer usuário.
Recommendation: Autorização do recurso inteiro no controller: dono (`Authorization: Bearer` com o próprio id) ou admin; anônimo → 401, outro usuário → 403. `role` e `active` só por admin (Playbook P-14, passos 4–6).

### R-02 [CRITICAL] Exclusão de conta sem autenticação (AP-05)
File: routes/user_routes.py:31-34, controllers/user_controller.py:106-111
Description: `DELETE /users/<id>` apaga o usuário e todas as tasks dele sem nenhuma verificação de identidade.
Impact: Qualquer cliente apaga qualquer conta (inclusive admins) e os dados associados.
Recommendation: Mesma regra dono ou admin do R-01 (Playbook P-14, passo 5).

### R-03 [HIGH] Token de login emitido, mas nunca verificado (AP-05)
File: controllers/user_controller.py:19-20, controllers/user_controller.py:126
Description: `/login` assina um token com `URLSafeTimedSerializer`, mas nenhuma rota o lê: não existe autenticação de usuário, só o `X-Admin-Token` global. Sem `max_age`, o token também não expiraria se fosse usado.
Impact: Não há como o servidor saber quem é o solicitante, o que torna o R-01 e o R-02 impossíveis de corrigir sem isso.
Recommendation: Ler `Authorization: Bearer`, validar assinatura e expiração (`max_age` vindo da config), resolver o usuário ativo; token inválido → 401 (Playbook P-14, passo 4).

### R-04 [MEDIUM] Mutações de tasks e categorias sem autenticação (AP-05)
File: routes/task_routes.py:17-30, routes/category_routes.py:12-23
Description: `POST/PUT/DELETE /tasks` e `/categories` aceitam qualquer cliente, como no projeto original.
Impact: Qualquer cliente altera ou apaga tasks/categorias de outros usuários.
Recommendation: Exigir autenticação e checar dono/papel. **Não aplicado nesta execução**: o domínio permite atribuir task a outro usuário (`user_id` no body) e o projeto original não define regra de propriedade para tasks nem categorias; exigir token em todas as rotas mudaria o contrato de 9 endpoints validados. Registrado como recomendação; contas (R-01/R-02) são o caminho de escalonamento de privilégio e foram priorizadas.

### R-05 [LOW] Lógica de token acoplada ao UserController (AP-08)
File: controllers/user_controller.py:19-20
Description: O controller recebe `secret_key` e instancia o serializer de token internamente.
Impact: Emissão e verificação de token não podem ser reaproveitadas pelo middleware nem trocadas em teste.
Recommendation: `services/token_service.py` (emite/verifica com `max_age`) criado no composition root e injetado (Playbook P-07).

## Deprecated APIs
| Local | API deprecated | Substituto moderno |
|---|---|---|
| — | Nenhuma API deprecated detectada (corrigidas na Execução 1) | — |

## Architecture Assessment
Current:  MVC aplicado; falta a camada de autenticação de usuário e a regra de autorização por recurso.
Target:   `services/token_service.py`; `middlewares/auth.py` só extrai credenciais (`bearer_token()`, `has_admin_token()`); `UserController` resolve o `Requester` e aplica dono ou admin em `update_user`/`delete_user`.
Key moves: (1) TokenService com expiração; (2) Requester no controller; (3) PUT/DELETE /users/<id> dono ou admin; (4) role/active só admin; (5) teste de autorização na validação.

```
================================
Total: 5 findings
================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```
