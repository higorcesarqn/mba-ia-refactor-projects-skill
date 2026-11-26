# Audit Report — Projeto 2 (ecommerce-api-legacy)

> Saída da execução da skill `/refactor-arch` (Fases 1 e 2) no projeto `ecommerce-api-legacy/`.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js — ambiente: 22 LTS; sem "engines" no package.json)
Framework:     Express 4.x (^4.18.2)
Dependencies:  sqlite3 ^5.1.6
Domain:        LMS / plataforma de cursos com fluxo de checkout (usuários, cursos, matrículas, pagamentos, auditoria)
Architecture:  Monolito em God Class — AppManager cria o banco, faz seed, registra todas as rotas e contém
               toda a regra de negócio em callbacks aninhados; utils.js mistura config com segredos, cache global e "crypto"
Entry point:   src/app.js (npm start → node src/app.js, porta 3000)
Source files:  3 files analyzed | ~180 lines of code
DB tables:     users, courses, enrollments, payments, audit_logs (SQLite em memória, seed no boot)
Endpoints:     3 endpoints mapeados
================================
```

| Método | Rota | Handler |
|---|---|---|
| POST | /api/checkout | src/AppManager.js:28 (callback inline) |
| GET | /api/admin/financial-report | src/AppManager.js:80 (callback inline) |
| DELETE | /api/users/:id | src/AppManager.js:131 (callback inline) |

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.18
Files:   3 analyzed | ~180 lines of code
Date:    2026-11-26
```

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 4 | LOW: 3 | Total: 16

## Findings

### F-01 [CRITICAL] Hardcoded Credentials (AP-01)
File: src/utils.js:1-7
Description: Objeto `config` com segredos de produção literais: `dbPass: "senha_super_secreta_prod_123"`, `paymentGatewayKey: "pk_live_1234567890abcdef"`, `dbUser: "admin_master"`, `smtpUser`.
Impact: Chave live do gateway de pagamento e senha do banco versionadas no Git; impossível rotacionar por ambiente.
Recommendation: `src/config/index.js` lendo `process.env`, `.env.example` sem valores reais (Playbook P-01).

### F-02 [CRITICAL] God Class (AP-03)
File: src/AppManager.js:4-139
Description: A classe `AppManager` cria a conexão (`new sqlite3.Database(':memory:')`, linha 7), define schema e seed (10-23), registra as 3 rotas (25-138) e implementa dentro delas validação, pagamento, cadastro de usuário, matrícula, auditoria, relatório financeiro e exclusão.
Impact: Nenhuma parte é testável isoladamente; qualquer mudança no checkout pode quebrar relatório e exclusão.
Recommendation: Decompor em `database/`, `models/`, `controllers/`, `routes/`, `services/` com composition root em `createApp()` (Playbook P-03, P-07).

### F-03 [CRITICAL] Hash de senha inseguro e dados de cartão em log (AP-04)
File: src/utils.js:17-23, src/AppManager.js:45, src/AppManager.js:68, src/AppManager.js:18
Description: `badCrypto` repete os 2 primeiros caracteres do base64 da senha e trunca em 10 — determinístico, sem salt, reversível e com colisões (toda senha que começa igual gera o mesmo "hash"). Se `pwd` não vem, o usuário é criado com a senha padrão `"123456"`. O seed grava senha em texto puro (`'123'`). A linha 45 imprime o **número completo do cartão** e a chave do gateway: `console.log(\`Processando cartão ${cc} na chave ${config.paymentGatewayKey}\`)`.
Impact: Vazamento de PAN em log viola PCI-DSS; senhas triviais de reverter; contas criadas com senha conhecida.
Recommendation: `crypto.scrypt` com salt e `timingSafeEqual`; senha aleatória quando ausente; log apenas dos 4 últimos dígitos (Playbook P-04, P-05).

