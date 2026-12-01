# Catálogo de Anti-Patterns (Fase 2)

Cada entrada tem: **ID**, **severidade padrão**, **sinais de detecção** (objetivos — grep — e estruturais — leitura), **por que importa** e o **padrão do playbook** que corrige.

## Escala de severidade

- **CRITICAL** — falha grave de segurança ou arquitetura: expõe dados sensíveis, permite injeção/execução arbitrária, ou viola completamente a separação de responsabilidades (God Class com banco + regra + roteamento).
- **HIGH** — forte violação de MVC/SOLID que dificulta manutenção e testes: regra de negócio em rotas/controllers HTTP, acoplamento sem DI, estado global mutável, operações multi-escrita sem atomicidade.
- **MEDIUM** — padronização, duplicação, performance moderada: N+1, validação ausente/duplicada, tratamento de erro espalhado, APIs deprecated, logging inadequado.
- **LOW** — legibilidade: nomes ruins, magic numbers, imports mortos, condicionais verbosas.

> Ajuste de severidade: um anti-pattern pode subir um nível quando o impacto é ampliado (ex.: log que imprime número de cartão de crédito sobe de MEDIUM para CRITICAL). Justifique no finding.

---

## CRITICAL

### AP-01 — Credenciais / segredos hardcoded
- **Sinais objetivos**: `SECRET_KEY\s*=\s*['"]`, `password\s*[:=]\s*['"]`, `pass\w*\s*[:=]\s*['"]`, `api[_-]?key`, `pk_live_`, `sk_live_`, `token\s*[:=]\s*['"]`, URIs com usuário:senha, `smtp` + senha literal.
- **Sinais estruturais**: objeto `config` com valores literais de produção; segredo retornado em resposta (ex.: endpoint `/health` devolvendo `secret_key`).
- **Por que importa**: segredos versionados vazam no repositório; não há rotação por ambiente.
- **Correção**: Playbook **P-01**.

### AP-02 — SQL Injection (SQL montado por concatenação/interpolação)
- **Sinais objetivos**: `execute("... " + `, `execute(f"`, `"... WHERE x = '" + var + "'"`, `% var` em SQL, template string JS com `${}` dentro de SQL, `LIKE '%" + termo + "%'`.
- **Por que importa**: entrada do usuário vira código SQL — bypass de login (`' OR '1'='1`), exfiltração e destruição de dados.
- **Correção**: Playbook **P-02**.

### AP-03 — God Class / God File
- **Sinais estruturais**: um arquivo/classe concentra 3+ responsabilidades entre roteamento, SQL/acesso a dados, regra de negócio, validação, serialização e configuração; ou atende 3+ domínios (ex.: produtos, usuários, pedidos, relatórios no mesmo `models.py`); classe "Manager" que cria o banco, faz seed e registra rotas (`AppManager.initDb()` + `setupRoutes(app)`).
- **Sinais objetivos**: arquivo > ~300 linhas com SQL e handlers HTTP; métodos > ~50 linhas.
- **Por que importa**: impossível testar em isolamento; qualquer mudança afeta tudo.
- **Correção**: Playbook **P-03** (+ P-07 para composition root).

### AP-04 — Armazenamento/exposição insegura de senhas e dados sensíveis
- **Sinais objetivos**: senha salva em texto puro (`INSERT ... senha` sem hash); `hashlib.md5`/`sha1` para senha; "hash" caseiro (base64, loops); `to_dict()`/serialização incluindo `password`/`senha`; `console.log`/`print` de cartão, senha ou token; token falso previsível (`'fake-jwt-token-' + id`).
- **Por que importa**: vazamento do banco ou de logs compromete credenciais/cartões; MD5 é quebrado por força bruta em segundos.
- **Correção**: Playbook **P-04** e **P-05**.

