# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express — refatorada para MVC pela skill `refactor-arch` (relatório em `../reports/audit-project-2.md`).

## Como rodar

Requer Node.js 18–24 (o `sqlite3` 5.x não tem binário pré-compilado para Node 25+; recomendado Node 22 LTS).

```bash
npm install
cp .env.example .env            # preencha ADMIN_TOKEN para usar as rotas administrativas
node --env-file=.env src/server.js   # ou: npm start (variáveis exportadas no shell)
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e carrega seeds no boot. Exemplos em `api.http`.

Rotas administrativas (`GET /api/admin/financial-report`, `DELETE /api/users/:id`) exigem o header `X-Admin-Token`.

## Estrutura

```
src/
├── server.js        # entry point
├── app.js           # composition root (createApp)
├── config/          # configuração via env
├── database/        # wrapper Promise do sqlite3 + schema/seed
├── models/          # acesso a dados por tabela
├── controllers/     # checkout, relatório financeiro, usuários
├── routes/          # Express Routers (views)
├── services/        # pagamento, hash de senha, cache, logger
├── middlewares/     # errorHandler, asyncHandler, requireAdmin
└── errors/          # AppError e derivados
```