### F-04 [CRITICAL] Endpoints administrativos sem autenticação (AP-05)
File: src/AppManager.js:80-129, src/AppManager.js:131-137
Description: `GET /api/admin/financial-report` expõe nomes de alunos e valores pagos e `DELETE /api/users/:id` apaga qualquer usuário, ambos sem nenhuma verificação de identidade.
Impact: Qualquer cliente lê dados financeiros/pessoais e remove contas.
Recommendation: Middleware `requireAdmin` com token vindo do ambiente (Playbook P-14).

### F-05 [HIGH] Regra de negócio dentro do handler HTTP (AP-06)
File: src/AppManager.js:28-78, src/AppManager.js:80-129
Description: O handler de checkout decide aprovação do pagamento (`cc.startsWith("4") ? "PAID" : "DENIED"`), cria usuário, matrícula, pagamento e log de auditoria; o handler do relatório agrega receita por curso manualmente com contadores (`coursesPending--`, `enrPending--`).
Impact: Regra de pagamento e de relatório presa ao Express; impossível testar sem HTTP e banco.
Recommendation: `CheckoutController`/`ReportController` com a regra, `PaymentService` para o gateway, rotas finas (Playbook P-06).

### F-06 [HIGH] Estado global mutável (AP-07)
File: src/utils.js:9-15, src/utils.js:25
Description: `let globalCache = {}` e `let totalRevenue = 0` em escopo de módulo, exportados e mutados por `logAndCache`.
Impact: Estado compartilhado entre requisições e testes; `totalRevenue` exportado por valor nunca reflete atualizações.
Recommendation: `CacheService` instanciado no composition root e injetado (Playbook P-07).

### F-07 [HIGH] Callback hell e checkout sem transação (AP-09)
File: src/AppManager.js:37-77, src/AppManager.js:57-61, src/AppManager.js:92-93, src/AppManager.js:104-106
Description: Checkout com 6 níveis de callbacks aninhados (curso → usuário → cria usuário → matrícula → pagamento → auditoria) sem `BEGIN/COMMIT`: falha no pagamento deixa matrícula sem pagamento. Erros são ignorados no insert de auditoria (57), na busca de matrículas (92 — `enrollments.length` quebra se `err`) e nas buscas de usuário/pagamento (104-106).
Impact: Dados inconsistentes e possível crash do processo por `TypeError` em callback.
Recommendation: Wrapper Promise sobre o sqlite3, fluxo `async/await` e `db.transaction()` com rollback (Playbook P-10).

### F-08 [HIGH] Exclusão de usuário deixa matrículas e pagamentos órfãos (AP-10)
File: src/AppManager.js:131-137
Description: `DELETE FROM users WHERE id = ?` sem remover `enrollments`/`payments` dependentes; o próprio código admite: "as matrículas e pagamentos ficaram sujos no banco". O `err` é ignorado e a resposta é 200 mesmo se o usuário não existe.
Impact: Relatório financeiro passa a mostrar alunos "Unknown"; respostas enganosas.
Recommendation: Exclusão em cascata dentro de transação + 404 para usuário inexistente (Playbook P-10).

### F-09 [HIGH] Acoplamento forte sem injeção de dependência (AP-08)
File: src/app.js:8-10, src/AppManager.js:5-8, src/AppManager.js:45-46
Description: `app.js` instancia `new AppManager()` que cria sua própria conexão com o banco; o "gateway de pagamento" é uma expressão inline no handler.
Impact: Não é possível trocar banco/gateway nem usar mocks em teste.
Recommendation: Composition root (`createApp(config)`) que cria `Database`, models, `PaymentService` e injeta nos controllers (Playbook P-07).

### F-10 [MEDIUM] Queries N+1 no relatório financeiro (AP-11)
File: src/AppManager.js:83-128
Description: 1 query de cursos + 1 query de matrículas por curso + 2 queries (usuário e pagamento) por matrícula → 1 + C + 2·M queries.
Impact: Relatório degrada linearmente com o número de matrículas.
Recommendation: Uma única query com `LEFT JOIN` courses × enrollments × users × payments (Playbook P-09).

