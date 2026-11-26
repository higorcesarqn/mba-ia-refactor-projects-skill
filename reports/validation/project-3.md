# Validação pós-refatoração — Projeto 3

## Comparação de status HTTP (baseline original vs refatorado)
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

## Respostas da aplicação refatorada (corpo truncado)
```
GET / -> 200 {"message":"Task Manager API","version":"1.0"}
GET /health -> 200 {"status":"ok","timestamp":"2026-11-26 16:23:30.561549"}
GET /tasks -> 200 [{"category_id":1,"category_name":"Backend","created_at":"2026-11-26 19:23:27.968016","description":"Adicionar autentica\u00e7\u00e3o real com JWT","due_date":"
GET /tasks/1 -> 200 {"category_id":1,"created_at":"2026-11-26 19:23:27.968016","description":"Adicionar autentica\u00e7\u00e3o real com JWT","due_date":"2026-11-23 19:23:27.966159"
GET /tasks/999 -> 404 {"error":"Task n\u00e3o encontrada"}
GET /tasks/search?q=login -> 200 [{"category_id":2,"created_at":"2026-11-26 19:23:27.968018","description":"Tela de login responsiva","due_date":"2026-12-01 19:23:27.966512","id":2,"priority":2
GET /tasks/search?status=pending&priority=1 -> 200 [{"category_id":1,"created_at":"2026-11-26 19:23:27.968016","description":"Adicionar autentica\u00e7\u00e3o real com JWT","due_date":"2026-11-23 19:23:27.966159
GET /tasks/stats -> 200 {"cancelled":1,"completion_rate":10.0,"done":1,"in_progress":2,"overdue":2,"pending":6,"total":10}
POST /tasks -> 201 {"category_id":1,"created_at":"2026-11-26 19:23:30.622277","description":"","due_date":"2026-12-31 00:00:00","id":11,"priority":2,"status":"pending","tags":["a"
POST /tasks -> 400 {"error":"T\u00edtulo muito curto"}
POST /tasks -> 400 {"error":"Status inv\u00e1lido"}
PUT /tasks/11 -> 200 {"category_id":1,"created_at":"2026-11-26 19:23:30.622277","description":"","due_date":"2026-12-31 00:00:00","id":11,"priority":1,"status":"done","tags":["a","b
PUT /tasks/11 -> 400 {"error":"Prioridade deve ser entre 1 e 5"}
DELETE /tasks/11 -> 200 {"message":"Task deletada com sucesso"}
GET /users -> 200 [{"active":true,"created_at":"2026-11-26 19:23:27.942252","email":"joao@email.com","id":1,"name":"Jo\u00e3o Silva","role":"admin","task_count":4},{"active":true
GET /users/1 -> 200 {"active":true,"created_at":"2026-11-26 19:23:27.942252","email":"joao@email.com","id":1,"name":"Jo\u00e3o Silva","role":"admin","tasks":[{"category_id":1,"crea
POST /users -> 201 {"active":true,"created_at":"2026-11-26 19:23:30.770541","email":"ana@email.com","id":4,"name":"Ana","role":"user"}
POST /users -> 409 {"error":"Email j\u00e1 cadastrado"}
POST /users -> 400 {"error":"Email inv\u00e1lido"}
PUT /users/4 -> 200 {"active":true,"created_at":"2026-11-26 19:23:30.770541","email":"ana@email.com","id":4,"name":"Ana Maria","role":"manager"}
GET /users/1/tasks -> 200 [{"created_at":"2026-11-26 19:23:27.968016","description":"Adicionar autentica\u00e7\u00e3o real com JWT","due_date":"2026-11-23 19:23:27.966159","id":1,"overdu
POST /login -> 200 {"message":"Login realizado com sucesso","token":"eyJ1c2VyX2lkIjoxfQ.awiHMg.KjczqJmHj2b7lP4oflq9HvUnJr4","user":{"active":true,"created_at":"2026-11-26 19:23:27
POST /login -> 401 {"error":"Credenciais inv\u00e1lidas"}
DELETE /users/4 -> 200 {"message":"Usu\u00e1rio deletado com sucesso"}
GET /reports/summary -> 200 {"generated_at":"2026-11-26 19:23:30.959407","overdue":{"count":2,"tasks":[{"days_overdue":3,"due_date":"2026-11-23 19:23:27.966159","id":1,"title":"Implementar
GET /reports/user/1 -> 200 {"statistics":{"cancelled":0,"completion_rate":0.0,"done":0,"high_priority":2,"in_progress":0,"overdue":2,"pending":4,"total_tasks":4},"user":{"email":"joao@ema
GET /reports/user/999 -> 404 {"error":"Usu\u00e1rio n\u00e3o encontrado"}
GET /categories -> 200 [{"color":"#3498db","created_at":"2026-11-26 19:23:27.954202","description":"Tarefas de backend","id":1,"name":"Backend","task_count":6},{"color":"#2ecc71","cre
POST /categories -> 201 {"color":"#ffffff","created_at":"2026-11-26 19:23:30.995061","description":"","id":5,"name":"QA"}
PUT /categories/5 -> 200 {"color":"#ffffff","created_at":"2026-11-26 19:23:30.995061","description":"Qualidade","id":5,"name":"QA"}
DELETE /categories/5 -> 200 {"message":"Categoria deletada"}
```

