# Instrucoes do Copilot

## Prioridades

Em toda decisao, priorize nesta ordem:

1. Seguranca da informacao e isolamento dos dados por usuario e workspace.
2. Tempo de resposta previsivel para o usuario, sem sacrificar a seguranca.
3. Escalabilidade e uso eficiente de recursos.
4. Clareza, manutenibilidade e boas praticas de programacao.

Nao presuma que uma funcionalidade ou medida de seguranca existe: confirme no codigo,
na documentacao e nos testes. Explicite riscos, lacunas e trade-offs; nao declare uma
auditoria como garantia absoluta de seguranca.

## Fluxo obrigatorio de trabalho

Para solicitacoes que envolvam mudancas:

1. Use a skill `request-understanding` para identificar objetivo, usuarios, criterios
   de aceite, restricoes e casos limite. Pergunte quando uma decisao relevante nao
   puder ser inferida com seguranca.
2. Use `implementation-planning` para consultar as convencoes do repositorio,
   delimitar arquivos/camadas, dependencias, riscos e verificacoes antes de editar.
3. Use `plan-driven-implementation` para implementar somente o escopo acordado,
   preservando comportamento existente e adicionando testes focados.
4. Use `architecture-audit` para conferir a arquitetura, modularidade e direcao das
   dependencias apos a implementacao; corrija desvios introduzidos pela mudanca.
5. Use `security-audit` para revisar as alteracoes e os fluxos diretamente afetados,
   corrigir problemas introduzidos e reportar riscos remanescentes.
6. Execute as verificacoes mais restritas que cubram a mudanca e informe resultados,
   limitacoes e arquivos alterados.

Se a solicitacao nao envolver codigo, aplique as etapas pertinentes sem inventar
implementacao. Nao omita auditorias de arquitetura ou seguranca para mudancas de
codigo; ajuste a profundidade ao risco.

## Arquitetura e modularidade

### Backend

- Preserve a separacao existente em `backend/src`: `routes` trata HTTP,
  `controllers` coordena entrada e saida, `services` implementa casos de uso,
  `repositories` concentra acesso a dados, `schemas` define contratos e
  validacao, `domain` contem modelos de dominio e `infra` contem integracoes,
  configuracao, banco e seguranca.
- Mantenha dependencias apontando para dentro: camadas externas podem chamar as
  internas apropriadas; dominio e casos de uso nao devem depender de detalhes HTTP,
  framework ou persistencia sem necessidade.
- Respeite o padrao de um endpoint e uma funcao de caso de uso por arquivo. Para
  codigo novo, mantenha uma funcao principal por arquivo; nao acumule funcoes de
  endpoints ou casos de uso em modulos genericos.
- Nao mova modelos SQLModel de `src/domain/models.py` nem configuracoes, sessoes,
  engine e seguranca para outras camadas sem uma necessidade arquitetural concreta.
- Use migracoes Alembic para mudancas de schema. Garanta compatibilidade com SQLite
  de desenvolvimento e PostgreSQL de producao.
- Use `src.main:app` em novos comandos; `app.main:app` existe por compatibilidade.

### Frontend

- Preserve a organizacao existente em `frontend/src`: componentes, configuracao,
  contexts, hooks, lib, paginas e servicos.
- Mantenha chamadas HTTP compartilhadas nos servicos e evite acoplar componentes a
  detalhes de transporte, configuracao ou persistencia.
- Prefira um componente ou unidade de comportamento por arquivo; nao crie modulos
  grandes que agrupem funcionalidades sem relacao.

### Regra de arquivos

Crie modulos pequenos, coesos e com responsabilidade unica: uma funcao principal
por arquivo e sem agrupar diversas funcoes independentes. Mantenha junto apenas o
que constitui uma unidade inseparavel exigida pelo framework ou pela linguagem,
como tipos/declaracoes relacionadas, modelos declarativos, constantes, configuracao
ou pontos de entrada. Nao fragmente codigo em arquivos artificiais sem coesao.
Nao refatore codigo legado nao relacionado apenas para impor a regra; aplique-a ao
escopo novo ou alterado.

## Seguranca, desempenho e qualidade

- Trate todo dado externo como nao confiavel: valide na fronteira e evite construir
  consultas, comandos ou markup de forma insegura.
- Verifique autenticacao, autorizacao e escopo do usuario/workspace em cada acesso
  a dados; nao confie em identificadores enviados pelo cliente como prova de acesso.
- Nunca exponha, registre ou inclua credenciais, tokens ou dados sensiveis em codigo,
  respostas, logs, testes, fixtures ou documentacao.
- Mantenha segredos em configuracao externa. Preserve as validacoes de producao,
  configuracao de cookies e CORS restrita ao necessario.
- Limite entradas, concorrencia, chamadas externas e trabalho caro quando pertinente;
  considere timeouts, transacoes, paginacao e consultas eficientes.
- Trate falhas explicitamente. Nao esconda erros com catches abrangentes, defaults
  silenciosos ou respostas que indiquem sucesso quando a operacao falhou.
- Adicione testes focados para o comportamento novo ou corrigido, incluindo
  autorizacao/isolamento e casos limite relevantes.
- Evite dependencias novas quando as ferramentas existentes forem suficientes.

## Verificacao do projeto

Para mudancas no backend, execute os comandos pertinentes em `backend`:

```powershell
uv run ruff check .
uv run ruff format --check .
uv run pytest
```

Para mudancas no frontend, execute ao menos a verificacao pertinente disponivel:

```powershell
npm run build
```

Prefira verificacoes direcionadas quando cobrirem a alteracao. Nao afirme que um
comando passou se nao foi executado; reporte explicitamente verificacoes indisponiveis
ou falhas preexistentes.
