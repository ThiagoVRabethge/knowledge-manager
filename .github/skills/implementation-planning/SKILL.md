---
name: implementation-planning
description: Plan a minimal, testable implementation that follows this repository's layered architecture and security requirements.
---

# Planejamento de implementacao

Use esta skill depois de compreender a solicitacao e antes de editar arquivos.

1. Inspecione as instrucoes do projeto, os modulos e os testes diretamente
   relacionados. Reutilize padroes existentes em vez de criar uma segunda
   arquitetura ou duplicar helpers.
2. Mapeie cada criterio de aceite para as camadas e arquivos responsaveis.
   No backend, preserve `routes`, `controllers`, `services`, `repositories`,
   `schemas`, `domain` e `infra`; no frontend, preserve a organizacao de
   `components`, `contexts`, `hooks`, `lib`, `pages` e `services`.
3. Planeje modulos coesos, com uma funcao principal por arquivo, sem agrupar
   funcoes independentes. Inclua arquivos de teste e documentacao diretamente
   afetados, e migracoes Alembic se o schema mudar.
4. Avalie autenticacao, autorizacao, escopo de usuario/workspace, validacao,
   segredos, erros e abuso de recursos. Considere impacto em latencia, consultas,
   chamadas externas, transacoes, concorrencia e crescimento de dados.
5. Defina uma sequencia pequena de mudancas e verificacoes que prove os criterios
   de aceite. Escolha primeiro os testes mais direcionados e os comandos de lint,
   formatacao ou build apropriados.
6. Declare riscos, incompatibilidades e decisoes irreversiveis. Se houver varias
   abordagens viaveis com impacto relevante no produto ou na seguranca, pergunte
   ao usuario antes de escolher.

O plano deve ser curto e executavel. Nao altere codigo nesta etapa e nao inclua
refatoracoes fora do escopo apenas para melhorar areas adjacentes.
