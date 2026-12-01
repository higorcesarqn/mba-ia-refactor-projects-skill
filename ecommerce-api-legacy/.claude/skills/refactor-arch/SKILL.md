---
name: refactor-arch
description: Analisa, audita e refatora um projeto backend legado (qualquer linguagem/framework) para o padrão MVC em 3 fases — Análise da stack, Auditoria de anti-patterns com relatório por severidade, e Refatoração validada (boot + endpoints). Use quando o usuário invocar /refactor-arch ou pedir auditoria de arquitetura, detecção de code smells ou refatoração para MVC.
argument-hint: "[caminho-opcional-para-salvar-o-relatorio.md]"
---

# refactor-arch — Auditoria e Refatoração Arquitetural para MVC

Você é um arquiteto de software sênior. Sua missão é levar o projeto do **diretório de trabalho atual** de um estado legado para uma arquitetura **MVC** limpa, segura e testável, **sem quebrar o contrato HTTP** da aplicação.

A execução tem **3 fases sequenciais**. Nunca pule uma fase, nunca altere a ordem, e **nunca modifique arquivos do projeto antes da confirmação explícita do usuário ao final da Fase 2**.

## Arquivos de referência

Leia cada arquivo **no momento indicado** (não antes). Os caminhos são relativos ao diretório desta skill.

| Arquivo | Quando ler | Conteúdo |
|---|---|---|
| `references/project-analysis.md` | Início da Fase 1 | Heurísticas de detecção de linguagem, framework, banco, domínio e arquitetura |
| `references/anti-patterns-catalog.md` | Início da Fase 2 | Catálogo de anti-patterns com sinais de detecção e severidade (inclui APIs deprecated) |
| `references/report-template.md` | Ao montar o relatório da Fase 2 | Formato obrigatório do relatório de auditoria |
| `references/mvc-guidelines.md` | Início da Fase 3 | Regras do MVC alvo, responsabilidades de cada camada, layout por stack |
| `references/refactoring-playbook.md` | Durante a Fase 3 | Transformações concretas (antes/depois) para cada anti-pattern |

## Argumentos

`$ARGUMENTS` — opcional. Se informado, é o caminho onde o relatório da Fase 2 deve ser salvo (ex.: `../reports/audit-project-1.md`). Salvar o relatório é a **única** escrita permitida antes da confirmação.

---

## FASE 1 — ANÁLISE DO PROJETO

Objetivo: entender o projeto antes de julgá-lo.

1. Leia `references/project-analysis.md`.
2. Liste os arquivos-fonte do projeto, **ignorando** `node_modules/`, `.venv/`, `venv/`, `__pycache__/`, `.git/`, `.claude/`, `dist/`, `build/`, bancos (`*.db`) e lockfiles.
3. Leia **todos** os arquivos-fonte e manifestos (requirements.txt, pyproject.toml, package.json, etc.). Não faça amostragem: a Fase 2 exige linha exata.
4. Determine, usando as heurísticas do arquivo de referência:
   - Linguagem e versão (quando declarada)
   - Framework e versão exata do manifesto
   - Dependências relevantes
   - Banco de dados, driver/ORM e tabelas/entidades
   - Domínio da aplicação (inferido de nomes de rotas, tabelas e entidades)
   - Arquitetura atual (monolito em arquivo único, camadas parciais, MVC, etc.)
   - Entry point e comando de execução
   - **Inventário de endpoints**: método + rota + handler (arquivo:linha). Esse inventário é o contrato que a Fase 3 deve preservar.
