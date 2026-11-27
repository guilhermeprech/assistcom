#language: pt
Funcionalidade: Comunicação assistida por gestos
  O cuidador configura a comunicação e o paciente utiliza a câmera local.

  @HU01
  Cenário: Autenticar um cuidador sem expor a senha na sessão
    Dado um cuidador com paciente cadastrado
    Quando entrar com usuário "ana" e senha "segredo"
    Então a sessão deverá pertencer à cuidadora Ana e não conter segredos

  @HU01
  Esquema do Cenário: Rejeitar credenciais inválidas
    Dado um cuidador com paciente cadastrado
    Quando entrar com usuário "<usuario>" e senha "<senha>"
    Então nenhuma sessão deverá ser aberta
    Exemplos:
      | usuario | senha   |
      | ana     | errada  |
      |         | segredo |
      | ana     |         |
      | ausente | segredo |

  @HU02
  Cenário: Atualizar o paciente sem criar conta para ele
    Dado um cuidador com paciente cadastrado
    Quando atualizar o paciente para "João Silva" com idade 66
    Então os dados atualizados deverão persistir sem criar outro usuário
    E outro cuidador não deverá consultar esse paciente

  @HU03
  Cenário: Vincular um cadastro livre preservando suas mensagens
    Dado um paciente antigo sem cuidador com mensagem salva
    Quando a cuidadora Bia vincular esse paciente
    Então seus dados e mensagens deverão permanecer disponíveis

  @HU03
  Cenário: Impedir que outro cuidador assuma um paciente ocupado
    Dado um cuidador com paciente cadastrado
    Quando a cuidadora Bia tentar vincular o paciente de Ana
    Então o vínculo deverá ser rejeitado sem alterar o responsável

  @HU04 @RF03 @RF06
  Cenário: Cadastrar e selecionar uma mensagem personalizada
    Dado um cuidador com paciente cadastrado
    Quando cadastrar "Preciso de água" no catálogo e associar a "Mao aberta"
    Então a mensagem deverá estar no catálogo e na configuração do gesto

  @RF06
  Cenário: Rejeitar mensagem vazia
    Dado um cuidador com paciente cadastrado
    Quando tentar cadastrar uma mensagem vazia
    Então nenhum registro de mensagem deverá ser criado

  @HU05 @RF01 @RF02 @RF04 @RNF01
  Esquema do Cenário: Reconhecer cada um dos cinco gestos e exibir sua mensagem
    Dado uma câmera simulada com <dedos> dedos estendidos
    E a mensagem "Preciso de ajuda" associada ao gesto "<gesto>"
    Quando processar o quadro e comunicar o gesto
    Então o gesto reconhecido deverá ser "<gesto>"
    E o texto e o áudio deverão corresponder a "Preciso de ajuda"
    Exemplos:
      | dedos | gesto         |
      | 4     | Mao aberta    |
      | 0     | Punho fechado |
      | 1     | Um dedo       |
      | 2     | Dois dedos    |
      | 3     | Tres dedos    |

  @RF04
  Cenário: Informar gesto sem associação
    Dado um cuidador com paciente cadastrado
    Quando comunicar "Mao aberta" sem mensagem configurada
    Então deverá informar "Mensagem não configurada" sem produzir áudio

  @RF05
  Cenário: Preservar a mensagem visual quando a síntese falhar
    Dado a mensagem "Preciso de água" associada ao gesto "Mao aberta"
    E um sintetizador de áudio indisponível
    Quando comunicar o gesto "Mao aberta"
    Então o texto deverá permanecer visível com aviso de falha de áudio

  @RF05 @RF07
  Cenário: Atualizar a associação durante a captura sem repetir áudio por quadro
    Dado a mensagem "Preciso de água" associada ao gesto "Mao aberta"
    Quando comunicar duas vezes o gesto e alterar sua mensagem para "Estou com frio"
    Então a nova mensagem deverá ser exibida e falada uma única vez

  @RF07
  Cenário: Cancelar uma alteração sem salvar
    Dado a mensagem "Preciso de água" associada ao gesto "Mao aberta"
    Quando selecionar outra mensagem e cancelar a alteração
    Então a associação anterior deverá permanecer no banco

  @RF08
  Cenário: Orientar quando a mão estiver fora do enquadramento
    Dado uma câmera simulada sem mão visível
    Quando processar o quadro
    Então deverá orientar a posicionar a mão na câmera

  @RF08
  Esquema do Cenário: Detectar iluminação inadequada e permitir nova tentativa
    Dado uma câmera simulada com luminosidade <luz>
    Quando processar o quadro
    Então deverá orientar a ajustar a iluminação
    E após corrigir a iluminação o reconhecimento deverá funcionar
    Exemplos:
      | luz |
      | 0   |
      | 255 |

  @RF01 @RF08
  Cenário: Informar falha de leitura da câmera
    Dado uma câmera simulada que falha ao ler
    Quando tentar processar o quadro
    Então deverá informar a falha de captura

  @HU06
  Cenário: Encerrar os recursos da captura
    Dado uma câmera simulada com 4 dedos estendidos
    Quando parar a captura duas vezes
    Então a câmera e o detector deverão ser liberados uma única vez

  @HU07
  Cenário: Repetir a inicialização preservando associações
    Dado a mensagem "Preciso de água" associada ao gesto "Mao aberta"
    Quando repetir a inicialização do banco
    Então a associação anterior deverá permanecer no banco