## Log do servidor refatorado
```
2026-11-26 16:23:28,298 WARNING app: SECRET_KEY não definida no ambiente; tokens valerão só até o restart
 * Serving Flask app 'app'
 * Debug mode: off
2026-11-26 16:23:28,308 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-11-26 16:23:28,308 INFO werkzeug: Press CTRL+C to quit
2026-11-26 16:23:30,556 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET / HTTP/1.1" 200 -
2026-11-26 16:23:30,561 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /health HTTP/1.1" 200 -
2026-11-26 16:23:30,575 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /tasks HTTP/1.1" 200 -
2026-11-26 16:23:30,584 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /tasks/1 HTTP/1.1" 200 -
2026-11-26 16:23:30,590 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /tasks/999 HTTP/1.1" 404 -
2026-11-26 16:23:30,597 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /tasks/search?q=login HTTP/1.1" 200 -
2026-11-26 16:23:30,604 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /tasks/search?status=pending&priority=1 HTTP/1.1" 200 -
2026-11-26 16:23:30,612 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /tasks/stats HTTP/1.1" 200 -
2026-11-26 16:23:30,633 INFO controllers.task_controller: Task criada: 11 - Nova task
2026-11-26 16:23:30,636 INFO services.notification_service: SMTP não configurado; e-mail para joao@email.com não enviado (Nova task atribuída: Nova task)
2026-11-26 16:23:30,637 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /tasks HTTP/1.1" 201 -
2026-11-26 16:23:30,643 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /tasks HTTP/1.1" 400 -
2026-11-26 16:23:30,650 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /tasks HTTP/1.1" 400 -
2026-11-26 16:23:30,667 INFO controllers.task_controller: Task atualizada: 11
2026-11-26 16:23:30,667 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "PUT /tasks/11 HTTP/1.1" 200 -
2026-11-26 16:23:30,674 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "PUT /tasks/11 HTTP/1.1" 400 -
2026-11-26 16:23:30,690 INFO controllers.task_controller: Task deletada: 11
2026-11-26 16:23:30,691 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "DELETE /tasks/11 HTTP/1.1" 200 -
2026-11-26 16:23:30,698 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /users HTTP/1.1" 200 -
2026-11-26 16:23:30,706 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /users/1 HTTP/1.1" 200 -
2026-11-26 16:23:30,780 INFO controllers.user_controller: Usuário criado: 4
2026-11-26 16:23:30,780 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /users HTTP/1.1" 201 -
2026-11-26 16:23:30,788 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /users HTTP/1.1" 409 -
2026-11-26 16:23:30,793 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /users HTTP/1.1" 400 -
2026-11-26 16:23:30,809 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "PUT /users/4 HTTP/1.1" 200 -
2026-11-26 16:23:30,817 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /users/1/tasks HTTP/1.1" 200 -
2026-11-26 16:23:30,876 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /login HTTP/1.1" 200 -
2026-11-26 16:23:30,935 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "POST /login HTTP/1.1" 401 -
2026-11-26 16:23:30,952 INFO controllers.user_controller: Usuário deletado: 4
2026-11-26 16:23:30,953 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "DELETE /users/4 HTTP/1.1" 200 -
2026-11-26 16:23:30,965 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /reports/summary HTTP/1.1" 200 -
2026-11-26 16:23:30,973 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /reports/user/1 HTTP/1.1" 200 -
2026-11-26 16:23:30,980 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /reports/user/999 HTTP/1.1" 404 -
2026-11-26 16:23:30,988 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:30] "GET /categories HTTP/1.1" 200 -
2026-11-26 16:23:31,005 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:31] "POST /categories HTTP/1.1" 201 -
2026-11-26 16:23:31,023 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:31] "PUT /categories/5 HTTP/1.1" 200 -
2026-11-26 16:23:31,041 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:31] "DELETE /categories/5 HTTP/1.1" 200 -
2026-11-26 16:23:31,047 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:23:31] "GET /tasks/search?priority=abc HTTP/1.1" 400 -
```
