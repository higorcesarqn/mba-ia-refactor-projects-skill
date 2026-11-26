# Análise de Projeto — Heurísticas (Fase 1)

Objetivo: identificar a stack e mapear a arquitetura atual **a partir de evidências no código**, nunca por suposição. Toda afirmação do resumo da Fase 1 deve ter um arquivo de origem.

## 1. Detecção de linguagem

| Evidência | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`, arquivos `*.py` | Python |
| `package.json` + `*.js`/`*.mjs`/`*.cjs` | JavaScript (Node.js) |
| `package.json` + `tsconfig.json` / `*.ts` | TypeScript (Node.js) |
| `go.mod` | Go |
| `pom.xml`, `build.gradle` | Java/Kotlin |
| `Gemfile` | Ruby |
| `composer.json` | PHP |
| `*.csproj`, `*.sln` | C#/.NET |

Versão do runtime: procure `python_requires`, `.python-version`, `engines.node` no `package.json`, `.nvmrc`, `Dockerfile` (`FROM python:3.x`). Se não houver, reporte a versão instalada no ambiente e marque como "(ambiente)".

## 2. Detecção de framework

| Sinal no manifesto | Sinal no código | Framework |
|---|---|---|
| `flask` | `Flask(__name__)`, `@app.route`, `Blueprint` | Flask |
| `fastapi` | `FastAPI()`, `@app.get` | FastAPI |
| `django` | `settings.py`, `urls.py`, `INSTALLED_APPS` | Django |
| `express` | `express()`, `app.get(`, `express.Router()` | Express |
| `@nestjs/core` | `@Controller()`, `@Module()` | NestJS |
| `fastify` | `fastify()` | Fastify |
| `koa` | `new Koa()` | Koa |

Use a **versão exata do manifesto** (ex.: `flask==3.1.1`, `"express": "^4.18.2"` → "Express 4.x (^4.18.2)").

## 3. Detecção de banco de dados

| Sinal | Banco / acesso |
|---|---|
| `import sqlite3`, `sqlite3.connect(` | SQLite via driver cru (SQL manual) |
| `flask_sqlalchemy`, `db.Model`, `SQLAlchemy()` | ORM SQLAlchemy (banco pela `SQLALCHEMY_DATABASE_URI`) |
| `require('sqlite3')`, `new sqlite3.Database(` | SQLite via driver Node (callbacks) |
| `':memory:'` | Banco em memória (dados perdidos a cada boot) |
| `pg`, `psycopg2`, `mysql2`, `pymysql`, `mongoose`, `prisma` | Postgres / MySQL / MongoDB / Prisma |

Tabelas/entidades: extraia de `CREATE TABLE <nome>`, `__tablename__ = '<nome>'`, `class X(db.Model)`, schemas do ORM.

## 4. Inferência de domínio

1. Liste nomes de tabelas/entidades e prefixos de rota.
2. Agrupe em um domínio de negócio. Exemplos:
   - `produtos`, `pedidos`, `itens_pedido`, `usuarios` → **E-commerce**
   - `courses`, `enrollments`, `payments`, `checkout` → **LMS / plataforma de cursos com checkout**
   - `tasks`, `categories`, `users`, `reports` → **Task Manager**
3. Escreva uma linha: `<Domínio> (<entidades principais>)`.

## 5. Mapeamento de arquitetura atual

Classifique com base na distribuição de responsabilidades:

| Padrão observado | Classificação |
|---|---|
| Rotas, SQL e regra de negócio no mesmo arquivo/classe | **Monolito sem camadas** (God Class/God File) |
| Arquivos nomeados `models`/`controllers`, mas controllers fazem SQL ou models fazem validação HTTP | **Camadas nominais** (separação só no nome) |
| Pastas `models/`, `routes/`, `services/` mas rotas contêm regra de negócio e queries | **Camadas parciais** |
| Rotas finas → controllers → models, config isolada, error handler central | **MVC** |

Para cada arquivo, anote em uma frase quais responsabilidades ele carrega (roteamento, acesso a dados, regra de negócio, validação, serialização, configuração, integração externa). Arquivo com 3+ responsabilidades é candidato a God Class.

## 6. Entry point

- Python: arquivo com `if __name__ == "__main__":` + `app.run(`; ou `wsgi.py`/`create_app()`.
- Node: `main` e `scripts.start` do `package.json`; arquivo com `app.listen(`.
- Anote porta e host (`app.run(port=...)`, `app.listen(config.port)`).
- Anote pré-requisitos de boot (ex.: `python seed.py` antes de subir).

## 7. Inventário de endpoints (contrato a preservar)

Procure todas as formas de registro de rota:

- Flask: `@app.route(`, `@<bp>.route(`, `app.add_url_rule(`, `methods=[...]` (sem `methods` = GET).
- Express: `app.<verbo>(`, `router.<verbo>(`, `app.use('<prefixo>', router)`.
- Concatene prefixos de blueprint/router com a rota.

Formato: `| GET | /produtos/<int:id> | controllers.py:14 buscar_produto |`.

## 8. Comandos úteis

```bash
# Arquivos-fonte (ajuste extensões)
find . -type f \( -name "*.py" -o -name "*.js" -o -name "*.ts" \) \
  -not -path "*/node_modules/*" -not -path "*/.venv/*" -not -path "*/venv/*" \
  -not -path "*/__pycache__/*" -not -path "*/.claude/*" | sort

# Linhas de código
... | xargs wc -l

# Rotas
grep -rnE "@(app|[a-z_]+_bp|bp)\.route|add_url_rule|(app|router)\.(get|post|put|patch|delete)\(" --include=*.py --include=*.js .

# Tabelas
grep -rnE "CREATE TABLE|__tablename__" .
```
