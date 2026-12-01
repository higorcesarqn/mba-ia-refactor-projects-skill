# Validação — Projeto 3, Execução 2 (correção do P-14)

Re-execução da skill `refactor-arch` no `task-manager-api` depois da correção do padrão P-14 (autorização do recurso inteiro: dono ou admin). Relatório da Fase 2: `reports/audit-project-3.md`, seção *Execução 2*.

## Ataque do revisor e matriz de acesso: ANTES da Execução 2
Um anônimo troca a senha de `joao@email.com` (admin no `seed.py`) e faz login com ela.
```
ATAQUE: anônimo PUT /users/1 {password}                       -> 200  {"active":true,"created_at":"2026-11-30 23:56:52.430087","email":"joao@email.com","id":1,"
ATAQUE: login joao@email.com com a senha nova                  -> 200  {"message":"Login realizado com sucesso","token":"eyJ1c2VyX2lkIjoxfQ.aw4NRg.bw_hh7fTZoF3NJ
anônimo PUT /users/2 {email}                                  -> 200  {"active":true,"created_at":"2026-11-30 23:56:52.430093","email":"x@evil.com","id":2,"name
anônimo DELETE /users/3                                       -> 200  {"message":"Usu\u00e1rio deletado com sucesso"}
token forjado PUT /users/2                                     -> 200  {"active":true,"created_at":"2026-11-30 23:56:52.430093","email":"x@evil.com","id":2,"name
maria (user) PUT /users/1 {password} (conta alheia)            -> 200  {"active":true,"created_at":"2026-11-30 23:56:52.430087","email":"joao@email.com","id":1,"
maria (user) DELETE /users/3 (conta alheia)                    -> 404  {"error":"Usu\u00e1rio n\u00e3o encontrado"}
maria (user) PUT /users/2 {role:admin} (própria conta)        -> 403  {"error":"Apenas administradores podem atribuir este papel"}
maria (user) PUT /users/2 {name,password} (própria conta)     -> 200  {"active":true,"created_at":"2026-11-30 23:56:52.430093","email":"x@evil.com","id":2,"name
maria login com a própria senha nova                          -> 401  {"error":"Credenciais inv\u00e1lidas"}
joao (admin) PUT /users/3 {role:manager}                       -> 404  {"error":"Usu\u00e1rio n\u00e3o encontrado"}
X-Admin-Token PUT /users/3 {active:false}                      -> 404  {"error":"Usu\u00e1rio n\u00e3o encontrado"}
joao (admin) DELETE /users/3                                   -> 404  {"error":"Usu\u00e1rio n\u00e3o encontrado"}
```

## Ataque do revisor e matriz de acesso: DEPOIS da Execução 2
Anônimo → 401; token forjado → 401; outro usuário → 403; usuário comum mudando o próprio `role` → 403; dono → 200; admin (usuário admin via Bearer ou `X-Admin-Token`) → 200.
```
ATAQUE: anônimo PUT /users/1 {password}                       -> 401  {"error":"Autentica\u00e7\u00e3o necess\u00e1ria"}
ATAQUE: login joao@email.com com a senha nova                  -> 401  {"error":"Credenciais inv\u00e1lidas"}
anônimo PUT /users/2 {email}                                  -> 401  {"error":"Autentica\u00e7\u00e3o necess\u00e1ria"}
anônimo DELETE /users/3                                       -> 401  {"error":"Autentica\u00e7\u00e3o necess\u00e1ria"}
token forjado PUT /users/2                                     -> 401  {"error":"Token inv\u00e1lido ou expirado"}
maria (user) PUT /users/1 {password} (conta alheia)            -> 403  {"error":"Sem permiss\u00e3o para alterar este usu\u00e1rio"}
maria (user) DELETE /users/3 (conta alheia)                    -> 403  {"error":"Sem permiss\u00e3o para alterar este usu\u00e1rio"}
maria (user) PUT /users/2 {role:admin} (própria conta)        -> 403  {"error":"Apenas administradores podem atribuir este papel"}
maria (user) PUT /users/2 {name,password} (própria conta)     -> 200  {"active":true,"created_at":"2026-11-30 23:58:53.923663","email":"maria@email.com","id":2,
maria login com a própria senha nova                          -> 200  {"message":"Login realizado com sucesso","token":"eyJ1c2VyX2lkIjoyfQ.aw4Nvw.9a8-d0BFRsVdh-
joao (admin) PUT /users/3 {role:manager}                       -> 200  {"active":true,"created_at":"2026-11-30 23:58:53.923665","email":"pedro@email.com","id":3,
X-Admin-Token PUT /users/3 {active:false}                      -> 200  {"active":false,"created_at":"2026-11-30 23:58:53.923665","email":"pedro@email.com","id":3
joao (admin) DELETE /users/3                                   -> 200  {"message":"Usu\u00e1rio deletado com sucesso"}
```

## Expiração do token (TokenService, max_age=1s)
```
valido: 7
apos expirar: None
outra chave: None
```

## Contrato: replay do baseline (mesmas 31 chamadas da validação original)
As chamadas a `PUT`/`DELETE /users/<id>` do baseline usam `X-Admin-Token` (admin), como na validação original.
```
GET / -> 200                                            refatorado: 200 ✓
GET /health -> 200                                      refatorado: 200 ✓
GET /tasks -> 200                                       refatorado: 200 ✓
GET /tasks/1 -> 200                                     refatorado: 200 ✓
GET /tasks/999 -> 404                                   refatorado: 404 ✓
GET /tasks/search?q=login -> 200                        refatorado: 200 ✓
GET /tasks/search?status=pending&priority=1 -> 200      refatorado: 200 ✓
GET /tasks/stats -> 200                                 refatorado: 200 ✓
POST /tasks -> 201                                      refatorado: 201 ✓
POST /tasks -> 400                                      refatorado: 400 ✓
POST /tasks -> 400                                      refatorado: 400 ✓
PUT /tasks/11 -> 200                                    refatorado: 200 ✓
PUT /tasks/11 -> 400                                    refatorado: 400 ✓
DELETE /tasks/11 -> 200                                 refatorado: 200 ✓
GET /users -> 200                                       refatorado: 200 ✓
GET /users/1 -> 200                                     refatorado: 200 ✓
POST /users -> 201                                      refatorado: 201 ✓
POST /users -> 409                                      refatorado: 409 ✓
POST /users -> 400                                      refatorado: 400 ✓
PUT /users/4 -> 200                                     refatorado: 200 ✓
GET /users/1/tasks -> 200                               refatorado: 200 ✓
POST /login -> 200                                      refatorado: 200 ✓
POST /login -> 401                                      refatorado: 401 ✓
DELETE /users/4 -> 200                                  refatorado: 200 ✓
GET /reports/summary -> 200                             refatorado: 200 ✓
GET /reports/user/1 -> 200                              refatorado: 200 ✓
GET /reports/user/999 -> 404                            refatorado: 404 ✓
GET /categories -> 200                                  refatorado: 200 ✓
POST /categories -> 201                                 refatorado: 201 ✓
PUT /categories/5 -> 200                                refatorado: 200 ✓
DELETE /categories/5 -> 200                             refatorado: 200 ✓
```

Resultado: 31/31 com o mesmo status do baseline; `seed.py` roda com `-W error::DeprecationWarning`; servidor com `-W always` sem warnings.
