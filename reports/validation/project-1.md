# Validação pós-refatoração — Projeto 1

## Comparação de status HTTP (baseline original vs refatorado)
```
GET / -> 200                                            refatorado: 200 ✓
GET /health -> 200                                      refatorado: 200 ✓
GET /produtos -> 200                                    refatorado: 200 ✓
GET /produtos/busca?q=Mouse&preco_max=100 -> 200        refatorado: 200 ✓
GET /produtos/1 -> 200                                  refatorado: 200 ✓
GET /produtos/999 -> 404                                refatorado: 404 ✓
POST /produtos -> 201                                   refatorado: 201 ✓
POST /produtos -> 400                                   refatorado: 400 ✓
PUT /produtos/11 -> 200                                 refatorado: 200 ✓
GET /usuarios -> 200                                    refatorado: 200 ✓
GET /usuarios/1 -> 200                                  refatorado: 200 ✓
POST /usuarios -> 201                                   refatorado: 201 ✓
POST /login -> 200                                      refatorado: 200 ✓
POST /login -> 401                                      refatorado: 401 ✓
POST /pedidos -> 201                                    refatorado: 201 ✓
POST /pedidos -> 400                                    refatorado: 400 ✓
GET /pedidos -> 200                                     refatorado: 200 ✓
GET /pedidos/usuario/2 -> 200                           refatorado: 200 ✓
PUT /pedidos/1/status -> 200                            refatorado: 200 ✓
PUT /pedidos/1/status -> 400                            refatorado: 400 ✓
GET /relatorios/vendas -> 200                           refatorado: 200 ✓
DELETE /produtos/11 -> 200                              refatorado: 200 ✓
```

## Respostas da aplicação refatorada (corpo truncado)
```
GET / -> 200 {"endpoints":{"health":"/health","login":"/login","pedidos":"/pedidos","produtos":"/produtos","relatorios":"/relatorios/vendas","usuarios":"/usuarios"},"mensage
GET /health -> 200 {"ambiente":"development","counts":{"pedidos":0,"produtos":10,"usuarios":3},"database":"connected","status":"ok","versao":"1.0.0"}
GET /produtos -> 200 {"dados":[{"ativo":1,"categoria":"informatica","criado_em":"2026-11-26 19:16:05","descricao":"Notebook potente para jogos","estoque":10,"id":1,"nome":"Notebook 
GET /produtos/busca?q=Mouse&preco_max=100 -> 200 {"dados":[{"ativo":1,"categoria":"informatica","criado_em":"2026-11-26 19:16:05","descricao":"Mouse sem fio ergon\u00f4mico","estoque":50,"id":2,"nome":"Mouse W
GET /produtos/1 -> 200 {"dados":{"ativo":1,"categoria":"informatica","criado_em":"2026-11-26 19:16:05","descricao":"Notebook potente para jogos","estoque":10,"id":1,"nome":"Notebook G
GET /produtos/999 -> 404 {"erro":"Produto n\u00e3o encontrado","sucesso":false}
POST /produtos -> 201 {"dados":{"id":11},"mensagem":"Produto criado","sucesso":true}
POST /produtos -> 400 {"erro":"Nome muito curto","sucesso":false}
PUT /produtos/11 -> 200 {"mensagem":"Produto atualizado","sucesso":true}
GET /usuarios -> 200 {"dados":[{"criado_em":"2026-11-26 19:16:05","email":"admin@loja.com","id":1,"nome":"Admin","tipo":"admin"},{"criado_em":"2026-11-26 19:16:05","email":"joao@ema
GET /usuarios/1 -> 200 {"dados":{"criado_em":"2026-11-26 19:16:05","email":"admin@loja.com","id":1,"nome":"Admin","tipo":"admin"},"sucesso":true}
POST /usuarios -> 201 {"dados":{"id":4},"sucesso":true}
POST /login -> 200 {"dados":{"email":"joao@email.com","id":2,"nome":"Jo\u00e3o Silva","tipo":"cliente"},"mensagem":"Login OK","sucesso":true}
POST /login -> 401 {"erro":"Email ou senha inv\u00e1lidos","sucesso":false}
POST /pedidos -> 201 {"dados":{"pedido_id":1,"total":6179.79},"mensagem":"Pedido criado com sucesso","sucesso":true}
POST /pedidos -> 400 {"erro":"Estoque insuficiente para Notebook Gamer","sucesso":false}
GET /pedidos -> 200 {"dados":[{"criado_em":"2026-11-26 19:16:07","id":1,"itens":[{"preco_unitario":5999.99,"produto_id":1,"produto_nome":"Notebook Gamer","quantidade":1},{"preco_un
GET /pedidos/usuario/2 -> 200 {"dados":[{"criado_em":"2026-11-26 19:16:07","id":1,"itens":[{"preco_unitario":5999.99,"produto_id":1,"produto_nome":"Notebook Gamer","quantidade":1},{"preco_un
PUT /pedidos/1/status -> 200 {"mensagem":"Status atualizado","sucesso":true}
PUT /pedidos/1/status -> 400 {"erro":"Status inv\u00e1lido","sucesso":false}
GET /relatorios/vendas -> 200 {"dados":{"desconto_aplicavel":308.99,"faturamento_bruto":6179.79,"faturamento_liquido":5870.8,"pedidos_aprovados":1,"pedidos_cancelados":0,"pedidos_pendentes":
DELETE /produtos/11 -> 200 {"mensagem":"Produto deletado","sucesso":true}
```

