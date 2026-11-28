# Histórias de usuários e critérios de aceitação

Fontes: histórias existentes e `entrega 21-08.docx`. Os IDs HU são do repositório;
os IDs RF abaixo são do Word. A matriz preserva o diagnóstico anterior às mudanças.

## HU01 Acessar como cuidador

Como cuidador, quero entrar na conta para configurar a comunicação.
Credenciais válidas abrem o menu; vazias, inválidas e contas sem perfil não
abrem sessão. A sessão contém somente ID, nome, login e perfil. O paciente não
possui credenciais. O login também permite cadastrar nome, usuário e senha de uma
nova conta; duplicatas e campos obrigatórios vazios são rejeitados.

## HU02 Manter o paciente

Como cuidador, quero cadastrar e atualizar os dados do paciente sem criar conta.
Nome e idade inteira não negativa são obrigatórios. Nome, idade, diagnóstico,
necessidades, alergias, medicações e observações persistem. O primeiro salvamento
cria o vínculo; o seguinte atualiza o mesmo paciente. Contas consultam seu vínculo.

## HU03 Reaproveitar paciente antigo

Como cuidador sem paciente, quero vincular um cadastro livre preservando seus dados.
Pacientes sem cuidador aparecem na seleção. Vincular carrega seus dados e mantém
mensagens. Paciente ocupado, inexistente e cuidador já vinculado são rejeitados.
A autorização para assumir o cadastro é responsabilidade do operador local.

## HU04 Definir mensagens dos gestos

Como cuidador, quero adaptar os significados dos gestos à rotina do paciente.
É necessário paciente. A configuração oferece os cinco gestos básicos e os
personalizados existentes. Mensagens vazias são rejeitadas. É possível cadastrar
texto independentemente do gesto, consultar o catálogo e selecionar a mensagem.
O salvamento mantém uma associação por par paciente/gesto. Cancelar preserva a
associação anterior. O catálogo é isolado por paciente.

Na implementação atual, **Gestos e frases** permite editar a frase diretamente e
sair sem salvar. O cadastro independente e a seleção pela lista do catálogo são
critérios originais da história. O catálogo foi removido do código após a mudança
para a edição direta da frase por gesto.

## HU05 Comunicar uma necessidade

Como paciente, quero realizar um gesto diante da câmera e comunicar minha mensagem.
A câmera é iniciada por ação explícita. Vídeo, pontos da mão, gesto e mensagem
aparecem. Gesto válido sem configuração gera aviso. Ausência de mão, iluminação
inadequada e pose desconhecida geram orientação, sem mensagem de outro gesto.
As cinco poses básicas e poses personalizadas são reconhecidas. Mudança de gesto
ou associação atualiza texto e áudio sem reiniciar a câmera. Áudio não se repete
em cada quadro; uma nova apresentação após ausência de gesto pode repeti-lo.
Falha na síntese mantém o texto e informa o problema.

## HU06 Parar e sair

Como cuidador, quero encerrar captura e sessão. Parar a câmera ou sair da tela de
captura libera câmera, detector, agendamentos e áudio quando aplicável. É possível
reiniciar a captura. **Voltar** e `Esc` retornam à tela anterior. **Sair** no menu
encerra a sessão e retorna ao login. Fechar a janela principal encerra o aplicativo.
Dados salvos permanecem.

## HU07 Atualizar sem perder cadastros

Como responsável pela instalação, quero migrar o banco antigo preservando dados.
A migração cria backup, mantém IDs, informações e vínculos; remove credenciais
exclusivas de pacientes. Inicialização repetida preserva os gestos, suas frases e amostras.

## Histórias da entrega 21 08

| ID | Como pessoa ou cuidador quero | Aceite resumido |
|---|---|---|
| RF01 | Capturar a mão com webcam | Início explícito, indicador ativo, quadros disponíveis e aviso de indisponibilidade |
| RF02 | Reconhecer cinco gestos | Reconhecer cada pose, atualizar ao trocar e avisar pose desconhecida |
| RF03 | Associar gesto a mensagem | Salvar seleção, consultar associação e rejeitar seleção incompleta |
| RF04 | Ver a mensagem correspondente | Exibir, trocar corretamente e não mostrar mensagem errada sem gesto válido |
| RF05 | Ouvir a mensagem | Falar texto correspondente, mudar áudio e manter texto em falha de áudio |
| RF06 | Cadastrar mensagens | Salvar texto válido, listar para seleção e rejeitar vazio |
| RF07 | Alterar associação | Substituir, reconhecer com novo texto e preservar associação ao cancelar |
| RF08 | Entender falhas | Avisar desconhecido, orientar captura e recuperar após correção |

O Gherkin completo e executável está em `../tests/features/assistcom.feature`.
Os critérios não funcionais mensuráveis e as avaliações pendentes estão em `TESTES.md`.