### AP-05 — Endpoints administrativos/perigosos sem autenticação ou sem autorização por recurso
- **Sinais objetivos**: rotas `/admin/...` sem verificação de identidade; endpoint que executa SQL arbitrário recebido no body (`cursor.execute(dados["sql"])`); reset/drop de banco via HTTP; `debug=True` hardcoded em `app.run`; `host="0.0.0.0"` + debug.
- **Sinais de controle de acesso quebrado (Broken Access Control / IDOR)**: `PUT`/`PATCH`/`DELETE` em `/users/<id>` (ou qualquer recurso que represente uma conta: perfil, senha, e-mail, papel) que **não compara o solicitante com o `<id>` da URL**: qualquer cliente anônimo altera senha/e-mail de outra conta e depois faz login como ela (*account takeover*). Para cada endpoint que altera ou apaga um recurso, responda: *quem pode chamar isto?* Se a resposta é "qualquer um", é um finding.
- **Armadilha (proteção parcial)**: proteger só um **campo** (ex.: exigir admin para mudar `role`) enquanto o resto do recurso continua aberto **não resolve**: trocar a senha de uma conta admin dá o mesmo privilégio que mudar o `role`. A autorização é sobre **o recurso inteiro** (dono ou admin); as regras por campo (`role`, `active`: só admin) vêm **depois**, como camada extra.
- **Por que importa**: qualquer cliente lê/apaga o banco inteiro; o debugger do Werkzeug permite execução remota de código; qualquer pessoa assume a conta de outra, inclusive a de administradores.
- **Correção**: Playbook **P-14** (passos 4–6 para autorização por recurso).

---

## HIGH

### AP-06 — Regra de negócio em rotas/handlers HTTP (Fat Controller / Fat Route)
- **Sinais estruturais**: handler HTTP que valida, calcula totais/descontos, decide status de pagamento, monta relatórios, envia notificações e acessa o banco diretamente (`Model.query...` ou SQL dentro da função de rota).
- **Por que importa**: regra presa ao transporte HTTP não é reutilizável nem testável sem servidor.
- **Correção**: Playbook **P-06**.

### AP-07 — Estado global mutável / conexão singleton global
- **Sinais objetivos**: `global db_connection`, variáveis de módulo mutadas (`let globalCache = {}`, `let totalRevenue = 0`), `sqlite3.connect(..., check_same_thread=False)` compartilhado entre threads, listas em instância de service usada como armazenamento (`self.notifications = []`).
- **Por que importa**: condições de corrida, vazamento entre requisições, testes que interferem entre si.
- **Correção**: Playbook **P-07** (conexão por requisição / injeção).

### AP-08 — Acoplamento forte sem injeção de dependência
- **Sinais estruturais**: controllers/rotas instanciam dependências concretas (`new AppManager()`, `NotificationService()` dentro da função), importam módulos globais em vez de recebê-los; efeitos colaterais (e-mail/SMS/push, gateway de pagamento) codificados inline no fluxo.
- **Por que importa**: impossível substituir por mocks; trocar provedor exige editar regra de negócio.
- **Correção**: Playbook **P-07**.

### AP-09 — Operações multi-escrita sem transação / Callback Hell
- **Sinais estruturais**: sequência de `INSERT`/`UPDATE` relacionados sem `BEGIN/COMMIT/ROLLBACK`; callbacks aninhados 3+ níveis (`db.run(..., function(){ db.run(..., function(){ ... }) })`); erros ignorados em callbacks (`(err) => { res.json(...) }` sem checar `err`).
- **Por que importa**: falha no meio deixa o banco inconsistente (matrícula sem pagamento, pedido sem baixa de estoque); fluxo ilegível.
- **Correção**: Playbook **P-10**.

### AP-10 — Exclusão sem integridade referencial (registros órfãos)
- **Sinais**: `DELETE FROM users` sem tratar tabelas dependentes; mensagens como "dados ficaram sujos"; FK sem `ON DELETE`; delete de categoria deixando tasks apontando para id inexistente.
- **Por que importa**: relatórios mostram "Unknown", somas erradas, dados inconsistentes.
- **Correção**: Playbook **P-10** (exclusão em cascata dentro de transação ou nulificação explícita).

