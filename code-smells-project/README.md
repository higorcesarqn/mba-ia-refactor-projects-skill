# code-smells-project

API de E-commerce em Python/Flask — refatorada para MVC pela skill `refactor-arch` (relatório em `../reports/audit-project-1.md`).

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env   # opcional: exporte as variáveis no shell
export SECRET_KEY=... ADMIN_TOKEN=...   # ADMIN_TOKEN habilita /admin/*
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (configurável por `HOST`/`PORT`). O banco SQLite (`loja.db`) é criado automaticamente no primeiro boot, com produtos e usuários de exemplo (senhas armazenadas com hash).

> Se você tem um `loja.db` gerado pela versão antiga (senhas em texto puro), apague-o antes do primeiro boot.

## Estrutura

```
app.py                      # entry point
src/
├── app.py                  # composition root (create_app)
├── config/settings.py      # configuração via variáveis de ambiente
├── errors.py               # erros de domínio
├── database/               # conexão por requisição + schema/seed
├── models/                 # acesso a dados (SQL parametrizado)
├── controllers/            # regras de negócio e fluxo
├── views/                  # Blueprints (rotas HTTP)
├── services/               # notificações
└── middlewares/            # error handler central + auth admin
```

Endpoints administrativos exigem o header `X-Admin-Token: <ADMIN_TOKEN>`.
