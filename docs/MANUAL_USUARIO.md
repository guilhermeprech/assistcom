# Manual de uso do AssistCom

## Preparar a conta e o paciente

Execute conforme o README. Em instalação vazia, use maria / 1234 para demonstração
ou clique em **Criar conta de cuidador**. Informe nome, usuário e senha; e-mail e
telefone são opcionais. Entre no login. Abra **Dados do paciente**, preencha nome,
idade e as informações assistenciais necessárias e salve. Não há login do paciente.
Se houver paciente antigo sem cuidador, uma conta sem paciente poderá selecioná-lo
e vinculá-lo, desde que o operador esteja autorizado a assumir o cadastro.

## Configurar frases

No menu, abra **Gestos e frases**. No seletor **Gesto**, escolha a pose que deseja
configurar. O campo **Frase falada** mostra o texto já salvo, se houver. Digite a
frase e clique em **Salvar**. Use **Voltar** ou `Esc` para sair sem gravar uma
edição. Ao mudar a seleção, a tela carrega os dados do gesto escolhido.

## Comunicar

Abra **Iniciar comunicação** e clique em **Iniciar Câmera**. O indicador informa
que a câmera está ativa e o processamento é local. Mantenha a mão visível, vertical
e iluminada. As poses básicas são mão aberta, punho fechado, um dedo (indicador),
dois dedos (indicador e médio) e três dedos (indicador, médio e anelar).
O polegar não participa dessas regras. A mensagem aparece e é falada uma vez
quando o gesto ou texto muda. Para repeti-la, retire a mão e apresente o gesto.

A ausência de associação mostra **Mensagem não configurada**. Sem mão ou pose
reconhecida, siga a orientação. Ajuste a iluminação quando solicitado. Avisos de
áudio não removem o texto. A síntese utiliza as vozes locais do sistema; instale
uma voz em português caso necessário. Entre as vozes em português instaladas, o
AssistCom dá preferência às identificadas como femininas e, no mesmo nível de
preferência, às de português brasileiro. Se nenhuma voz em português for
identificada, é usada a voz padrão do sintetizador.

## Cadastrar poses personalizadas

Em **Gestos e frases**, selecione **Novo movimento…**. Preencha **Nome do movimento**
e **Frase falada**, clique em **Iniciar câmera** e use **Capturar amostra** dez vezes
com a mão detectada. Clique em **Salvar**. O nome deve ser único por paciente.
O reconhecimento compara as amostras da pose estática antes dos gestos básicos.

Para editar, selecione a pose cadastrada, altere seu nome ou frase e clique em
**Salvar**. Para removê-la junto com suas amostras, use **Excluir gesto** e confirme.
Nos gestos básicos, apenas a frase pode ser editada.

## Encerrar

**Parar Câmera** libera a captura e interrompe o áudio. **Voltar** ou `Esc` retorna
à tela anterior e encerra a captura ativa. No menu, **Sair** encerra a sessão do
cuidador e retorna ao login. Fechar a janela principal encerra o aplicativo.

## Problemas comuns

Câmera indisponível: confira permissão e se outro aplicativo está usando a webcam.
Modelo ausente: restaure `src/models/hand_landmarker.task`. Mensagem não
configurada: salve uma associação para o gesto. Gesto desconhecido: reposicione a
mão e confirme a pose. Falha de áudio: confira dependências, voz e saída de som;
a mensagem continua visual. Não há garantia de entrega de alertas de emergência.
