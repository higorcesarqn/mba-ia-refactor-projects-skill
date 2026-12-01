# Playbook de Refatoração (Fase 3)

Cada padrão: **quando aplicar** (anti-patterns do catálogo), **passos** e **antes/depois** em Python e/ou Node. Adapte nomes ao projeto; mantenha o contrato HTTP.

| ID | Padrão | Corrige |
|---|---|---|
| P-01 | Extrair configuração para env | AP-01, AP-16 |
| P-02 | Queries parametrizadas | AP-02 |
| P-03 | Decompor God Class em Model/Controller/View | AP-03 |
| P-04 | Hash de senha seguro | AP-04 |
| P-05 | Serialização sem dados sensíveis | AP-04 |
| P-06 | Mover regra de negócio da rota para o controller | AP-06 |
| P-07 | Composition root + injeção de dependência | AP-07, AP-08 |
| P-08 | Erros de domínio + error handler central + validação única | AP-12, AP-13 |
| P-09 | Eliminar N+1 e agregações ineficientes | AP-11 |
| P-10 | Callbacks → async/await + transações + cascata | AP-09, AP-10 |
| P-11 | Substituir APIs deprecated | AP-14 |
| P-12 | Constantes, nomes claros, código morto, condicionais | AP-17..AP-20 |
| P-13 | Logger estruturado no lugar de print | AP-15 |
| P-14 | Proteger/remover endpoints perigosos e debug | AP-05 |

---

## P-01 — Extrair configuração para variáveis de ambiente

**Passos**: (1) criar `config/settings.py` ou `config/index.js`; (2) cada valor literal sensível vira `os.environ.get`/`process.env`; (3) segredos sem default real — gerar efêmero em dev com aviso; (4) criar `.env.example`; (5) remover segredos de respostas.

```python
# ANTES — app.py
app.config["SECRET_KEY"] = "minha-chave-super-secreta-123"
app.config["DEBUG"] = True
CORS(app)
```

```python
# DEPOIS — src/config/settings.py
import os, secrets, logging

class Settings:
    SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
    DEBUG = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    DATABASE_PATH = os.environ.get("DATABASE_PATH", "loja.db")
    CORS_ORIGINS = [o for o in os.environ.get("CORS_ORIGINS", "http://localhost:3000").split(",") if o]
    if not os.environ.get("SECRET_KEY"):
        logging.getLogger(__name__).warning("SECRET_KEY não definida; usando chave efêmera")

# DEPOIS — src/app.py
app.config.from_object(Settings)
CORS(app, origins=Settings.CORS_ORIGINS)
```

```js
// ANTES — utils.js
const config = { dbPass: "senha_super_secreta_prod_123", paymentGatewayKey: "pk_live_1234567890abcdef", port: 3000 };

// DEPOIS — src/config/index.js
module.exports = Object.freeze({
  port: Number(process.env.PORT) || 3000,
  dbPath: process.env.DB_PATH || ':memory:',
  paymentGatewayKey: process.env.PAYMENT_GATEWAY_KEY || '',
});
```

---

## P-02 — Queries parametrizadas

**Passos**: localizar todo SQL concatenado (grep do AP-02) e trocar por placeholders do driver (`?` no sqlite3, `%s` no psycopg2, `$1` no pg). Filtros dinâmicos: monte a lista de cláusulas **e** a lista de parâmetros em paralelo.

```python
# ANTES
cursor.execute("SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'")

query = "SELECT * FROM produtos WHERE 1=1"
if termo:
    query += " AND (nome LIKE '%" + termo + "%')"
```

```python
# DEPOIS
cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email,))

clauses, params = ["1=1"], []
if termo:
    clauses.append("(nome LIKE ? OR descricao LIKE ?)")
    params += [f"%{termo}%", f"%{termo}%"]
cursor.execute(f"SELECT * FROM produtos WHERE {' AND '.join(clauses)}", params)
```

> As cláusulas são literais controlados pelo código; somente valores vão em `params`.

---

