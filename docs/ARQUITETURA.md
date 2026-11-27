# Arquitetura do AssistCom

Aplicativo Python desktop com Tkinter, SQLite, OpenCV, MediaPipe e síntese local.
`main.py` inicializa banco, migra senhas, configura acessibilidade e controla a
transição login/menu. Não há servidor ou etapa de build compilado.

## Camadas

| Camada | Responsabilidade |
|---|---|
| views | Widgets, avisos, início/parada explícitos e agendamento do Tk |
| usuario_controller | Autenticação, contas, dados e vínculo do paciente |
| mensagem_controller | Catálogo por paciente, associação e validações |
| cadastro_gesto_controller | Poses personalizadas, persistência de amostras, edição e exclusão |
| comunicacao_controller | Consulta atualizada, texto de comunicação e deduplicação do áudio |
| gesto_controller | Coordena captura e carregamento de amostras |
| models/reconhecimento | Câmera, MediaPipe, desenho e classificação |
| models/gestos_basicos | Cinco regras de pose independentes do hardware |
| models/caracteristicas_gesto | Normalização e distância entre amostras |
| audio | Processo filho para fala local; polling, falha e cancelamento |
| database / seguranca | Esquema, migração e hash de senha |

## Fluxo

A view inicia a câmera, carrega amostras e agenda quadros com `after(30)`.
Cada quadro é lido e processado em memória. Média de luminosidade abaixo de 35 ou
acima de 245 gera orientação. O MediaPipe fornece 21 pontos de uma mão. A comparação
personalizada usa distância <=0,12; sem correspondência são aplicadas as regras
básicas. Ausência de mão ou pose desconhecida gera orientação. As amostras são
recarregadas a cada 0,5 segundo durante reconhecimento; mensagens são consultadas
em cada atualização da comunicação, para refletir associações salvas.

`SessaoComunicacao` conserva somente o último par gesto/texto e o erro de áudio.
Ao mudar a comunicação, solicita fala local sem bloquear a interface com a síntese.
`ReprodutorAudio` executa `python -m src.audio` com argumentos em lista, sem shell,
e consulta o processo em atualizações subsequentes. Parada encerra o processo filho.
A captura e o detector ainda são síncronos no ciclo do Tk: não há garantia de FPS
ou prazo máximo em hardware real. Falhas de áudio preservam a mensagem visual.

## Recursos e testes

Views de reconhecimento e cadastro liberam câmera, detector e callbacks ao fechar.
O menu percorre descendentes para fechar capturas antes de retornar ao login.
Os testes isolam banco e dispositivos; o adaptador de tela usa atributos estáveis.
Veja `TESTES.md` para limites, matriz e validação real pendente.
