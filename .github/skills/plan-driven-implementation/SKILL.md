---
name: plan-driven-implementation
description: Implement an agreed software plan with focused changes, tests, and explicit error handling in this repository.
---

# Implementacao orientada ao plano

Use esta skill somente apos a compreensao e o planejamento da solicitacao.

1. Siga os criterios de aceite e a sequencia acordados. Se o codigo revelar uma
   premissa incorreta ou exigir uma decisao de escopo, pare e esclareca antes de
   ampliar a mudanca.
2. Leia o contexto integral dos arquivos que vai alterar e integre mudancas
   existentes. Faca alteracoes cirurgicas; nao reverta trabalho alheio nem
   refatore codigo legado nao relacionado.
3. Preserve a arquitetura em camadas e crie unidades coesas: uma funcao principal
   por arquivo, sem agrupar funcoes independentes. Mantenha tipos, validacao e
   contratos consistentes entre as camadas.
4. Implemente autorizacao no servidor e confirme o escopo de usuario/workspace
   antes de ler ou alterar dados. Valide entradas, proteja segredos e trate falhas
   explicitamente; nao use sucesso falso nem captura abrangente de excecoes.
5. Considere limites de recursos, timeouts e eficiencia de consultas/chamadas
   externas para preservar tempo de resposta e escalabilidade.
6. Adicione ou atualize testes focados que falhariam sem a mudanca, com cobertura
   dos casos limite e de seguranca pertinentes. Atualize documentacao diretamente
   afetada.
7. Execute as verificacoes apropriadas ao escopo, corrija problemas introduzidos
   e reporte os comandos executados, resultados e limitacoes sem alegar validacoes
   que nao ocorreram.

Nao considere a implementacao concluida ate passar pelas auditorias de arquitetura
e seguranca definidas no fluxo do repositorio.
