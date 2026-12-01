# task-manager-api

API de Task Manager em Python/Flask — refatorada para MVC pela skill `refactor-arch` (relatório em `../reports/audit-project-3.md`). As camadas que já existiam (`models/`, `routes/`, `services/`, `utils/`) foram mantidas e corrigidas; foram adicionadas `config/`, `controllers/`, `middlewares/` e `errors.py`.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env    # defina SECRET_KEY (e ADMIN_TOKEN para atribuir papéis admin/manager)
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (configurável por `HOST`/`PORT`). O `seed.py` popula o banco SQLite (`instance/tasks.db`) com usuários, categorias e tasks de exemplo — **rode-o antes do primeiro boot**.

## Estrutura

```
app.py              # composition root (create_app) + entry point
config/settings.py  # configuração via env/.env
database.py         # instância SQLAlchemy
models/             # entidades + regras intrínsecas (is_overdue, hash de senha, serialização segura)
controllers/        # task, user, report, category — validação e fluxo
routes/             # Blueprints finos (views)
services/           # notificações (SMTP configurável) e tokens de login (assinados, com expiração)
middlewares/        # error handler central + extração de credenciais (Bearer, X-Admin-Token)
utils/              # helpers genéricos (tempo, validadores)
errors.py           # erros de domínio
```

## Autenticação e permissões

- `POST /login` devolve um `token` assinado que expira em `TOKEN_MAX_AGE_SECONDS` (padrão 8 h). Envie-o como `Authorization: Bearer <token>`.
- `PUT /users/<id>` e `DELETE /users/<id>`: só o próprio usuário ou um admin. Anônimo → 401, outro usuário → 403.
- Admin = usuário com papel `admin` (ex.: `joao@email.com` no seed) ou o header `X-Admin-Token: <ADMIN_TOKEN>`.
- Atribuir papel `admin`/`manager` e alterar `active` exigem admin.
