---
name: request-understanding
description: Clarify a software request, its users, acceptance criteria, constraints, and edge cases before planning implementation.
---

# Compreensao da solicitacao

Use esta skill antes de planejar qualquer mudanca de software.

1. Reescreva o objetivo como um resultado observavel para o usuario, sem antecipar
   uma solucao antes de entender o problema.
2. Identifique atores, fluxos afetados, entradas, saidas, estados e comportamento
   atual que deve ser preservado.
3. Extraia criterios de aceite verificaveis e casos limite, incluindo erros,
   autorizacao, isolamento de dados e concorrencia quando aplicavel.
4. Registre restricoes de produto, arquitetura, compatibilidade, desempenho e
   seguranca. Consulte a documentacao e o codigo do repositorio para confirmar
   convencoes antes de inferir requisitos tecnicos.
5. Separe fatos confirmados de suposicoes. Se uma ambiguidade mudar materialmente
   o comportamento, a seguranca ou o escopo, solicite esclarecimento antes de
   implementar. Caso contrario, declare a suposicao mais conservadora.
6. Produza um resumo curto com objetivo, criterios de aceite, restricoes,
   perguntas em aberto e riscos iniciais para alimentar o planejamento.

Nao transforme a compreensao em uma proposta extensa nem altere arquivos nesta
etapa. Preserve a prioridade do projeto: seguranca da informacao, tempo de resposta,
escalabilidade e boas praticas.