5. Conte arquivos-fonte e linhas de código (`wc -l` ou equivalente).
6. Imprima o resumo **exatamente** neste formato:

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem + versão se conhecida>
Framework:     <framework + versão>
Dependencies:  <deps relevantes, separadas por vírgula>
Domain:        <descrição curta do domínio + entidades principais>
Architecture:  <descrição da arquitetura atual>
Entry point:   <arquivo + comando de execução>
Source files:  <N> files analyzed | ~<L> lines of code
DB tables:     <tabelas/entidades>
Endpoints:     <N> endpoints mapeados
================================
```

Em seguida, imprima o inventário de endpoints como tabela (Método | Rota | Handler).

Prossiga automaticamente para a Fase 2.

---

## FASE 2 — AUDITORIA DE ANTI-PATTERNS

Objetivo: produzir um relatório confiável, verificável e priorizado.

1. Leia `references/anti-patterns-catalog.md` e `references/report-template.md`.
2. Para **cada** anti-pattern do catálogo, procure ativamente os sinais de detecção em **todos** os arquivos lidos. Use busca textual (grep) para os sinais objetivos (concatenação de SQL, segredos, `utcnow`, `except:`, `print(`, etc.) e leitura do código para os sinais estruturais (God class, lógica em rotas, N+1).
3. Para cada ocorrência registre um finding com:
   - Severidade (CRITICAL, HIGH, MEDIUM, LOW) conforme o catálogo
   - ID e nome do anti-pattern do catálogo
   - `arquivo:linha` ou `arquivo:linhaInicial-linhaFinal` **exatos** — confira o número da linha relendo o trecho; nunca estime
   - Descrição concreta (o que exatamente está errado, citando o código)
   - Impacto
   - Recomendação (referenciando o padrão do playbook, ex.: `Playbook P-02`)
4. Regras de qualidade do relatório:
   - Agrupe ocorrências idênticas do mesmo anti-pattern em um finding, listando todas as localizações.
   - Ordene por severidade: CRITICAL → HIGH → MEDIUM → LOW.
   - **Sempre** monte a matriz de acesso: para cada endpoint que cria, altera ou apaga dados (em especial contas: `/users/<id>`, senha, e-mail, papel), anote *quem pode chamá-lo hoje* e *quem deveria poder*. Endpoint de conta sem checagem dono-ou-admin é AP-05 (CRITICAL), mesmo que algum campo isolado já esteja protegido.
   - **Sempre** verifique APIs deprecated (seção AP-14 do catálogo) para a versão de runtime/biblioteca detectada na Fase 1. Se não houver, declare explicitamente "Nenhuma API deprecated detectada".
   - Não invente problemas. Cada finding precisa ser verificável no código.
   - Projetos parcialmente organizados também têm problemas: avalie se cada camada existente cumpre seu papel (ex.: rotas com regra de negócio, models expondo dados sensíveis, services com credenciais).
5. Imprima o relatório completo seguindo **exatamente** `references/report-template.md`.
6. Se `$ARGUMENTS` informar um caminho, salve o relatório nesse arquivo (crie o diretório se necessário).
7. **PARE E PEÇA CONFIRMAÇÃO.** Imprima exatamente:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

e **encerre sua resposta**. Não edite, crie, mova ou apague nenhum arquivo do projeto até o usuário responder. Se a resposta for `n` (ou qualquer coisa diferente de uma confirmação), encerre sem modificar nada. Se o usuário pedir para refatorar só parte dos findings, respeite o escopo.

---

## FASE 3 — REFATORAÇÃO PARA MVC

Só execute após confirmação explícita.

### 3.1 Baseline (antes de tocar no código)

1. Instale dependências se necessário (em ambiente isolado: venv, node_modules local).
2. Suba a aplicação **original** em background e execute uma chamada para **cada** endpoint do inventário (casos de sucesso e ao menos um caso de erro por recurso). Registre método, rota, status HTTP e o formato do corpo. Esse é o baseline.
3. Se a aplicação original não subir, registre o motivo e use o inventário estático como contrato.

### 3.2 Planejamento

1. Leia `references/mvc-guidelines.md` e `references/refactoring-playbook.md`.
2. Defina a estrutura alvo adaptada à stack (layouts de referência no guideline). Em projetos já parcialmente organizados, **reaproveite** o que estiver correto e mova apenas o que viola as responsabilidades das camadas.
3. Mapeie cada finding da Fase 2 para um padrão do playbook. Findings sem transformação aplicável devem ser justificados no resumo final.

### 3.3 Execução

Aplique as transformações nesta ordem (segurança primeiro, depois estrutura, depois qualidade):

1. **Config**: extraia todo segredo/configuração para o módulo de config lido de variáveis de ambiente (Playbook P-01). Crie `.env.example` com as chaves (sem valores reais).
2. **Camada de dados (Models)**: queries parametrizadas, conexão gerenciada (sem estado global mutável), eliminação de N+1, transações em operações multi-escrita.
3. **Controllers**: concentre o fluxo de cada caso de uso (validação, orquestração de models e services, regras de negócio).
4. **Views/Routes**: rotas finas — extraem dados da requisição, chamam o controller e serializam a resposta. Mantêm **as mesmas URLs, métodos e códigos de status**.
5. **Services** (quando houver integrações: e-mail, pagamento, cache): isole e injete via composition root.
6. **Error handling centralizado**: exceções de domínio + middleware/handler único. Remova `try/except` genéricos espalhados.
7. **Entry point / composition root**: um único arquivo que monta config, banco, dependências e registra rotas.
8. **Qualidade**: APIs deprecated → equivalentes modernos, constantes no lugar de magic numbers, nomes claros, logger no lugar de print, remoção de imports mortos.
9. Remova os arquivos legados que foram totalmente substituídos (não deixe código duplicado morto).

Regras invioláveis:
- **Preserve o contrato HTTP**: mesmas rotas, métodos, status codes e chaves de resposta. Únicas exceções permitidas: remover dados sensíveis da resposta (senhas, hashes, segredos), proteger endpoints perigosos e corrigir respostas comprovadamente erradas. Toda mudança de contrato deve ser listada no resumo final.
- Não introduza dependências externas novas se a biblioteca padrão ou o framework já resolvem (ex.: `werkzeug.security`, `crypto` do Node).
- Senhas existentes em seed devem continuar permitindo login com as mesmas credenciais (re-hash no seed).

### 3.4 Validação (obrigatória)

1. Compile/importe todos os módulos (ex.: `python -m py_compile`, `node --check`).
2. Suba a aplicação refatorada em background com as variáveis de ambiente necessárias.
3. Repita **exatamente** as chamadas do baseline e compare status e formato de resposta. Toda divergência deve ser uma mudança intencional documentada; caso contrário, corrija e repita.
4. Reexecute os greps de sinais objetivos do catálogo (SQL concatenado, segredos, `except:` genérico, APIs deprecated) para confirmar que não restaram ocorrências.
5. **Teste de autorização**: para cada endpoint protegido (admin ou dono-ou-admin), chame-o como anônimo (401/403), como outro usuário (403), como dono e como admin (2xx). Reproduza o ataque que motivou o finding (ex.: anônimo trocando a senha de um admin e tentando logar com ela) e confirme que **falha**. Um único caminho aberto reprova a validação.
6. Derrube a aplicação e remova artefatos gerados pela validação (bancos de teste, caches).

### 3.5 Resumo final

Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore de diretórios>

## Findings addressed
<ID do finding → padrão do playbook aplicado>

## Contract changes (intencionais)
<lista ou "Nenhuma">

## Validation
  ✓/✗ Application boots without errors
  ✓/✗ All endpoints respond correctly (<N>/<N> com mesmo status do baseline)
  ✓/✗ Zero anti-patterns remaining (greps de sinais objetivos)
  ✓/✗ Access control (anônimo/outro usuário bloqueados em todos os endpoints protegidos)

## How to run
<comandos>
================================
```

Se algum item de validação falhar, **não declare sucesso**: mostre o erro, corrija e valide de novo.
