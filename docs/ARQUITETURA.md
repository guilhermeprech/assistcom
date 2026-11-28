# Arquitetura do AssistCom

Aplicativo Python desktop com Tkinter, SQLite, OpenCV, MediaPipe e síntese local.
`main.py` inicializa banco, migra senhas, configura acessibilidade e controla a
navegação em uma única janela pela classe `Aplicacao`. Não há servidor ou etapa de build compilado.

## Camadas

| Camada | Responsabilidade |
|---|---|
| views | Widgets, avisos, tema compartilhado, prévia adaptável e agendamento do Tk |
| views/configurar_gestos_view | Edição de frases dos gestos básicos e cadastro, edição e exclusão de poses personalizadas |
| usuario_controller | Autenticação, contas, dados e vínculo do paciente |
| mensagem_controller | Frase por paciente e gesto, associação e validações |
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

Ao trocar de tela, voltar ou fechar o aplicativo, `Aplicacao` chama `ao_deixar` da
tela atual antes de destruir seus widgets. Reconhecimento e cadastro usam esse
gancho para liberar câmera, detector e agendamentos. No reconhecimento, o mesmo
fluxo cancela a reprodução de áudio. O histórico é limpo ao entrar ou sair da sessão.

A tela **Gestos e frases** edita a frase armazenada diretamente no registro do
gesto. Consulte [Testes](TESTES.md) para a cobertura e os limites da verificação.