---

## MEDIUM

### AP-11 — Queries N+1
- **Sinais estruturais**: query dentro de `for`/`forEach` sobre resultado de outra query (`for row in rows: cursor.execute(... row["id"])`; `Model.query.get(t.user_id)` dentro de loop; `len(u.tasks)` com lazy load em loop; `this.db.get` dentro de `enrollments.forEach`).
- **Sinais de agregação ineficiente**: várias `COUNT(*)` separadas por status/prioridade; `Model.query.all()` para contar em Python.
- **Por que importa**: 1 + N (ou N×M) round-trips ao banco; degrada linearmente com o volume.
- **Correção**: Playbook **P-09**.

### AP-12 — Validação ausente, inconsistente ou duplicada
- **Sinais**: mesma validação copiada em create/update (ou em rotas e helpers); update sem as validações do create; acesso a `dados["campo"]` sem checar existência (KeyError → 500); comparação numérica sem checar tipo (`priority < 1` com string → TypeError → 500); `request.get_json()` usado sem checar `None`; regex de e-mail duplicada.
- **Por que importa**: dados inválidos no banco; erros 500 onde deveria ser 400; regras divergentes.
- **Correção**: Playbook **P-08** (validação centralizada no controller/validator + erro de domínio).

### AP-13 — Tratamento de erro espalhado / genérico
- **Sinais objetivos**: `except:` nu; `except Exception as e: return jsonify({"erro": str(e)}), 500` repetido em todo handler; `str(e)` devolvido ao cliente; `catch` vazio; callbacks que ignoram `err`.
- **Por que importa**: vaza detalhes internos, mascara bugs, duplicação massiva.
- **Correção**: Playbook **P-08**.

### AP-14 — Uso de APIs deprecated
Verifique contra a versão detectada na Fase 1. Tabela de referência:

| Stack | API deprecated (sinal) | Desde | Equivalente moderno |
|---|---|---|---|
| Python ≥ 3.12 | `datetime.utcnow()` / `datetime.utcfromtimestamp()` | 3.12 | `datetime.now(timezone.utc)` (ou helper que retorne UTC naive se o banco armazena naive) |
| SQLAlchemy ≥ 2.0 / Flask-SQLAlchemy ≥ 3.0 | `Model.query.get(id)` | 2.0 (LegacyAPIWarning) | `db.session.get(Model, id)` |
| SQLAlchemy ≥ 2.0 | `Model.query.filter(...).all()` (estilo 1.x) | 2.0 (legado) | `db.session.execute(db.select(Model).where(...)).scalars()` |
| Flask ≥ 2.3 | `app.before_first_request` | 2.3 (removido) | inicialização em `create_app()` |
| Flask ≥ 2.2 | `flask.json.JSONEncoder` customizado | 2.2 | `app.json` provider |
| Node.js | `new Buffer(...)` | Node 6 | `Buffer.from(...)` / `Buffer.alloc(...)` |
| Node.js | `url.parse()` | Node 11 | `new URL()` |
| Node.js | `crypto.createCipher` | Node 10 | `crypto.createCipheriv` |
| Node.js | `fs.exists` | Node 1 | `fs.existsSync` / `fs.promises.access` |
| Express 4 | `req.param()` | 4.11 | `req.params` / `req.query` / `req.body` |
| Express 4 | `res.send(status)` / `res.json(obj, status)` | 4.x | `res.status(s).send()` |
| Express 4 | `body-parser` separado para JSON | 4.16 | `express.json()` |
| Callbacks de driver (Node) | APIs só-callback com aninhamento | — | wrapper Promise + `async/await` (`util.promisify`) |

