# Arquitetura

## Organização

O aplicativo desktop usa separação entre interfaces, controladores e modelos.
O acesso SQL está concentrado em `database.py` e nos controladores de usuários e
mensagens. Não há servidor web, API remota ou serviço de autenticação externo.

```mermaid
flowchart TD
    A[main.py: inicialização] --> B[database.py: criação e migração]
    A --> C[usuario_controller: senhas e demonstração]
    A --> D[LoginView]
    D --> E[usuario_controller: autenticação]
    D --> F[PrincipalView]
    F --> G[DoenteView]
    F --> H[GestoView: mensagens]
    F --> I[ReconhecimentoView]
    G --> E
    H --> J[mensagem_controller]
    I --> J
    I --> K[GestoController]
    K --> L[Gesto: OpenCV e MediaPipe]
    E --> M[(SQLite local)]
    J --> M
```

## Inicialização e sessão

`main()` executa, nessa ordem, `criar_tabelas()`, `migrar_senhas_legadas()` e
`setup_inicial()`. Depois cria a janela Tk, instancia `Aplicacao` e entra no
ciclo de eventos. Falhas nessa preparação do banco ainda não têm uma tela
própria de recuperação.

`Aplicacao` troca o conteúdo da janela principal entre `LoginView` e
`PrincipalView`. A sessão é um dicionário em memória com `id`, `nome`, `login`
e `perfil='cuidador'`. Não é gravada para autenticação automática após reiniciar.
O ID é o do usuário cuidador, e não o do paciente.

A autenticação consulta `usuarios` com junção em `cuidadores`; registros sem esse
perfil não entram. O login tem espaços externos removidos; a senha é comparada
como digitada. Não há normalização para tornar os logins insensíveis a maiúsculas.

## Responsabilidades

| Componente | Responsabilidade |
|---|---|
| `Aplicacao` | Janela principal, sessão e troca de telas |
| `LoginView` | Coleta de credenciais e apresentação de falhas |
| `PrincipalView` | Menu, exigência de paciente e fechamento das janelas ao sair |
| `DoenteView` | Formulário, validação de nome/idade, carga e vínculo de paciente |
| `GestoView` | Seleção de um dos três gestos e edição da mensagem |
| `ReconhecimentoView` | Câmera na interface, agendamento e exibição da mensagem |
| `usuario_controller` | Cadastro de cuidador, autenticação, dados e vínculo do paciente |
| `mensagem_controller` | Validação dos gestos e persistência de suas mensagens |
| `GestoController` | Encaminhamento de início, processamento e parada ao modelo |
| `Gesto` | Captura OpenCV, detector MediaPipe e classificação por regras |
| `ErroCaptura` | Textos de estados de falha; não persiste ocorrências |
| `seguranca.py` | Geração e verificação dos hashes de senha |
| `database.py` | Caminho, conexões, esquema e migração |

`Usuario` contém nome e credenciais; `Cuidador` herda dele e acrescenta e-mail e
telefone. `Doente` é uma classe independente com dados do paciente, sem login ou
senha. O nome legado da classe não indica que o paciente seja uma conta.

## Dados e controle de acesso

O vínculo é resolvido por `_paciente_do_cuidador()`, a partir de
`cuidadores.usuario_id`. Os formulários do fluxo normal recebem o ID do cuidador
autenticado. Mensagens e dados assistenciais consultam o paciente desse vínculo.
Esses controladores são funções locais que confiam no ID recebido: não constituem
uma camada de autorização contra alguém com acesso ao código ou ao arquivo SQLite.

A associação de paciente usa transação com `BEGIN IMMEDIATE`, verifica a existência
dos registros e recusa vínculo quando uma das partes já está associada. A seleção
de pacientes sem cuidador mostra os cadastros disponíveis para associação local;
não há um processo externo para aprovar a responsabilidade pelo paciente.

O [modelo de dados](BANCO_DADOS.md) detalha tabelas, restrições e migração.

## Reconhecimento de imagem

1. `iniciar_captura()` verifica o arquivo do modelo e abre `cv2.VideoCapture(0)`.
2. Cria um `HandLandmarker` em modo `VIDEO`, com `num_hands=1` e limiares de
   detecção, presença e rastreamento configurados em `0.5`.
3. Cada quadro é lido, espelhado e convertido de BGR para RGB.
4. Um timestamp monotônico em milissegundos, sempre crescente, acompanha a imagem.
5. O detector encontra os pontos da mão, desenhados sobre a imagem de exibição.
6. O algoritmo compara a posição vertical das pontas e articulações dos quatro
   dedos, sem usar o polegar na decisão final.
7. A interface converte o quadro com Pillow/ImageTk e consulta a mensagem no mapa
   carregado do banco ao iniciar a câmera.

| Contagem dos quatro dedos | Resultado retornado |
|---|---|
| 4 | `Mao aberta` |
| 0 | `Punho fechado` |
| 3 | `Tres dedos` |
| 1 ou 2 | `Gesto nao reconhecido` |
| Sem mão detectada | `Nenhum gesto` |

O método `verificar_polegar()` calcula um valor, mas `interpretar_gesto()` não o
utiliza para diferenciar classes. O detector localiza a mão; as três classes são
definidas por regras do projeto, sem treinamento específico de classificação.

## Ciclo da câmera

`ReconhecimentoView` agenda a próxima atualização com `root.after(30, ...)`.
O processamento ocorre no mesmo ciclo da interface, sem thread separada. O tempo
real de um quadro inclui leitura, detecção e desenho, portanto o intervalo não
representa uma taxa garantida de atualização.

O início carrega uma cópia das mensagens em memória. Não há consulta SQL a cada
quadro; novas edições são aplicadas ao parar e iniciar a câmera.
`parar_camera()` cancela o agendamento pendente, libera câmera e detector e
redefine a interface. A saída pelo menu fecha as janelas da sessão e chama esse
encerramento nas janelas de reconhecimento.

## Código preliminar e limites

`CuidadorView` não está conectada ao menu e apenas confirma preenchimento.
Os métodos `cadastrar_gesto`, `alterar_gesto` e `excluir_gesto` do modelo alteram
atributos em memória; a gravação real das mensagens pertence a
`mensagem_controller`. `reproduzir_audio()` não está implementado.
A tabela de erros não é alimentada pela captura e o texto sobre iluminação não
corresponde a uma análise implementada.

Não há fila de eventos reconhecidos, confirmação temporal de um gesto, histórico,
seletor de câmera ou coordenação de várias janelas usando a mesma webcam.
