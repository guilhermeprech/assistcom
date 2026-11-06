# Requisitos e estado da implementação

## Objetivo e atores

Apoiar a comunicação por gestos de pessoas com dificuldades de fala e locomoção.
O **cuidador** autentica e configura o aplicativo. O **paciente** possui um cadastro
assistencial e usa os gestos, sem conta própria. A versão atual é um aplicativo
local para demonstração acadêmica.

## Requisitos funcionais implementados

| ID | Requisito | Comportamento atual |
|---|---|---|
| RF01 | Autenticar cuidador | Valida login e senha no banco e exige registro em `cuidadores` |
| RF02 | Manter sessão | Guarda ID, nome, login e perfil em memória e abre o menu |
| RF03 | Cadastrar paciente | Salva nome, idade e informações assistenciais sem criar credenciais |
| RF04 | Editar paciente | Carrega e atualiza o cadastro vinculado ao cuidador |
| RF05 | Vincular cadastro existente | Associa paciente sem cuidador a uma conta que ainda não tem paciente |
| RF06 | Configurar mensagens | Salva ou substitui uma mensagem por gesto e por paciente |
| RF07 | Iniciar captura | Abre a câmera padrão e o detector de uma mão após ação do usuário |
| RF08 | Identificar gestos | Classifica mão aberta, punho fechado e três dedos |
| RF09 | Exibir comunicação | Mostra vídeo, pontos da mão, gesto e mensagem configurada |
| RF10 | Informar ausência de configuração | Exibe aviso quando o gesto identificado não tem mensagem |
| RF11 | Encerrar captura | Libera câmera e detector ao parar, fechar sua janela ou sair pelo menu |
| RF12 | Encerrar sessão | Fecha janelas da sessão e retorna ao login pelo botão Sair |
| RF13 | Inicializar demonstração | Cria Maria e João vinculados somente quando não há usuários nem pacientes |
| RF14 | Migrar banco antigo | Preserva cadastros e referências, cria backup e separa paciente de credenciais |
| RF15 | Migrar senhas antigas | Converte valores sem o prefixo de hash para PBKDF2-SHA256 |

## Regras de negócio

- RN01: apenas contas com perfil de cuidador autenticam; paciente não herda `Usuario`.
- RN02: cada cuidador possui no máximo um paciente, e cada paciente no máximo um cuidador.
- RN03: um paciente pode permanecer sem cuidador após a migração.
- RN04: dados e mensagens são resolvidos pelo ID do cuidador informado à camada de controle.
- RN05: uma conta com paciente não pode vincular outro; paciente já vinculado não pode ser associado a outra conta.
- RN06: na tela de dados, nome e idade são obrigatórios; idade é inteira e não negativa.
- RN07: mensagens aceitam somente os três nomes de gestos definidos em `GESTOS` e texto não vazio.
- RN08: configurar mensagens e abrir comunicação pelo menu exige paciente vinculado.
- RN09: alterar mensagem para o mesmo par paciente/gesto atualiza o registro existente.
- RN10: textos de mensagens são recarregados ao iniciar a câmera, sem atualização contínua durante a captura.
- RN11: dados demonstrativos não sobrescrevem bancos já utilizados.

## Características técnicas implementadas

| ID | Característica | Evidência no código |
|---|---|---|
| RT01 | Persistência local | SQLite em caminho definido a partir da localização de `database.py` |
| RT02 | Proteção das senhas | Salt individual, PBKDF2-SHA256 com 600.000 iterações e comparação com `hmac.compare_digest` |
| RT03 | Consultas parametrizadas | Valores de cadastro, autenticação e mensagens enviados por parâmetros SQL |
| RT04 | Integridade de vínculos | Chaves estrangeiras habilitadas nas conexões e verificação na migração |
| RT05 | Processamento local de imagem | OpenCV e MediaPipe; não há rotina de upload ou gravação de vídeo |
| RT06 | Atualização pelo ciclo do Tk | Agendamento da próxima captura com `after(30, ...)`; não garante 30 FPS nem ausência de bloqueio |
| RT07 | Recursos liberados | Tratamento de falhas de inicialização, parada da captura e fechamento da janela |

## Funcionalidades parciais e pendentes

| Item | Estado atual |
|---|---|
| Cadastro de novas contas de cuidador | Persistência no controlador; interface preliminar sem integração nem gravação |
| Edição de dados do cuidador | Sem fluxo funcional no menu |
| Áudio da mensagem | `reproduzir_audio()` lança `NotImplementedError` |
| Treinamento e cadastro de novos gestos | Não implementados; a interface configura mensagens para gestos fixos |
| Exclusão persistente de gestos ou mensagens | Sem operação na interface; métodos do modelo apenas alteram atributos em memória |
| Histórico de comunicação e auditoria | Não implementados |
| Registro automático de erros de captura | Tabela existe, mas não há gravação pelo fluxo atual |
| Identificação de iluminação inadequada | Método de mensagem existe, sem análise de imagem correspondente |
| Vários pacientes por cuidador ou vários cuidadores por paciente | Não suportados |
| Troca de vínculo, exclusão e exportação pela interface | Não implementadas |
| Recuperação e alteração de senha pela interface | Não implementadas |
| Seleção de câmera e controle de múltiplas capturas | Não implementados |
| Acessibilidade e reconhecimento para diferentes condições motoras | Exigem avaliação e evolução; não há validação registrada na suíte |

Os requisitos implementados descrevem o comportamento do código; a cobertura
verificada e os passos de avaliação manual estão em [TESTES.md](TESTES.md).