- **Sinais objetivos (grep)**: `utcnow`, `\.query\.get\(`, `before_first_request`, `new Buffer\(`, `url\.parse\(`, `createCipher\(`, `req\.param\(`.
- **Por que importa**: quebra em upgrades futuros; warnings poluem logs; APIs legadas geralmente têm semântica pior (ex.: `utcnow` retorna datetime naive ambíguo).
- **Correção**: Playbook **P-11**. Se nenhuma for encontrada, o relatório deve dizer explicitamente.

### AP-15 — Logging inadequado (`print`/`console.log`) e efeitos simulados por print
- **Sinais objetivos**: `print(` / `console.log(` em código de aplicação; "ENVIANDO EMAIL" via print; logs com dados pessoais.
- **Por que importa**: sem níveis, sem destino configurável, ruído em produção; dados pessoais em log.
- **Correção**: Playbook **P-13**.

### AP-16 — Configuração insegura de middleware / CORS aberto
- **Sinais**: `CORS(app)` sem `origins`; `app.use(cors())` sem opções; ausência de limite de payload; ausência de error handler global.
- **Por que importa**: qualquer origem chama a API com credenciais do usuário.
- **Correção**: Playbook **P-01** (origens via config) + **P-08**.

---

## LOW

### AP-17 — Magic numbers / strings
- **Sinais**: literais de regra de negócio no meio do código (`0.1`, `10000`, `5000`, listas de status `['pending', 'done', ...]` repetidas, `len(password) < 4`, `startsWith("4")`, `1 <= p <= 5`).
- **Correção**: Playbook **P-12**.

### AP-18 — Nomes pouco descritivos
- **Sinais**: variáveis de 1–3 letras com significado de negócio (`u`, `e`, `p`, `cid`, `cc`), campos de API abreviados internamente (`usr`, `eml`, `pwd`), nomes enganosos (`badCrypto`, `AppManager`, `cursor2`, `cursor3`), shadowing de builtins (`id`, `type`).
- **Correção**: Playbook **P-12** (renomear internamente mantendo o contrato externo).

### AP-19 — Imports e código mortos
- **Sinais**: `import os, sys, json` não usados; funções utilitárias nunca chamadas (`process_task_data`, `generate_id`); variáveis exportadas não usadas (`totalRevenue`); constantes definidas e ignoradas (`VALID_STATUSES` declarado mas listas literais usadas).
- **Correção**: remoção (P-12).

### AP-20 — Condicionais verbosas / aninhamento desnecessário
- **Sinais**: `if cond: return True else: return False`; `if a: if b: if c:` em 3+ níveis para uma condição booleana; contadores manuais (`x = x + 1` em loop para contar).
- **Correção**: Playbook **P-12** (expressões booleanas diretas, guard clauses, métodos de domínio como `Task.is_overdue()`).

---

## Checklist de varredura (execute todos)

```bash
# AP-01 segredos
grep -rnEi "(secret|passw|pass|pwd|api[_-]?key|token)\w*\s*[:=]\s*['\"][^'\"]+['\"]|pk_live|sk_live" <src>
# AP-02 SQL concatenado
grep -rnE "execute\(.*(\+|f\"|f')|(SELECT|INSERT|UPDATE|DELETE).*['\"]\s*\+" <src>
# AP-04 hash fraco / senha exposta
grep -rnEi "md5|sha1|base64|'password':|\"senha\":|senha\"\]" <src>
# AP-05 debug / admin
grep -rnE "debug\s*=\s*True|/admin|execute\(query\)" <src>
# AP-05 rotas que alteram/apagam contas: cada ocorrência precisa de checagem dono-ou-admin
grep -rnE "(put|patch|delete)\(['\"]/users?/|methods=\[['\"](PUT|PATCH|DELETE)" <src>
# AP-13 except genérico
grep -rnE "except\s*:|except Exception|catch\s*\(\w*\)\s*\{\s*\}" <src>
# AP-14 deprecated
grep -rnE "utcnow|\.query\.get\(|before_first_request|new Buffer\(|url\.parse\(|req\.param\(" <src>
# AP-15 prints
grep -rnE "^\s*print\(|console\.log\(" <src>
```
