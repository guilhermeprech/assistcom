# Auditoria e rastreabilidade da entrega 21 08

Base inspecionada: commit f02f06b. Fontes: `entrega 21-08.docx`,
`HISTORIAS_USUARIOS.md`, `REQUISITOS.md` e código em `src/`.
Os IDs RF do Word diferem dos RF históricos do Markdown; aqui RF significa o Word.

## Diagnóstico antes da implementação

| História ou requisito | Critérios e diagnóstico no código inicial | Plano de validação |
|---|---|---|
| HU01 Acessar como cuidador | Autenticação, rejeições e sessão sem segredo implementadas | Login válido, vazio, inválido e conta sem perfil |
| HU02 Manter paciente | Persistência e isolamento implementados; booleano aceito indevidamente como idade inteira | Criar, atualizar, rejeitar nome e idade inválidos, isolar contas |
| HU03 Vincular paciente antigo | Implementado | Paciente livre, ocupado, inexistente e cuidador já vinculado |
| HU04 Configurar mensagens / RF03, RF06 | Mensagem por gesto implementada; catálogo independente e seleção ausentes; tela antiga fora do menu | Cadastro, consulta, associação, campos vazios e isolamento |
| HU05 Comunicar / RF01, RF02, RF04 | Captura e gestos personalizados implementados; cinco gestos básicos ausentes; aviso de configuração ausente | Cinco poses, troca de gesto, gesto desconhecido, mensagem ausente |
| HU06 Encerrar | Reconhecimento libera recursos; cadastro de movimento não é encerrado pelo menu | Parar, reiniciar, fechar e sair com captura de cadastro ativa |
| HU07 Migrar | Backup e migração existentes; nova tabela de amostras exige regressão com banco legado | Idempotência, vínculos, mensagens e integridade |
| RF05 Áudio | Método lança NotImplementedError | Mensagem nova, repetição, falha e preservação do texto |
| RF07 Alterar associação | Persistência existente; reconhecimento mantém cache até reinício | Alterar durante captura, cancelar sem persistir |
| RF08 Falhas | Câmera indisponível tratada; sem orientação de enquadramento e detecção de iluminação | Sem mão, escuro, claro demais, desconhecido e recuperação |
| RNF01 Privacidade | Processamento local; imagens não são gravadas; amostras numéricas são persistidas por ação explícita | Teste de frame em memória e inspeção do fluxo; confirmar em hardware |
| RNF02 Acessibilidade | Fontes padrão sem mínimo definido; contraste sem política | Configuração de fontes em pixels e cores; inspeção visual pendente |
| RNF03 Usabilidade | Sem estudo com personas | Roteiro manual de tarefas, 80% sem ajuda e até 3 interações |
| RNF04 Transparência | Sem indicador textual contínuo e sem medição do prazo de 2 segundos | Indicador e feedback automático; prazo real exige hardware |

## Decisões de escopo

O Word não nomeia os cinco gestos. A hipótese de implementação é mão aberta,
punho fechado, um dedo, dois dedos e três dedos, mantendo nomes antigos no banco.
Gestos personalizados mantêm prioridade sobre a classificação básica.
O cadastro representa poses estáticas, não sequências temporais de movimento.

Os itens citados como evolução, sem história ou critério de aceite definido
(múltiplos pacientes, histórico, recuperação de senha, exportação e troca de vínculo),
não são convertidos em requisitos inventados. Cadastro de cuidador existente como
tela preliminar foi integrado na entrega de 27/11/2026.

## Evidências finais

Consultar `TESTES.md` para cenários executáveis, comando único e limites da automação.
A tabela acima preserva o diagnóstico inicial de `f02f06b`. Consulte o [relatório
de implementação](RELATORIO_IMPLEMENTACAO.md) para as mudanças posteriores e o
[relatório técnico final](Relatorio_Final_AssistCom.docx) para o estado da entrega.
O catálogo foi removido do código porque a tela atual salva as frases diretamente
nos gestos. Os critérios originais de RF03 e RF06 relacionados à seleção por lista
permanecem registrados como não atendidos no fluxo atual.