## P-03 — Decompor God Class / God File em camadas

**Passos**: (1) listar funções do arquivo e classificá-las (rota, regra, dados); (2) criar um model por entidade com as funções de dados; (3) criar um controller por recurso com o fluxo; (4) criar blueprint/router por recurso; (5) apagar o arquivo original quando vazio.

```python
# ANTES — controllers.py (rota + validação + print + acesso a models global)
def criar_produto():
    try:
        dados = request.get_json()
        if "nome" not in dados: return jsonify({"erro": "Nome é obrigatório"}), 400
        ...
        id = models.criar_produto(nome, descricao, preco, estoque, categoria)
        print("Produto criado com ID: " + str(id))
        return jsonify({"dados": {"id": id}, "sucesso": True}), 201
    except Exception as e:
        return jsonify({"erro": str(e)}), 500
```

```python
# DEPOIS — src/views/produto_routes.py (View)
@bp.post("/produtos")
def criar_produto():
    produto_id = produto_controller.criar(request.get_json(silent=True))
    return jsonify({"dados": {"id": produto_id}, "sucesso": True, "mensagem": "Produto criado"}), 201

# DEPOIS — src/controllers/produto_controller.py (Controller)
def criar(dados):
    produto = validar_produto(dados)          # lança ValidationError
    return produto_model.inserir(**produto)

# DEPOIS — src/models/produto_model.py (Model)
def inserir(nome, descricao, preco, estoque, categoria):
    cur = get_db().execute(
        "INSERT INTO produtos (nome, descricao, preco, estoque, categoria) VALUES (?, ?, ?, ?, ?)",
        (nome, descricao, preco, estoque, categoria))
    get_db().commit()
    return cur.lastrowid
```

```js
// ANTES — AppManager.js: classe cria banco, faz seed e registra todas as rotas
class AppManager { initDb() {...} setupRoutes(app) { app.post('/api/checkout', ...) ... } }

// DEPOIS
// src/database/schema.js       → initSchema(db), seed(db)
// src/models/courseModel.js    → findActiveById(id)
// src/controllers/checkoutController.js → checkout(input)
// src/routes/checkoutRoutes.js → router.post('/checkout', asyncHandler(...))
// src/app.js                   → createApp() compõe tudo
```

---

## P-04 — Hash de senha seguro

**Passos**: usar a primitiva do framework/runtime (sem dependência nova): `werkzeug.security` (Flask) ou `crypto.scrypt` (Node). Comparação em tempo constante. Re-hash no seed para manter as credenciais de exemplo funcionando.

```python
# ANTES
self.password = hashlib.md5(pwd.encode()).hexdigest()
return self.password == hashlib.md5(pwd.encode()).hexdigest()

# DEPOIS
from werkzeug.security import generate_password_hash, check_password_hash
self.password = generate_password_hash(pwd)
return check_password_hash(self.password, pwd)
```

```js
// ANTES
function badCrypto(pwd) { let hash = ""; for (let i = 0; i < 10000; i++) hash += Buffer.from(pwd).toString('base64').substring(0, 2); return hash.substring(0, 10); }

// DEPOIS — src/services/passwordHasher.js
const crypto = require('node:crypto');
function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  const hash = crypto.scryptSync(password, salt, 64).toString('hex');
  return `${salt}:${hash}`;
}
function verifyPassword(password, stored) {
  const [salt, hash] = stored.split(':');
  const candidate = crypto.scryptSync(password, salt, 64);
  return crypto.timingSafeEqual(candidate, Buffer.from(hash, 'hex'));
}
```

---

## P-05 — Serialização sem dados sensíveis

**Passos**: serializar por lista explícita de campos públicos; nunca `SELECT *` direto para a resposta; remover segredos de `/health`; nunca logar cartão/senha (mascarar).

```python
# ANTES
def to_dict(self):
    return {'id': self.id, 'email': self.email, 'password': self.password, ...}

# DEPOIS
PUBLIC_FIELDS = ("id", "name", "email", "role", "active")
def to_dict(self):
    data = {f: getattr(self, f) for f in PUBLIC_FIELDS}
    data["created_at"] = str(self.created_at)
    return data
```

