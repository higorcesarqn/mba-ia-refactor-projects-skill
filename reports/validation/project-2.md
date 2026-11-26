# Validação pós-refatoração — Projeto 2

## Comparação de status HTTP (baseline original vs refatorado)
```
POST /api/checkout -> 200                               refatorado: 200 ✓
POST /api/checkout -> 400                               refatorado: 400 ✓
POST /api/checkout -> 404                               refatorado: 404 ✓
POST /api/checkout -> 400                               refatorado: 400 ✓
POST /api/checkout -> 200                               refatorado: 200 ✓
GET /api/admin/financial-report -> 200                  refatorado: 200 ✓
DELETE /api/users/1 -> 200                              refatorado: 200 ✓
GET /api/admin/financial-report -> 200                  refatorado: 200 ✓
```

## Respostas da aplicação refatorada (corpo truncado)
```
POST /api/checkout -> 200 {"msg":"Sucesso","enrollment_id":2}
POST /api/checkout -> 400 {"error":"Pagamento recusado"}
POST /api/checkout -> 404 {"error":"Curso não encontrado"}
POST /api/checkout -> 400 {"error":"Bad Request"}
POST /api/checkout -> 200 {"msg":"Sucesso","enrollment_id":3}
GET /api/admin/financial-report -> 200 [{"course":"Clean Architecture","revenue":997,"students":[{"student":"Leonan","paid":997}]},{"course":"Docker","revenue":994,"students":[{"student":"Guilherme","paid":497},{"student":"Leonan","paid":4
DELETE /api/users/1 -> 200 {"msg":"Usuário deletado"}
GET /api/admin/financial-report -> 200 [{"course":"Clean Architecture","revenue":0,"students":[]},{"course":"Docker","revenue":497,"students":[{"student":"Guilherme","paid":497}]}]
```

## Log do servidor refatorado
```
[2026-11-26T19:19:04.347Z] WARN PAYMENT_GATEWAY_KEY não definida; usando gateway simulado
[2026-11-26T19:19:04.351Z] INFO LMS API rodando na porta 3000
[2026-11-26T19:19:06.250Z] INFO Processando pagamento de 497 com cartão ****4444
[2026-11-26T19:19:06.289Z] INFO Processando pagamento de 997 com cartão ****4444
[2026-11-26T19:19:06.309Z] INFO Processando pagamento de 497 com cartão ****4444
```
