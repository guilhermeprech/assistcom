# Manual de uso do AssistCom

## Preparar a conta e o paciente

Execute conforme o README. Em instalação vazia, use maria / 1234 para demonstração
ou clique em **Criar conta de cuidador**. Informe nome, usuário e senha; e-mail e
telefone são opcionais. Entre no login. Abra **Dados do paciente**, preencha nome,
idade e as informações assistenciais necessárias e salve. Não há login do paciente.
Se houver paciente antigo sem cuidador, uma conta sem paciente poderá selecioná-lo
e vinculá-lo, desde que o operador esteja autorizado a assumir o cadastro.

## Configurar mensagens

No menu, abra **Configurar mensagens**. Digite uma mensagem e clique em
**Cadastrar mensagem**. Selecione um gesto e um texto do catálogo, depois clique
em **Salvar associação**. Ao mudar o gesto, o texto associado é carregado.
**Cancelar alteração** recupera a associação salva. Cadastro de texto por si só
não altera o significado de um gesto. A alteração salva é utilizada na próxima
consulta durante a captura, sem precisar reiniciar a câmera.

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
uma voz em português caso necessário. Não há serviço de voz na nuvem.

## Cadastrar poses personalizadas

Abra **Gerenciar gestos** e **Adicionar**. Informe nome e mensagem, inicie a câmera
e capture dez amostras da pose com a mão detectada. Salve o movimento. O nome é
único por paciente. O reconhecimento compara as amostras antes dos gestos básicos.
O cadastro representa uma pose estática, sem reconhecimento de uma sequência de
movimentos. Em **Editar**, altere nome e mensagem; em **Excluir**, confirme para
remover o gesto e suas amostras. O catálogo preserva os textos já cadastrados.

## Encerrar

**Parar Câmera** libera a captura e interrompe o áudio. Fechar a janela também
encerra recursos. **Sair** fecha as janelas da sessão e retorna ao login, inclusive
captura aberta dentro do gerenciador. Fechar o menu encerra o programa.

## Problemas comuns

Câmera indisponível: confira permissão e se outro aplicativo está usando a webcam.
Modelo ausente: restaure `src/models/hand_landmarker.task`. Mensagem não
configurada: salve uma associação para o gesto. Gesto desconhecido: reposicione a
mão e confirme a pose. Falha de áudio: confira dependências, voz e saída de som;
a mensagem continua visual. Não há garantia de entrega de alertas de emergência.