```js
// ANTES
console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`);
// DEPOIS
logger.info(`Processando pagamento com cartão final ${cardNumber.slice(-4)}`);
```

---

## P-06 — Mover regra de negócio da rota para o controller

**Passos**: tudo que não for "ler requisição / escrever resposta" sai da rota. Controller recebe dados primitivos e devolve dados de domínio.

```python
# ANTES — routes/task_routes.py
@task_bp.route('/tasks', methods=['POST'])
def create_task():
    data = request.get_json()
    if not data: return jsonify({'error': 'Dados inválidos'}), 400
    title = data.get('title')
    if len(title) < 3: return jsonify({'error': 'Título muito curto'}), 400
    ...
    user = User.query.get(user_id)
    task = Task(); task.title = title; ...
    db.session.add(task); db.session.commit()
    return jsonify(task.to_dict()), 201

# DEPOIS — routes/task_routes.py
@task_bp.post('/tasks')
def create_task():
    task = task_controller.create_task(request.get_json(silent=True))
    return jsonify(task.to_dict()), 201

# DEPOIS — controllers/task_controller.py
def create_task(data):
    fields = validate_task_payload(require_json(data), creating=True)
    _ensure_references_exist(fields)
    task = Task(**fields)
    db.session.add(task)
    db.session.commit()
    return task
```

---

## P-07 — Composition root + injeção de dependência (fim do estado global)

**Passos**: (1) criar `create_app()`/`createApp()`; (2) instanciar dependências uma vez e passá-las aos controllers; (3) conexão por requisição (Flask `g`) ou instância injetada (Node); (4) remover `global`, caches de módulo e singletons mutáveis.

```python
# ANTES — database.py
db_connection = None
def get_db():
    global db_connection
    if db_connection is None:
        db_connection = sqlite3.connect("loja.db", check_same_thread=False)
    return db_connection

# DEPOIS — src/database/connection.py
from flask import g, current_app
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DATABASE_PATH"])
        g.db.row_factory = sqlite3.Row
    return g.db

def close_db(_exc=None):
    db = g.pop("db", None)
    if db is not None:
        db.close()

# src/app.py
def create_app(settings=Settings):
    app = Flask(__name__)
    app.config.from_object(settings)
    app.teardown_appcontext(close_db)
    ...
    return app
```

```js
// ANTES
const manager = new AppManager(); manager.initDb(); manager.setupRoutes(app);
let globalCache = {};

// DEPOIS — src/app.js
async function createApp(config) {
  const db = await openDatabase(config.dbPath);
  await initSchema(db);
  const models = createModels(db);
  const cache = new CacheService();
  const payments = new PaymentService(config);
  const checkoutController = new CheckoutController({ ...models, db, cache, payments });
  const app = express();
  app.use(express.json());
  app.use('/api', buildRoutes({ checkoutController, ... }));
  app.use(errorHandler);
  return app;
}
```

---

## P-08 — Erros de domínio + error handler central + validação única

**Passos**: (1) criar hierarquia `AppError(status, message)`; (2) controllers lançam; (3) registrar um único handler; (4) remover `try/except` genérico dos handlers; (5) validar entrada em uma função por recurso, reaproveitada em create/update.

```python
# ANTES (repetido em ~20 funções)
except Exception as e:
    return jsonify({"erro": str(e)}), 500

# DEPOIS — src/errors.py
class AppError(Exception):
    status_code = 400
    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        if status_code: self.status_code = status_code
class ValidationError(AppError): status_code = 400
class NotFoundError(AppError):   status_code = 404

# DEPOIS — src/middlewares/error_handler.py
def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({"erro": err.message, "sucesso": False}), err.status_code

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        if isinstance(err, HTTPException):
            return jsonify({"erro": err.description, "sucesso": False}), err.code
        app.logger.exception("Erro inesperado")
        return jsonify({"erro": "Erro interno do servidor", "sucesso": False}), 500