### F-11 [MEDIUM] Validação de entrada insuficiente (AP-12)
File: src/AppManager.js:29-35
Description: Só verifica presença de `usr`, `eml`, `c_id`, `card`; não valida formato de e-mail, tipo de `c_id` nem formato do cartão (qualquer string começando com "4" é aprovada).
Impact: Dados inválidos persistidos; aprovação de pagamento com entrada malformada.
Recommendation: Validação centralizada no controller lançando `ValidationError` (Playbook P-08).

### F-12 [MEDIUM] Tratamento de erro espalhado e respostas inconsistentes (AP-13)
File: src/AppManager.js:35, src/AppManager.js:38, src/AppManager.js:41, src/AppManager.js:48, src/AppManager.js:51, src/AppManager.js:55, src/AppManager.js:70, src/AppManager.js:84, src/AppManager.js:135
Description: Cada callback trata erro com `res.status(...).send("texto")` próprio; não existe middleware de erro do Express; sucesso responde JSON e erro responde texto puro.
Impact: Duplicação, clientes precisam tratar dois formatos, exceções não tratadas derrubam o processo.
Recommendation: `AppError` + `errorHandler` central + `asyncHandler`, respostas de erro sempre JSON (Playbook P-08).

### F-13 [MEDIUM] Logging com console.log (AP-15)
File: src/utils.js:13, src/app.js:13
Description: `console.log` como mecanismo de log sem nível (além do log de cartão já citado em F-03).
Impact: Sem controle de nível/destino.
Recommendation: Logger mínimo com níveis, sem dados sensíveis (Playbook P-13).

### F-14 [LOW] Magic numbers / strings (AP-17)
File: src/AppManager.js:46, src/AppManager.js:21, src/AppManager.js:108, src/utils.js:19, src/utils.js:22, src/AppManager.js:68
Description: Prefixo `"4"` de aprovação, status `"PAID"`/`"DENIED"` literais repetidos, `10000` iterações e `10` caracteres em `badCrypto`, senha padrão `"123456"`.
Impact: Regras de negócio implícitas.
Recommendation: Constantes nomeadas (`PAYMENT_STATUS`, `APPROVED_CARD_PREFIX`) (Playbook P-12).

### F-15 [LOW] Nomes pouco descritivos (AP-18)
File: src/AppManager.js:26, src/AppManager.js:29-33, src/utils.js:17, src/app.js:13
Description: Variáveis `u`, `e`, `p`, `cid`, `cc`, `self = this`; função `badCrypto`; classe `AppManager`; log "Frankenstein LMS".
Impact: Leitura difícil; nomes não revelam intenção.
Recommendation: Desestruturar o body para nomes claros mantendo o contrato externo (`usr`, `eml`, ...) (Playbook P-12).

### F-16 [LOW] Código e exports mortos (AP-19)
File: src/AppManager.js:2, src/utils.js:2-3, src/utils.js:5, src/utils.js:10
Description: `totalRevenue` importado e nunca usado; `dbUser`, `dbPass`, `smtpUser` nunca lidos; `globalCache` só escrito.
Impact: Ruído e falsa impressão de funcionalidade.
Recommendation: Remover (Playbook P-12).

## Deprecated APIs
| Local | API deprecated | Substituto moderno |
|---|---|---|
| — | Nenhuma chamada a API deprecated de Node.js/Express 4 detectada (`Buffer.from` já é a forma moderna) | — |
| src/AppManager.js:37-77 (observação) | Estilo só-callback do driver `sqlite3` (padrão legado, não deprecated) | Wrapper Promise + `async/await` (coberto em F-07) |

## Architecture Assessment
Current:  God Class `AppManager` com banco, seed, rotas e regras em callbacks; `utils.js` com segredos e estado global.
Target:   MVC — `src/config`, `src/database` (wrapper Promise + schema), `src/models` (users, courses, enrollments, payments, audit_logs), `src/controllers` (checkout, report, user), `src/routes`, `src/services` (payment, password, cache), `src/middlewares` (errorHandler, asyncHandler, requireAdmin), `src/app.js` composition root e `src/server.js` entry point.
Key moves: (1) config via env; (2) Promise/async + transações; (3) models por tabela; (4) controllers com a regra; (5) error handler central + auth admin.

```
================================
Total: 16 findings
================================
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```