## Log do servidor refatorado
```
2026-11-26 16:16:05,209 WARNING src.app: SECRET_KEY não definida no ambiente; usando chave efêmera
 * Serving Flask app 'src.app'
 * Debug mode: off
2026-11-26 16:16:05,460 INFO werkzeug: WARNING: This is a development server. Do not use it in a production deployment. Use a production WSGI server instead.
 * Running on http://127.0.0.1:5000
2026-11-26 16:16:05,460 INFO werkzeug: Press CTRL+C to quit
2026-11-26 16:16:07,107 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET / HTTP/1.1" 200 -
2026-11-26 16:16:07,113 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /health HTTP/1.1" 200 -
2026-11-26 16:16:07,119 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /produtos HTTP/1.1" 200 -
2026-11-26 16:16:07,124 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /produtos/busca?q=Mouse&preco_max=100 HTTP/1.1" 200 -
2026-11-26 16:16:07,130 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /produtos/1 HTTP/1.1" 200 -
2026-11-26 16:16:07,136 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /produtos/999 HTTP/1.1" 404 -
2026-11-26 16:16:07,152 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /produtos HTTP/1.1" 201 -
2026-11-26 16:16:07,158 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /produtos HTTP/1.1" 400 -
2026-11-26 16:16:07,173 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "PUT /produtos/11 HTTP/1.1" 200 -
2026-11-26 16:16:07,179 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /usuarios HTTP/1.1" 200 -
2026-11-26 16:16:07,184 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /usuarios/1 HTTP/1.1" 200 -
2026-11-26 16:16:07,254 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /usuarios HTTP/1.1" 201 -
2026-11-26 16:16:07,312 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /login HTTP/1.1" 200 -
2026-11-26 16:16:07,369 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /login HTTP/1.1" 401 -
2026-11-26 16:16:07,385 INFO src.services.notification_service: Notificação [email/sms/push]: pedido 1 criado para usuário 2
2026-11-26 16:16:07,385 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /pedidos HTTP/1.1" 201 -
2026-11-26 16:16:07,391 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /pedidos HTTP/1.1" 400 -
2026-11-26 16:16:07,397 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /pedidos HTTP/1.1" 200 -
2026-11-26 16:16:07,402 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /pedidos/usuario/2 HTTP/1.1" 200 -
2026-11-26 16:16:07,417 INFO src.services.notification_service: Notificação: pedido 1 aprovado, preparar envio
2026-11-26 16:16:07,417 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "PUT /pedidos/1/status HTTP/1.1" 200 -
2026-11-26 16:16:07,423 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "PUT /pedidos/1/status HTTP/1.1" 400 -
2026-11-26 16:16:07,429 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /relatorios/vendas HTTP/1.1" 200 -
2026-11-26 16:16:07,444 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "DELETE /produtos/11 HTTP/1.1" 200 -
2026-11-26 16:16:07,450 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /admin/query HTTP/1.1" 403 -
2026-11-26 16:16:07,454 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /admin/query HTTP/1.1" 200 -
2026-11-26 16:16:07,458 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /admin/query HTTP/1.1" 400 -
2026-11-26 16:16:07,463 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /login HTTP/1.1" 401 -
2026-11-26 16:16:07,467 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /produtos/busca?preco_min=abc HTTP/1.1" 400 -
2026-11-26 16:16:07,471 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /login HTTP/1.1" 400 -
2026-11-26 16:16:07,476 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /pedidos HTTP/1.1" 400 -
2026-11-26 16:16:07,480 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /usuarios/1 HTTP/1.1" 200 -
2026-11-26 16:16:07,484 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "GET /health HTTP/1.1" 200 -
2026-11-26 16:16:07,498 WARNING src.controllers.admin_controller: Banco de dados resetado via endpoint administrativo
2026-11-26 16:16:07,498 INFO werkzeug: 127.0.0.1 - - [26/Nov/2026 16:16:07] "POST /admin/reset-db HTTP/1.1" 200 -
```