```

```js
// DEPOIS — src/middlewares/errorHandler.js
function errorHandler(err, req, res, _next) {
  if (err instanceof AppError) return res.status(err.statusCode).json({ error: err.message });
  console.error(err);
  return res.status(500).json({ error: 'Erro interno do servidor' });
}
// src/middlewares/asyncHandler.js
const asyncHandler = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);
```

---

## P-09 — Eliminar N+1 e agregações ineficientes

**Passos**: substituir queries em loop por JOIN / `IN (...)` / eager loading; substituir várias `COUNT` por `GROUP BY` ou `SUM(CASE ...)`.

```python
# ANTES — 1 + N + N×M queries
for row in pedidos:
    cursor2.execute("SELECT * FROM itens_pedido WHERE pedido_id = " + str(row["id"]))
    for item in cursor2.fetchall():
        cursor3.execute("SELECT nome FROM produtos WHERE id = " + str(item["produto_id"]))

# DEPOIS — 2 queries
pedidos = db.execute("SELECT * FROM pedidos").fetchall()
ids = [p["id"] for p in pedidos]
itens = db.execute(f"""
    SELECT i.pedido_id, i.produto_id, i.quantidade, i.preco_unitario,
           COALESCE(p.nome, 'Desconhecido') AS produto_nome
      FROM itens_pedido i LEFT JOIN produtos p ON p.id = i.produto_id
     WHERE i.pedido_id IN ({','.join('?' * len(ids))})""", ids).fetchall()
```

```python
# ANTES — ORM lazy load em loop
for t in Task.query.all():
    user = User.query.get(t.user_id)

# DEPOIS — eager loading
tasks = db.session.execute(
    db.select(Task).options(joinedload(Task.user), joinedload(Task.category))
).scalars().all()

# ANTES — 4 COUNTs
pending = Task.query.filter_by(status='pending').count(); done = ...
# DEPOIS — 1 GROUP BY
rows = db.session.execute(db.select(Task.status, func.count()).group_by(Task.status)).all()
counts = {status: total for status, total in rows}
```

```js
// ANTES — db.get dentro de forEach (N×M callbacks)
// DEPOIS — uma query com JOIN
SELECT c.id, c.title, u.name AS student, p.amount, p.status
  FROM courses c
  LEFT JOIN enrollments e ON e.course_id = c.id
  LEFT JOIN users u       ON u.id = e.user_id
  LEFT JOIN payments p    ON p.enrollment_id = e.id
 ORDER BY c.id, e.id;
```

---

## P-10 — Callbacks → async/await, transações e exclusão em cascata

**Passos**: (1) wrapper Promise sobre o driver; (2) fluxo linear com `await`; (3) operações multi-escrita em `BEGIN ... COMMIT` com `ROLLBACK` no erro; (4) deletes que apagam/nulificam dependentes na mesma transação.

```js
// ANTES — 5 níveis de callback, sem transação
this.db.run("INSERT INTO enrollments ...", [userId, cid], function (err) {
  self.db.run("INSERT INTO payments ...", [this.lastID, ...], function (err) {
    self.db.run("INSERT INTO audit_logs ...", [...], (err) => { res.json(...) });
  });
});

// DEPOIS — src/database/connection.js
async transaction(work) {
  await this.run('BEGIN');
  try { const result = await work(); await this.run('COMMIT'); return result; }
  catch (err) { await this.run('ROLLBACK'); throw err; }
}

// DEPOIS — controller
const enrollmentId = await this.db.transaction(async () => {
  const id = await this.enrollments.create(userId, course.id);
  await this.payments.create(id, course.price, PAYMENT_STATUS.PAID);
  await this.auditLogs.record(`Checkout curso ${course.id} por ${userId}`);
  return id;
});
```

```python
# Python/sqlite3 — transação com context manager
with db:                         # commit no sucesso, rollback na exceção
    db.execute("INSERT INTO pedidos ...", (...))
    db.executemany("INSERT INTO itens_pedido ...", itens)

