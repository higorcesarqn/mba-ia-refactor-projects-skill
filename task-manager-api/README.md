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
services/           # notificações (SMTP configurável)
middlewares/        # error handler central + verificação de admin
utils/              # helpers genéricos (tempo, validadores)
errors.py           # erros de domínio
```
