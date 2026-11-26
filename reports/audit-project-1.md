# Audit Report — Projeto 1 (code-smells-project)

> Saída da execução da skill `/refactor-arch` (Fases 1 e 2) no projeto `code-smells-project/`.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python 3 (ambiente: 3.14)
Framework:     Flask 3.1.1
Dependencies:  flask-cors 5.0.1, sqlite3 (stdlib)
Domain:        E-commerce API (produtos, usuários, pedidos, itens de pedido, relatório de vendas)
Architecture:  Monolítica com camadas nominais — 4 arquivos; "models.py" mistura SQL e regra de negócio de 4 domínios,
               "controllers.py" mistura HTTP, validação, notificações e SQL; app.py tem rotas admin com SQL direto
Entry point:   app.py (python app.py → http://0.0.0.0:5000)
Source files:  4 files analyzed | ~780 lines of code
DB tables:     produtos, usuarios, pedidos, itens_pedido (SQLite loja.db)
Endpoints:     19 endpoints mapeados
================================
```

| Método | Rota | Handler |
|---|---|---|
| GET | / | app.py:32 index |
| GET | /health | controllers.py:264 health_check |
| GET | /produtos | controllers.py:5 listar_produtos |
| GET | /produtos/busca | controllers.py:111 buscar_produtos |
| GET | /produtos/<id> | controllers.py:14 buscar_produto |
| POST | /produtos | controllers.py:24 criar_produto |
| PUT | /produtos/<id> | controllers.py:64 atualizar_produto |
| DELETE | /produtos/<id> | controllers.py:98 deletar_produto |
| GET | /usuarios | controllers.py:128 listar_usuarios |
| GET | /usuarios/<id> | controllers.py:136 buscar_usuario |
| POST | /usuarios | controllers.py:146 criar_usuario |
| POST | /login | controllers.py:167 login |
| POST | /pedidos | controllers.py:188 criar_pedido |
| GET | /pedidos | controllers.py:229 listar_todos_pedidos |
| GET | /pedidos/usuario/<usuario_id> | controllers.py:222 listar_pedidos_usuario |
| PUT | /pedidos/<pedido_id>/status | controllers.py:237 atualizar_status_pedido |
| GET | /relatorios/vendas | controllers.py:257 relatorio_vendas |
| POST | /admin/reset-db | app.py:47 reset_database |
| POST | /admin/query | app.py:59 executar_query |

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1
Files:   4 analyzed | ~780 lines of code
Date:    2026-11-26
```

## Summary
CRITICAL: 5 | HIGH: 5 | MEDIUM: 5 | LOW: 4 | Total: 19

## Findings

### F-01 [CRITICAL] Hardcoded Credentials (AP-01)
File: app.py:7, controllers.py:285-289
Description: `SECRET_KEY` hardcoded como `'minha-chave-super-secreta-123'` e o mesmo segredo é **devolvido na resposta** de `GET /health` (`"secret_key": "minha-chave-super-secreta-123"`), junto com `db_path` e `debug`.
Impact: Qualquer cliente obtém a chave usada para assinar sessões; o segredo fica versionado no Git e é igual em todos os ambientes.
Recommendation: Ler `SECRET_KEY`/`DEBUG`/caminho do banco de variáveis de ambiente em um módulo de config e remover segredos da resposta do health check (Playbook P-01, P-05).

### F-02 [CRITICAL] SQL Injection (AP-02)
File: models.py:28, models.py:47-50, models.py:57-61, models.py:68, models.py:92, models.py:109-111, models.py:126-129, models.py:140, models.py:148-151, models.py:155, models.py:157-166, models.py:174, models.py:188, models.py:192, models.py:220, models.py:224, models.py:279-281, models.py:289-297
Description: Praticamente todas as queries são montadas por concatenação, ex.: `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"` (login) e `" AND (nome LIKE '%" + termo + "%' ...)"` (busca).
Impact: Bypass de login com `' OR '1'='1' --`, leitura/alteração/destruição arbitrária do banco através de qualquer campo de entrada.
Recommendation: Queries parametrizadas com placeholders `?` em toda a camada de Model; filtros dinâmicos com lista paralela de parâmetros (Playbook P-02).

### F-03 [CRITICAL] God File / God Class (AP-03)
File: models.py:1-314, controllers.py:1-292, app.py:1-88
Description: `models.py` concentra SQL, regras de negócio (checagem de estoque, cálculo de total, faixas de desconto) e formatação para 4 domínios (produtos, usuários, pedidos, relatórios). `controllers.py` mistura HTTP, validação, notificações e SQL direto (`health_check`, linhas 264-292). `app.py` mistura configuração, registro de rotas e endpoints administrativos com SQL (linhas 47-78).
Impact: Nenhuma unidade testável isoladamente; qualquer alteração em um domínio arrisca os outros.
Recommendation: Decompor em `models/`, `controllers/` e `views/` por domínio, com composition root em `create_app()` (Playbook P-03, P-07).

### F-04 [CRITICAL] Senhas em texto puro e expostas na API (AP-04)
File: database.py:31, database.py:75-83, models.py:83, models.py:99, models.py:109-111, models.py:126-129
Description: A coluna `senha` armazena texto puro (seed com `"admin123"`, `"123456"`); `get_todos_usuarios`/`get_usuario_por_id` retornam o campo `"senha"` em `GET /usuarios` e `GET /usuarios/<id>`; o login compara a senha em SQL (`AND senha = '...'`).
Impact: Qualquer cliente lista as senhas de todos os usuários (inclusive admin); vazamento do arquivo `.db` expõe todas as credenciais.
Recommendation: Hash com `werkzeug.security.generate_password_hash`, verificação com `check_password_hash` no controller e serialização por lista explícita de campos públicos (Playbook P-04, P-05).

### F-05 [CRITICAL] Endpoints administrativos sem autenticação + execução de SQL arbitrário + debug ligado (AP-05)
File: app.py:47-57, app.py:59-78, app.py:8, app.py:88
Description: `POST /admin/reset-db` apaga todas as tabelas e `POST /admin/query` executa qualquer SQL recebido no body (`cursor.execute(query)`), ambos sem autenticação. `DEBUG=True` e `app.run(host="0.0.0.0", debug=True)` hardcoded.
Impact: Qualquer pessoa na rede destrói ou exfiltra o banco; o debugger do Werkzeug exposto permite execução remota de código.
Recommendation: Exigir token admin via header (configurado por env, desabilitado se ausente), restringir `/admin/query` a um único `SELECT` em conexão somente leitura e tirar `debug` do código (Playbook P-14, P-01).

### F-06 [HIGH] Regra de negócio espalhada entre controller HTTP e model (AP-06)
File: controllers.py:24-62, controllers.py:188-220, controllers.py:237-255, models.py:133-169, models.py:256-262
Description: Validação de produto e de pedido feitas dentro das funções HTTP; regras de pedido (checagem de estoque, total) e de relatório (faixas de desconto) dentro da camada de dados, que devolve `{"erro": ...}` como valor de retorno.
Impact: Regras não reutilizáveis nem testáveis sem Flask e sem banco; camada de dados decide resposta de negócio.
Recommendation: Controllers concentram validação e regras; models só persistem/consultam; erros de negócio como exceções de domínio (Playbook P-06, P-08).

### F-07 [HIGH] Estado global mutável — conexão singleton compartilhada (AP-07)
File: database.py:4-11
Description: `db_connection` global criado com `check_same_thread=False` e compartilhado por todas as requisições/threads.
Impact: Condições de corrida; uma transação incompleta de uma requisição pode ser commitada por outra; impossível isolar testes.
Recommendation: Conexão por requisição com `flask.g` + `teardown_appcontext`, caminho do banco vindo da config (Playbook P-07).

### F-08 [HIGH] Acoplamento forte e efeitos colaterais inline (AP-08)
File: controllers.py:2-3, controllers.py:208-210, controllers.py:247-250
Description: Controllers importam o módulo `models` e `get_db` globais; notificações de e-mail/SMS/push simuladas com `print` no meio do fluxo de criação de pedido e de mudança de status.
Impact: Não há como trocar o provedor de notificação ou mockar dependências em testes; regra de negócio acoplada ao canal de notificação.
Recommendation: `NotificationService` injetado no composition root e chamado pelo controller (Playbook P-07, P-13).

### F-09 [HIGH] Criação de pedido sem transação explícita nem baixa de estoque atômica (AP-09)
File: models.py:133-169
Description: A checagem de estoque (linhas 139-146) e o `UPDATE produtos SET estoque = estoque - ...` (163-166) são operações separadas, sem `BEGIN/ROLLBACK`; em caso de exceção no meio, as escritas pendentes permanecem na conexão global e são commitadas pela próxima requisição. Há ainda uma segunda leitura redundante de `preco` (155-156).
Impact: Pedidos parciais, itens sem pedido, estoque negativo sob concorrência.
Recommendation: Executar inserts e baixa de estoque em `with db:` (commit/rollback automático) com `UPDATE ... WHERE estoque >= ?` (Playbook P-10).

### F-10 [HIGH] Exclusão de produto deixa itens de pedido órfãos (AP-10)
File: models.py:65-70
Description: `DELETE FROM produtos WHERE id = ...` remove fisicamente um produto referenciado por `itens_pedido`; os pedidos passam a exibir `"produto_nome": "Desconhecido"` (fallback em models.py:196 e 228).
Impact: Histórico de pedidos perde informação; relatórios inconsistentes.
Recommendation: Exclusão lógica (`ativo = 0`) mantendo o mesmo comportamento observável nas rotas de produto (Playbook P-10).

### F-11 [MEDIUM] Queries N+1 e agregações ineficientes (AP-11)
File: models.py:171-201, models.py:203-233, models.py:239-254
Description: Para cada pedido é feita uma query de itens (`cursor2`) e, para cada item, uma query de produto (`cursor3`) → 1 + N + N×M queries. O relatório de vendas faz 5 queries separadas (`COUNT`, `SUM`, 3× `COUNT ... WHERE status`).
Impact: Latência cresce linearmente com o número de pedidos/itens.
Recommendation: `JOIN` itens×produtos com `IN (...)` em uma única query; relatório com uma query `SUM(CASE ...)` (Playbook P-09).

### F-12 [MEDIUM] Validação duplicada, inconsistente ou ausente (AP-12)
File: controllers.py:28-54, controllers.py:72-90, controllers.py:118-121, controllers.py:169-170, controllers.py:239-240, models.py:140-146
Description: Validação de produto copiada entre criar e atualizar, mas o update não valida tamanho do nome nem categoria; `float(preco_min)` sem tratamento (texto → 500); `dados.get(...)` com body ausente (`None`) → `AttributeError` → 500 em login e status; itens do pedido sem validação (`item["produto_id"]` → `KeyError` → 500); status de pedido atualizado mesmo para pedido inexistente.
Impact: Erros 500 para entradas inválidas; dados inconsistentes no banco.
Recommendation: Funções de validação únicas por recurso no controller, lançando `ValidationError`/`NotFoundError` (Playbook P-08).

### F-13 [MEDIUM] Tratamento de erro espalhado e vazamento de detalhes (AP-13)
File: controllers.py:10-12, controllers.py:21-22, controllers.py:60-62, controllers.py:95-96, controllers.py:108-109, controllers.py:125-126, controllers.py:133-134, controllers.py:143-144, controllers.py:164-165, controllers.py:185-186, controllers.py:218-220, controllers.py:226-227, controllers.py:234-235, controllers.py:254-255, controllers.py:261-262, controllers.py:291-292, app.py:77-78
Description: O mesmo bloco `except Exception as e: return jsonify({"erro": str(e)}), 500` repetido em 17 lugares, devolvendo a mensagem interna da exceção ao cliente.
Impact: Duplicação massiva; vazamento de detalhes de SQL/stack para o cliente; bugs mascarados.
Recommendation: Hierarquia `AppError` + `register_error_handlers(app)` único que loga e responde 500 genérico (Playbook P-08).

### F-14 [MEDIUM] Logging com print e dados pessoais em log (AP-15)
File: controllers.py:8, controllers.py:11, controllers.py:57, controllers.py:61, controllers.py:106, controllers.py:161, controllers.py:179, controllers.py:182, controllers.py:208-210, controllers.py:219, controllers.py:248, controllers.py:250, app.py:56, app.py:83-86
Description: `print()` usado como log e como "envio" de notificações; e-mails de usuários impressos em login/criação.
Impact: Sem nível/destino configurável; dados pessoais em stdout.
Recommendation: `logging` configurado no composition root e `NotificationService` (Playbook P-13).

### F-15 [MEDIUM] CORS aberto para qualquer origem (AP-16)
File: app.py:9
Description: `CORS(app)` sem restrição de origens.
Impact: Qualquer site pode chamar a API a partir do navegador do usuário.
Recommendation: Origens permitidas vindas da config (`CORS_ORIGINS`) (Playbook P-01).

### F-16 [LOW] Magic numbers / strings (AP-17)
File: models.py:256-262, controllers.py:47-52, controllers.py:242, controllers.py:285-286
Description: Faixas de desconto (`10000`/`0.1`, `5000`/`0.05`, `1000`/`0.02`), limites de nome (`2`, `200`), lista de categorias e de status de pedido literais, `"versao": "1.0.0"` e `"ambiente": "producao"` hardcoded.
Impact: Regras de negócio escondidas; mudar uma regra exige caçar literais.
Recommendation: Constantes nomeadas no módulo de domínio/config (Playbook P-12).

### F-17 [LOW] Nomes pouco descritivos e shadowing de builtin (AP-18)
File: controllers.py:14, controllers.py:56, controllers.py:64, controllers.py:98, controllers.py:136, controllers.py:160, models.py:187, models.py:191, models.py:219, models.py:223
Description: Parâmetro/variável `id` sobrescreve o builtin `id()`; cursores nomeados `cursor2`, `cursor3`.
Impact: Legibilidade e risco de bugs sutis.
Recommendation: `produto_id`, `usuario_id`, nomes descritivos (Playbook P-12).

### F-18 [LOW] Imports mortos e código redundante (AP-19)
File: models.py:2, database.py:2, models.py:155-156
Description: `import sqlite3` em models.py e `import os` em database.py não são usados; segunda leitura de `preco` do produto já carregado no laço anterior.
Impact: Ruído e query extra por item.
Recommendation: Remover (Playbook P-12).

### F-19 [LOW] Código verboso e duplicado na serialização (AP-20)
File: models.py:12-21, models.py:31-40, models.py:304-313, controllers.py:200
Description: O mesmo dicionário de produto montado campo a campo em 3 lugares; `if not itens or len(itens) == 0` redundante.
Impact: Manutenção duplicada; risco de divergência entre endpoints.
Recommendation: Função única `_row_to_produto` / `dict(row)` com campos explícitos (Playbook P-12).

## Deprecated APIs
| Local | API deprecated | Substituto moderno |
|---|---|---|
| — | Nenhuma API deprecated detectada para Python 3.14 / Flask 3.1.1 / sqlite3 neste código | — |

## Architecture Assessment
Current:  Monolito com camadas apenas nominais: SQL, regra de negócio, validação, HTTP e configuração misturados em 4 arquivos, conexão global compartilhada.
Target:   MVC — `src/` com `config/`, `database/`, `models/` (SQL parametrizado por entidade), `controllers/` (fluxo e regras), `views/` (Blueprints finos), `services/` (notificações), `middlewares/` (erros e auth admin) e `create_app()` como composition root.
Key moves: (1) config via env; (2) models por entidade com queries parametrizadas; (3) controllers com validação/regra; (4) Blueprints por recurso; (5) error handler central + auth admin.

```
================================
Total: 19 findings
================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```