# Exclusão sem órfãos
with db:
    db.execute("DELETE FROM payments WHERE enrollment_id IN (SELECT id FROM enrollments WHERE user_id = ?)", (uid,))
    db.execute("DELETE FROM enrollments WHERE user_id = ?", (uid,))
    db.execute("DELETE FROM users WHERE id = ?", (uid,))
```

---

## P-11 — Substituir APIs deprecated

Consulte a tabela do AP-14. Exemplos:

```python
# ANTES
from datetime import datetime
created_at = db.Column(db.DateTime, default=datetime.utcnow)
task = Task.query.get(task_id)

# DEPOIS
from datetime import datetime, timezone
def utcnow():
    """UTC naive — compatível com colunas DateTime sem timezone do SQLite."""
    return datetime.now(timezone.utc).replace(tzinfo=None)
created_at = db.Column(db.DateTime, default=utcnow)
task = db.session.get(Task, task_id)
```

```js
// ANTES
const buf = new Buffer(pwd);
// DEPOIS
const buf = Buffer.from(pwd);
```

---

## P-12 — Constantes, nomes claros, código morto e condicionais

```python
# ANTES
if faturamento > 10000: desconto = faturamento * 0.1
elif faturamento > 5000: desconto = faturamento * 0.05
if novo_status not in ["pendente", "aprovado", "enviado", "entregue", "cancelado"]: ...
def is_admin(self):
    if self.role == 'admin': return True
    else: return False

# DEPOIS
DESCONTO_POR_FAIXA = ((10000, 0.10), (5000, 0.05), (1000, 0.02))
STATUS_PEDIDO = ("pendente", "aprovado", "enviado", "entregue", "cancelado")

def calcular_desconto(faturamento):
    return next((faturamento * taxa for limite, taxa in DESCONTO_POR_FAIXA if faturamento > limite), 0)

def is_admin(self):
    return self.role == ROLE_ADMIN
```

```js
// ANTES
let u = req.body.usr; let e = req.body.eml; let cc = req.body.card;
let status = cc.startsWith("4") ? "PAID" : "DENIED";
// DEPOIS — contrato externo (usr/eml/card) mantido; nomes internos claros
const { usr: name, eml: email, pwd: password, c_id: courseId, card: cardNumber } = req.body;
const APPROVED_CARD_PREFIX = '4';
```

Remova imports não usados (`import os, sys, json`), funções nunca chamadas e exports mortos.

---

## P-13 — Logger no lugar de print

```python
# ANTES
print("ENVIANDO EMAIL: Pedido " + str(pedido_id) + " criado para usuario " + str(usuario_id))

# DEPOIS — src/services/notification_service.py
logger = logging.getLogger(__name__)
class NotificationService:
    def pedido_criado(self, pedido_id, usuario_id):
        logger.info("Notificação de pedido criado: pedido=%s usuario=%s", pedido_id, usuario_id)
```

Configure o logging uma vez no composition root (`logging.basicConfig(level=...)`).

---

## P-14 — Proteger/remover endpoints perigosos, debug e controle de acesso por recurso

**Passos**:
1. `debug` vem de config (default `False`).
2. Endpoints administrativos exigem token de admin vindo do ambiente (sem token configurado → endpoint desabilitado, 403).
3. Execução de SQL arbitrário: remover ou restringir a leitura (`SELECT` único, conexão `query_only`).
4. **Autenticação de usuário**: se o projeto já tem login, ele passa a emitir um **token assinado e com expiração** (`itsdangerous` / `crypto.createHmac` / JWT se a lib já existir), enviado em `Authorization: Bearer <token>`. Um token inválido ou expirado → 401.
5. **Autorização do recurso inteiro**: toda rota que altera ou apaga uma conta (`PUT`/`PATCH`/`DELETE /users/<id>`, troca de senha/e-mail) só é permitida ao **próprio dono** (`requester.user_id == <id>`) ou a um **admin** (token de admin do ambiente ou usuário autenticado com papel admin). Anônimo → 401; outro usuário → 403. **Não** proteja só um campo e deixe o resto aberto (veja a armadilha no AP-05).
6. **Regras por campo**, depois do passo 5: campos de privilégio (`role`, `active`) só podem ser alterados por admin, inclusive quando o dono edita a própria conta.

A decisão "quem pode" é regra de negócio: fica no **controller** (que recebe um `Requester`). O middleware só **extrai** as credenciais da requisição.

```python
# ANTES
@app.route("/admin/query", methods=["POST"])
def executar_query():
    cursor.execute(request.get_json()["sql"])
