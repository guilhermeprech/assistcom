# Manual de uso

## Preparação

Instale o aplicativo conforme o [README](../README.md). Tenha uma webcam disponível
e o arquivo `src/models/hand_landmarker.task`. O cuidador deve preparar o
computador e a câmera para o paciente. O paciente não precisa digitar credenciais.

## 1. Login do cuidador

Informe usuário e senha e clique em **Entrar**, ou pressione Enter. Campos vazios
produzem um aviso. Uma combinação inválida não abre o menu. A senha é ocultada no
campo e apagada após a tentativa de autenticação realizada no banco.

Em banco novo, use `maria` / `1234`. João é o paciente de demonstração e não tem
conta. Em banco já utilizado, o acesso depende das contas de cuidador existentes.
Ainda não há cadastro de novas contas ou recuperação de senha pela interface.

## 2. Dados do paciente

O menu apresenta **Dados do paciente**. A tela carrega os dados do paciente
vinculado à conta; se não houver vínculo, permite cadastrar um novo paciente.

| Campo | Preenchimento |
|---|---|
| Nome | Obrigatório; não pode conter apenas espaços |
| Idade | Obrigatória na tela; inteiro igual ou maior que zero |
| Diagnóstico | Texto opcional |
| Necessidades | Texto opcional |
| Alergias | Texto opcional |
| Medicações | Texto opcional |
| Observações | Texto opcional, com várias linhas |

Clique em **Salvar**. O primeiro salvamento cria o paciente e o vínculo com o
cuidador. Os salvamentos seguintes atualizam esse cadastro. Fechar sem salvar
não grava as mudanças feitas nos campos.

Se a conta não tiver paciente e existirem cadastros sem cuidador, aparece a opção
**Vincular paciente existente**. Selecione o cadastro correto e clique no botão.
A associação ocorre imediatamente e os dados são carregados. Cadastros já
vinculados a outra conta não ficam disponíveis. Confirme a identidade do paciente
antes de associá-lo; não há troca de vínculo pela interface.

Ao tentar configurar mensagens ou iniciar comunicação sem paciente, o sistema
orienta o cuidador e abre a tela de cadastro.

## 3. Configurar mensagens

Abra **Configurar mensagens**, escolha um gesto, digite o texto e clique em
**Salvar mensagem**. A mensagem não pode estar vazia. Ao selecionar um gesto,
a tela carrega o texto salvo para ele. Salvar novamente substitui esse texto.

| Gesto disponível | Exemplo de mensagem a combinar com o paciente |
|---|---|
| `Mao aberta` | Preciso de água |
| `Punho fechado` | Preciso de ajuda |
| `Tres dedos` | Quero mudar de posição |

Os nomes sem acentos na seleção correspondem às chaves usadas no reconhecimento.
As mensagens de exemplo não são criadas automaticamente. Defina o significado
com o paciente. Há uma mensagem por gesto para cada paciente.

## 4. Iniciar comunicação

Abra **Iniciar comunicação** e clique em **Iniciar Câmera**. A janela mostra o
vídeo espelhado, pontos e conexões da mão, o gesto identificado e a mensagem
associada. A captura começa somente após esse clique.

O detector processa uma mão. Mantenha-a visível, aproximadamente na vertical,
com os dedos distinguíveis na imagem. Rotação, oclusão e dificuldade para estender
os dedos podem alterar a classificação. O polegar não diferencia os três gestos.

Se o gesto reconhecido não tiver mensagem, a tela exibe **Mensagem não configurada**.
Sem gesto válido, mostra a espera pelo reconhecimento. As mensagens são carregadas
ao iniciar a câmera: após editar uma mensagem, pare e inicie a câmera novamente.

Clique em **Parar Câmera** para liberar a webcam. Fechar a janela também encerra
a captura. Use uma janela de reconhecimento por vez; não há controle central de
compartilhamento da webcam entre várias janelas.

## 5. Sair

O botão **Sair** do menu fecha as janelas da sessão, encerra a captura das janelas
de reconhecimento e retorna ao login. Dados e mensagens já salvos permanecem no
banco. Há também o fechamento normal do aplicativo pelo sistema operacional.

## Problemas comuns

| Situação | O que verificar |
|---|---|
| `maria` não entra | Em banco existente a conta não é recriada; confira se há esse cuidador e se a senha foi alterada |
| `joao` ou `teste` não entram | O acesso atual exige perfil de cuidador |
| Paciente antigo não aparece nos campos | Sem vínculo, selecione o cadastro existente na tela de dados |
| Erro de acesso ao banco | Verifique permissão de leitura e escrita na pasta do projeto e se outro processo mantém uma transação aberta |
| Modelo não encontrado | Confira o arquivo e o caminho indicados na mensagem de erro |
| Câmera indisponível | Verifique conexão, permissão de câmera, uso por outro aplicativo e disponibilidade da câmera padrão |
| Erro ao capturar imagem | Pare a captura e verifique conexão e disponibilidade da webcam |
| Gesto classificado incorretamente | Reposicione a mão; o algoritmo usa regras simples de posição dos dedos |
| Mensagem antiga na câmera | Pare e inicie a câmera para recarregar os textos salvos |
| Erro relacionado a `PIL` | Instale Pillow no mesmo ambiente Python usado para executar o projeto |

O aplicativo usa a câmera de índice `0`; não há seletor de câmera na interface.
Não há diagnóstico automático de iluminação, mesmo existindo um método com essa
mensagem no código.
