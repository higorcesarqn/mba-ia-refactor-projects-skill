# Guidelines de Arquitetura — MVC Alvo (Fase 3)

Para APIs HTTP (sem templates HTML), adotamos o MVC assim:

```
Requisição HTTP
     │
     ▼
[ View / Route ]  ── extrai dados da requisição, chama o controller, serializa a resposta
     │
     ▼
[ Controller ]    ── concentra o fluxo do caso de uso: valida, aplica regra de negócio,
     │               orquestra models e services, lança erros de domínio
     ▼
[ Model ]         ── abstrai os dados: entidades + acesso ao banco (queries/ORM)
     │
     ▼
  Banco de dados

[ Config ]      → única fonte de configuração (env vars)
[ Services ]    → integrações externas (e-mail, pagamento, cache), injetadas
[ Middlewares ] → error handler central, autenticação admin
[ App / Composition root ] → monta tudo e registra rotas
```

## Responsabilidades por camada

### Config (`config/`)
- **Faz**: lê variáveis de ambiente, define defaults seguros para desenvolvimento, expõe um objeto/classe de settings.
- **Não faz**: conter segredos reais. Segredos sem valor no ambiente → gerar valor efêmero (dev) com aviso no log, ou desabilitar a funcionalidade que depende dele.
- Acompanha um `.env.example`.

### Models (`models/`)
- **Faz**: representar entidades e encapsular **todo** acesso a dados (SQL parametrizado ou ORM); comportamentos intrínsecos da entidade (`is_overdue()`, `set_password()`, `to_dict()` sem campos sensíveis); queries otimizadas (JOIN, agregação, eager loading); transações de repositório.
- **Não faz**: ler `request`, devolver respostas HTTP, enviar e-mail, conhecer status codes.
- Um arquivo por entidade/agregado (`produto_model.py`, `userModel.js`).

### Controllers (`controllers/`)
- **Faz**: concentrar o fluxo da aplicação para cada caso de uso — validar entrada, aplicar regras de negócio (descontos, aprovação de pagamento, checagem de estoque), chamar models e services, decidir o resultado, lançar erros de domínio (`NotFoundError`, `ValidationError`).
- **Não faz**: SQL direto, acessar `request`/`res` do framework, formatar JSON de resposta, `try/except` genérico.
- Recebe dependências (models/services) por construtor ou parâmetro quando houver integrações externas.

### Views / Routes (`views/` ou `routes/`)
- **Faz**: mapear URL + método → função; extrair parâmetros (path, query, body); chamar o controller; serializar a resposta com o mesmo formato e status do contrato original.
- **Não faz**: regra de negócio, validação de domínio, acesso a banco.
- Em Flask: `Blueprint`. Em Express: `express.Router()`.
- Rota ideal tem 3–6 linhas.

### Services (`services/`) — opcional
- Integrações e efeitos colaterais: notificação (e-mail/SMS/push), gateway de pagamento, cache, hashing de senha.
- Recebem configuração por injeção; não leem env diretamente.

### Middlewares (`middlewares/`)
- **Error handler central**: converte erros de domínio em respostas HTTP (`{"erro": msg}` / `{"error": msg}` mantendo a chave usada pelo projeto original) e erros inesperados em 500 genérico **sem vazar detalhes**, logando o stack trace.
- Autenticação: extrai e verifica credenciais (token de admin, `Authorization: Bearer`). A **autorização** ("este solicitante pode alterar este recurso?", dono ou admin) é regra de negócio e fica no controller.
- Wrapper `asyncHandler` (Express 4) para encaminhar rejeições de Promise ao error handler.

### Entry point / Composition root (`app.py` / `src/app.js` + `server.js`)
- Factory (`create_app()` / `createApp()`) que: carrega config, inicializa banco, instancia models/services/controllers, registra rotas e error handler.
- Arquivo de entrada mínimo que chama a factory e sobe o servidor.
- Nenhuma lógica de negócio.

## Regras transversais

1. **Dependências apontam para dentro**: Route → Controller → Model. Nunca o contrário. Models não importam controllers; controllers não importam o framework HTTP.
2. **Sem estado global mutável**: conexão por requisição (Flask `g` + `teardown_appcontext`) ou instância única criada no composition root e injetada.
3. **Erros como exceções de domínio**: controllers lançam, o middleware traduz. Nada de `return {"erro": ...}` como valor de retorno de model.
4. **Contrato HTTP preservado**: mesmas rotas, métodos, status codes e chaves. Mudanças só para remover dados sensíveis, proteger endpoints perigosos ou corrigir respostas erradas — sempre documentadas.
5. **Uma responsabilidade por arquivo**; arquivos de rota agrupados por recurso.
6. **Nomes**: arquivos e funções nomeados pelo domínio, no idioma do projeto original (não traduza `produtos` para `products` se a API é em português).

## Layouts de referência

### Python / Flask (projeto monolítico → MVC)

```
<projeto>/
├── app.py                         # entry point: create_app() + app.run()
├── .env.example
├── requirements.txt
└── src/
    ├── __init__.py
    ├── app.py                     # composition root: create_app()
    ├── config/
    │   └── settings.py
    ├── database/
    │   ├── connection.py          # get_db() por requisição, close_db()
    │   └── schema.py              # CREATE TABLE + seed
    ├── models/
    │   └── <entidade>_model.py
    ├── controllers/
    │   └── <recurso>_controller.py
    ├── views/
    │   └── <recurso>_routes.py    # Blueprints
    ├── services/
    │   └── notification_service.py
    ├── middlewares/
    │   ├── error_handler.py
    │   └── auth.py
    └── errors.py                  # AppError, NotFoundError, ValidationError
```

### Python / Flask (projeto já em camadas parciais)

Reaproveite os pacotes existentes e acrescente o que falta, sem mover por mover:

```
<projeto>/
├── app.py              # create_app() + entry point
├── config/settings.py  # NOVO: config via env
├── database.py         # mantém a instância SQLAlchemy
├── models/             # mantém; remove dados sensíveis do to_dict, centraliza regras de entidade
├── controllers/        # NOVO: regra de negócio que estava nas rotas
├── routes/             # mantém como camada View (Blueprints finos); separa recursos misturados
├── services/           # mantém; config injetada
├── middlewares/        # NOVO: error handler
├── errors.py           # NOVO
└── utils/              # só utilitários genéricos (sem regra de negócio, sem código morto)
```

### Node.js / Express

```
<projeto>/
├── package.json             # "start": "node src/server.js"
├── .env.example
└── src/
    ├── server.js            # entry point: createApp() + listen
    ├── app.js               # composition root: createApp()
    ├── config/index.js
    ├── database/
    │   ├── connection.js    # wrapper Promise (run/get/all/transaction)
    │   └── schema.js        # tabelas + seed
    ├── models/<entidade>Model.js
    ├── controllers/<recurso>Controller.js
    ├── routes/<recurso>Routes.js + index.js
    ├── services/<integração>Service.js
    ├── middlewares/errorHandler.js, asyncHandler.js
    └── errors/AppError.js
```

## Critérios de aceite da estrutura

- [ ] Nenhum segredo literal fora de `.env.example` (que só tem placeholders).
- [ ] Nenhuma query SQL fora de `models/` (exceto schema/seed em `database/`).
- [ ] Nenhuma regra de negócio em `views/`/`routes/`.
- [ ] Nenhum acesso a `request`/`req`/`res` em `controllers/` ou `models/`.
- [ ] Um único error handler registrado; handlers sem `try/except` genérico.
- [ ] Entry point mínimo e composition root explícito.