app.run(host="0.0.0.0", port=5000, debug=True)

# DEPOIS — src/middlewares/auth.py
def require_admin(view):
    @wraps(view)
    def wrapper(*args, **kwargs):
        expected = current_app.config.get("ADMIN_TOKEN")
        provided = request.headers.get("X-Admin-Token", "")
        if not expected or not hmac.compare_digest(provided, expected):
            raise ForbiddenError("Acesso administrativo negado")
        return view(*args, **kwargs)
    return wrapper

# app.py
app.run(host=settings.HOST, port=settings.PORT, debug=settings.DEBUG)
```

**Autorização por recurso (passos 4–6):**

```python
# ANTES: qualquer anônimo troca a senha de qualquer conta (inclusive admin) e faz login como ela
@user_bp.route("/users/<int:user_id>", methods=["PUT"])
def update_user(user_id):
    user = User.query.get(user_id)
    data = request.get_json()
    if "password" in data:
        user.set_password(data["password"])
    if "role" in data:
        user.role = data["role"]
    db.session.commit()

# ERRADO (proteção parcial): só o campo role exige admin; senha/e-mail continuam abertos
if "role" in data and not is_admin_request():
    raise ForbiddenError(...)

# DEPOIS: middlewares/auth.py só extrai as credenciais
def bearer_token():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token if scheme.lower() == "bearer" and token else None

# controllers/user_controller.py: a regra fica no controller
@dataclass(frozen=True)
class Requester:
    user_id: Optional[int] = None
    is_admin: bool = False

def _authorize_account_change(self, requester, target_id):
    if requester.user_id is None and not requester.is_admin:
        raise UnauthorizedError("Autenticação necessária")
    if not requester.is_admin and requester.user_id != target_id:
        raise ForbiddenError("Sem permissão para alterar este usuário")

def update_user(self, user_id, data, requester):
    self._authorize_account_change(requester, user_id)   # recurso inteiro primeiro
    user = self.get_user(user_id)
    if "role" in data or "active" in data:                 # depois, regras por campo
        if not requester.is_admin:
            raise ForbiddenError("Apenas administradores podem alterar papel ou status")
    ...

# routes/user_routes.py: a rota monta o requester e delega
@user_bp.put("/users/<int:user_id>")
def update_user(user_id):
    requester = user_controller.resolve_requester(bearer_token(), has_admin_token())
    return jsonify(user_controller.update_user(user_id, request.get_json(silent=True), requester).to_dict())
```

```javascript
// Express: o mesmo padrão como middleware de rota
const requireOwnerOrAdmin = (req, res, next) => {
  const requester = req.requester; // preenchido por um middleware authenticate() a partir do Bearer token
  if (!requester) return next(new UnauthorizedError('Autenticação necessária'));
  if (!requester.isAdmin && requester.userId !== Number(req.params.id)) {
    return next(new ForbiddenError('Sem permissão para alterar este usuário'));
  }
  next();
};
router.put('/users/:id', authenticate, requireOwnerOrAdmin, asyncHandler(userController.update));
```

**Validação obrigatória** (Fase 3.4): para cada rota protegida pelos passos 4–6, teste anônimo → 401, outro usuário → 403, dono → 2xx, admin → 2xx, e repita o ataque concreto (ex.: anônimo trocando a senha do admin do seed e tentando logar com a senha nova → deve falhar).
