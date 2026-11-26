# Template do Relatório de Auditoria (Fase 2)

O relatório deve seguir **exatamente** a estrutura abaixo. Ele é impresso no terminal e, se a skill receber um caminho em `$ARGUMENTS`, salvo em Markdown nesse caminho.

## Regras

1. Findings ordenados por severidade: todos os CRITICAL, depois HIGH, MEDIUM, LOW. Dentro da mesma severidade, ordene pelo ID do catálogo.
2. Numere os findings sequencialmente (`F-01`, `F-02`, ...) — a Fase 3 referencia esses números.
3. `File:` sempre com caminho relativo à raiz do projeto e linha exata (`app.py:7`) ou intervalo (`models.py:4-22`). Múltiplas localizações separadas por vírgula.
4. O `Summary` deve bater com a contagem real dos findings.
5. A seção `Deprecated APIs` é obrigatória — mesmo que vazia ("Nenhuma API deprecated detectada para <stack/versão>").
6. Linguagem: descrições em português, cabeçalhos como no template.
7. Termine com a pergunta de confirmação (ela **não** vai para o arquivo salvo).

## Template

```markdown
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome do diretório>
Stack:   <Linguagem> + <Framework versão>
Files:   <N> analyzed | ~<L> lines of code
Date:    <YYYY-MM-DD>

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n> | Total: <n>

## Findings

### F-01 [CRITICAL] <Nome do anti-pattern> (AP-XX)
File: <arquivo:linha>[, <arquivo:linha> ...]
Description: <o que está errado, citando o trecho de código relevante>
Impact: <consequência concreta para segurança/manutenção/performance>
Recommendation: <ação concreta> (Playbook P-XX)

### F-02 [CRITICAL] ...

### F-0N [HIGH] ...

### F-0N [MEDIUM] ...

### F-0N [LOW] ...

## Deprecated APIs
| Local | API deprecated | Substituto moderno |
|---|---|---|
| <arquivo:linha> | <api> | <substituto> |

## Architecture Assessment
Current:  <arquitetura atual em 1-2 frases>
Target:   MVC — <estrutura proposta em 1-2 frases>
Key moves: <3-5 movimentos estruturais principais>

================================
Total: <n> findings
================================
```

Após o relatório, imprimir (fora do arquivo salvo):

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

## Exemplo de finding bem escrito

```markdown
### F-02 [CRITICAL] SQL Injection (AP-02)
File: models.py:28, models.py:47-50, models.py:109-111
Description: Queries montadas por concatenação de strings com entrada do usuário, ex.: `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"`.
Impact: Bypass de autenticação com `' OR '1'='1' --` e leitura/alteração arbitrária do banco.
Recommendation: Substituir por queries parametrizadas (`?` placeholders) em toda a camada de Model (Playbook P-02).
```

## Exemplo de finding mal escrito (não faça)

```markdown
### [HIGH] Código ruim
File: models.py
Description: O código tem problemas de segurança.
```
Problemas: sem linha, sem ID do catálogo, descrição vaga, sem impacto e sem recomendação.
