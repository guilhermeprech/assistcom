# Mapa do código

| Arquivo ou pasta | Responsabilidade |
|---|---|
| ../main.py | Inicialização do banco, histórico de navegação em janela única e limpeza de recursos |
| database.py | Conexões, esquema e migração SQLite |
| seguranca.py | Hash e verificação de senhas |
| audio.py | Síntese local em processo separado, seleção de voz e cancelamento |
| controllers/usuario_controller.py | Contas, autenticação, paciente e vínculo |
| controllers/mensagem_controller.py | Frases associadas a gestos por paciente |
| controllers/cadastro_gesto_controller.py | CRUD de poses e persistência de amostras |
| controllers/gesto_controller.py | Captura e carregamento de poses |
| controllers/comunicacao_controller.py | Texto, consulta atualizada e deduplicação do áudio |
| models/gestos_basicos.py | Cinco poses básicas |
| models/caracteristicas_gesto.py | Normalização e comparação de amostras |
| models/reconhecimento.py | Webcam, MediaPipe e feedback de captura |
| models/hand_landmarker.task | Modelo MediaPipe incluído no repositório |
| views/ | Interface e ciclo de captura via after |
| views/acessibilidade.py | Tema, marca, foco, fontes e rolagem dos formulários |
| views/configurar_gestos_view.py | Cadastro e edição de poses e frases na tela integrada |
| views/previa_camera.py | Prévia com tamanho e distribuição de controles adaptáveis |

Instalação e execução estão no [README](../README.md). Rastreabilidade e roteiro
manual ficam em [docs/TESTES.md](../docs/TESTES.md). Não há compilação prévia.
