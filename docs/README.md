# Documentação do projeto

Esta documentação descreve a implementação atual do sistema de comunicação por
gestos. O termo **paciente** corresponde aos nomes `Doente` e `doentes` usados no
código e no banco. Somente o cuidador possui credenciais de acesso.

| Documento | Conteúdo |
|---|---|
| [Apresentação e instalação](../README.md) | Objetivo, dependências, execução e demonstração |
| [Manual de uso](MANUAL_USUARIO.md) | Telas, configuração de mensagens e problemas comuns |
| [Requisitos](REQUISITOS.md) | Funcionalidades implementadas, regras e pendências |
| [Histórias de usuários](HISTORIAS_USUARIOS.md) | Necessidades atendidas e critérios de aceitação |
| [Arquitetura](ARQUITETURA.md) | Componentes, classes e fluxo de processamento |
| [Banco de dados](BANCO_DADOS.md) | Tabelas, vínculos, persistência e migração |
| [Ética e privacidade](ETHICS_BY_DESIGN.md) | Proteções atuais, acessibilidade e limites |
| [Testes](TESTES.md) | Cobertura automatizada e roteiro manual |
| [Matriz de rastreabilidade](MATRIZ_RASTREABILIDADE.md) | Diagnóstico inicial e critérios confrontados com o código |
| [Relatório de implementação](RELATORIO_IMPLEMENTACAO.md) | Lacunas corrigidas, arquivos alterados e limitações |
| [BDD executável](../tests/features/assistcom.feature) | Cenários Gherkin em português |
| [Mapa do código](../src/README.md) | Responsabilidades e pontos de entrada |
| [Colaboração](../CONTRIBUTING.md) | Regras de trabalho da equipe |

Os registros de autoria e responsabilidades iniciais estão em [equipe/](equipe/).
O relatório em `output/pdf/` é um artefato separado e pode retratar uma versão
anterior. Os documentos Markdown devem acompanhar mudanças nas funcionalidades.
