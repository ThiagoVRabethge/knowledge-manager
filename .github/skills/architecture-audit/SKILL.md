---
name: architecture-audit
description: Audit a proposed or completed change for layer boundaries, modularity, dependency direction, and consistency with this repository.
---

# Auditoria de arquitetura

Use esta skill apos a implementacao e antes de concluir a tarefa.

1. Compare a mudanca com os criterios de aceite e o plano. Confirme se cada
   responsabilidade esta na camada apropriada.
2. No backend, verifique os limites entre HTTP (`routes`), coordenacao
   (`controllers`), casos de uso (`services`), persistencia (`repositories`),
   contratos (`schemas`), dominio (`domain`) e infraestrutura (`infra`).
   Confirme que dominio e casos de uso nao ganharam dependencias indevidas de
   transporte ou persistencia.
3. No frontend, verifique se componentes, paginas, hooks, contexts, lib e servicos
   mantem responsabilidades coerentes e se chamadas HTTP estao na camada apropriada.
4. Confirme a modularidade: uma funcao principal por arquivo, sem modulos novos
   que agrupem funcoes independentes; arquivos pequenos, coesos e nao fragmentados
   artificialmente. Respeite os pontos de entrada, configuracoes e modelos
   declarativos existentes.
5. Verifique consistencia dos contratos entre camadas, uso de padroes existentes,
   migracoes compativeis com SQLite e PostgreSQL e atualizacao de documentacao
   diretamente afetada.
6. Reporte cada desvio introduzido com evidencia e impacto. Corrija os desvios
   causados pela mudanca sem ampliar para refatoracao de legado nao relacionado.
   Diferencie achados da mudanca de problemas preexistentes.

Conclua com achados ou informe que nao encontrou desvios relevantes; nao confunda
conformidade arquitetural com prova de seguranca ou desempenho.
