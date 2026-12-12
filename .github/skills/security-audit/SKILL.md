---
name: security-audit
description: Audit code changes and affected flows for information-security risks, especially authorization and user/workspace data isolation.
---

# Auditoria de seguranca

Use esta skill apos a implementacao para revisar a mudanca e os fluxos diretamente
afetados. Priorize falhas exploraveis e impacto em confidencialidade, integridade
e disponibilidade. Esta revisao reduz riscos, mas nao garante seguranca absoluta.

1. Trace entradas nao confiaveis desde a fronteira ate o uso. Verifique validacao,
   normalizacao, consultas, serializacao e codificacao de saidas.
2. Confirme autenticacao e autorizacao no servidor para cada operacao. Verifique
   propriedade e escopo de usuario/workspace em leituras, alteracoes, exclusoes,
   exports, backlinks e recursos relacionados; IDs do cliente nao concedem acesso.
3. Procure exposicao ou armazenamento incorreto de credenciais, tokens, cookies,
   dados pessoais, conteudo privado, mensagens de erro e logs. Confirme que segredos
   permanecem fora do repositorio e que configuracoes de producao nao aceitam
   defaults inseguros.
4. Avalie riscos aplicaveis a API e interface: injecao, acesso indevido a objetos,
   CORS/CSRF, sessoes e cookies, validacao de URLs/arquivos, XSS, dependencias e
   integracoes externas. Nao aplique categorias sem relacao com o fluxo.
5. Considere abuso de recursos e disponibilidade: payloads excessivos, consultas
   caras, falta de paginacao/limites/timeouts, concorrencia e tentativas repetidas.
   Confira que falhas externas nao resultem em gravacoes parciais ou respostas de
   sucesso falsas.
6. Examine testes relevantes para confirmar os limites de autorizacao, isolamento
   e casos de falha. Adicione testes focados para vulnerabilidades corrigidas;
   nao trate testes existentes como prova suficiente por si so.
7. Reporte achados com severidade, arquivo/fluxo afetado, impacto e correcao
   recomendada. Priorize primeiro riscos introduzidos pela alteracao e separe-os
   claramente de problemas preexistentes. Se nao houver achados, declare o escopo
   revisado e as limitacoes, sem afirmar ausencia absoluta de vulnerabilidades.

Nao execute testes contra sistemas externos ou dados reais. Use apenas o escopo e
as ferramentas locais autorizados para a tarefa.
