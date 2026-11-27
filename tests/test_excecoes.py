from contextlib import closing
from types import SimpleNamespace
from unittest.mock import Mock, patch
import sqlite3

import pytest

from src import database
from src.audio import ReprodutorAudio, falar
from src.controllers import usuario_controller as usuarios
from src.controllers import mensagem_controller as mensagens
from src.controllers import cadastro_gesto_controller as cadastro
from src.controllers.comunicacao_controller import SessaoComunicacao
from src.models.reconhecimento import Gesto
from src.models.caracteristicas_gesto import normalizar_landmarks
from src.models.gestos_basicos import classificar_pose
from src.models.cuidador import Cuidador
from src.models.doente import Doente
from conftest import pontos_pose


@pytest.mark.parametrize('nome,idade', [('', 20), ('  ', 20), ('João', -1), ('João', '20'), ('João', True)])
def test_paciente_invalido_nao_altera_dados(ambiente, nome, idade):
    with pytest.raises(ValueError):
        usuarios.salvar_dados_doente(ambiente.ana, nome, idade, '', '', '', '', '')
    assert usuarios.buscar_dados_doente(ambiente.ana)[:2] == ('Paciente', 65)


def test_catalogo_isolado_e_validacao_de_associacoes(ambiente):
    usuarios.cadastrar_doente(Doente('Outro', idade=50), ambiente.bia)
    mensagem_id = mensagens.cadastrar_mensagem(ambiente.ana, 'Água')
    assert mensagens.cadastrar_mensagem(ambiente.ana, ' Água ') == mensagem_id
    assert mensagens.listar_catalogo(ambiente.bia) == []
    for cuidador, gesto, id_mensagem in (
        (ambiente.bia, 'Mao aberta', mensagem_id),
        (ambiente.ana, '', mensagem_id),
        (ambiente.ana, 'Inexistente', mensagem_id),
        (ambiente.ana, 'Mao aberta', 99999),
    ):
        with pytest.raises(ValueError):
            mensagens.associar_mensagem(cuidador, gesto, id_mensagem)
    assert mensagens.listar_mensagens(ambiente.ana) == {}


def test_exigir_paciente_e_cuidador_valido(ambiente):
    with pytest.raises(ValueError):
        mensagens.cadastrar_mensagem(ambiente.bia, 'Água')
    with pytest.raises(ValueError):
        mensagens.listar_catalogo(99999)
    with pytest.raises(ValueError):
        usuarios.vincular_paciente(ambiente.ana, ambiente.paciente)
    with pytest.raises(ValueError):
        usuarios.vincular_paciente(ambiente.bia, 99999)


@pytest.mark.parametrize('campo', ['login', 'nome', 'senha'])
def test_cadastro_cuidador_obrigatorio(ambiente, campo):
    dados = dict(login='nova', senha='senha', nome='Nova', email='', telefone='')
    dados[campo] = ' '
    with pytest.raises(ValueError):
        usuarios.cadastrar_cuidador(Cuidador(**dados))
    assert len(usuarios.listar_usuarios()) == 2


def test_gesto_personalizado_tem_prioridade_e_preserva_amostras(ambiente, camera_simulada):
    pontos = pontos_pose(4)
    id_gesto = cadastro.cadastrar_gesto(ambiente.ana, 'Meu sinal', 'Atendimento', [normalizar_landmarks(pontos)])
    gesto = camera_simulada()
    gesto.configurar_amostras(cadastro.buscar_amostras_gestos(ambiente.ana))
    assert gesto.processar_frame()[1] == 'Meu sinal'
    database.criar_tabelas()
    assert cadastro.listar_gestos(ambiente.ana)[0][3] == 1
    assert mensagens.listar_catalogo(ambiente.ana)[0][1] == 'Atendimento'
    with pytest.raises(ValueError):
        cadastro.editar_gesto(ambiente.bia, id_gesto, 'Outro', 'Outro')
    with pytest.raises(ValueError):
        cadastro.excluir_gesto(ambiente.bia, id_gesto)
    cadastro.excluir_gesto(ambiente.ana, id_gesto)
    assert cadastro.buscar_amostras_gestos(ambiente.ana) == []


@pytest.mark.parametrize('valor', [float('nan'), float('inf'), 'x', True])
def test_amostra_nao_numerica_ou_nao_finita(ambiente, valor):
    with pytest.raises(ValueError):
        cadastro.cadastrar_gesto(ambiente.ana, 'Meu sinal', 'Água', [[valor] * 63])
    assert cadastro.listar_gestos(ambiente.ana) == []


def test_pose_desconhecida_e_normalizacao_degenerada(camera_simulada):
    gesto = camera_simulada(2)
    landmarks = gesto.detector_maos.detect_for_video.return_value.hand_landmarks[0]
    landmarks[8].y = 0.8
    landmarks[20].y = 0.2
    assert 'Gesto não reconhecido' in gesto.processar_frame()[1]
    with pytest.raises(ValueError):
        normalizar_landmarks([(0, 0, 0)] * 21)
    assert classificar_pose([]) is None


def test_camera_indisponivel_e_falha_de_inicializacao(monkeypatch, tmp_path):
    gesto = Gesto()
    gesto.modelo = tmp_path / 'modelo.task'
    with pytest.raises(FileNotFoundError):
        gesto.iniciar_captura()
    gesto.modelo.touch()
    camera = Mock()
    camera.isOpened.return_value = False
    monkeypatch.setattr('src.models.reconhecimento.cv2.VideoCapture', lambda indice: camera)
    with pytest.raises(RuntimeError, match='indisponível'):
        gesto.iniciar_captura()
    camera.release.assert_called_once()
    camera.isOpened.return_value = True
    monkeypatch.setattr('src.models.reconhecimento.mp.tasks.vision.HandLandmarker.create_from_options',
                        Mock(side_effect=RuntimeError('Detector indisponível')))
    with pytest.raises(RuntimeError, match='Detector'):
        gesto.iniciar_captura()
    assert gesto.camera is None


def test_camera_pode_reiniciar_e_timestamps_crescem(camera_simulada, monkeypatch):
    gesto = camera_simulada()
    camera, detector = gesto.camera, gesto.detector_maos
    gesto.parar_captura()
    monkeypatch.setattr(gesto, 'permitir_webcam', lambda: camera)
    monkeypatch.setattr('src.models.reconhecimento.mp.tasks.vision.HandLandmarker.create_from_options', lambda opcoes: detector)
    gesto.iniciar_captura()
    gesto.processar_frame()
    gesto.processar_frame()
    chamadas = detector.detect_for_video.call_args_list
    assert chamadas[-1].args[1] > chamadas[-2].args[1]
    gesto.parar_captura()


def test_erro_assincrono_audio_e_troca_de_gesto(ambiente, audio_simulado):
    mensagens.salvar_mensagem(ambiente.ana, 'Mao aberta', 'Água')
    mensagens.salvar_mensagem(ambiente.ana, 'Punho fechado', 'Ajuda')
    sessao = SessaoComunicacao(ambiente.ana, audio_simulado)
    sessao.atualizar('Mao aberta')
    audio_simulado.verificar_erro.return_value = 'Falha de áudio'
    assert sessao.atualizar('Mao aberta') == ('Água', 'Falha de áudio')
    audio_simulado.verificar_erro.return_value = None
    assert sessao.atualizar('Punho fechado') == ('Ajuda', '')
    assert sessao.atualizar('Gesto não reconhecido')[0] == 'Gesto não reconhecido'
    audio_simulado.parar.assert_called_once()
    sessao.parar()


def test_audio_processo_nao_usa_shell_e_e_encerrado():
    processo = Mock()
    processo.poll.return_value = None
    iniciar = Mock(return_value=processo)
    audio = ReprodutorAudio(iniciar)
    texto = 'Água; $(texto) "não executar"'
    audio.reproduzir(texto)
    assert iniciar.call_args.args[0][-1] == texto
    assert not iniciar.call_args.kwargs.get('shell')
    assert audio.verificar_erro() is None
    audio.parar()
    processo.terminate.assert_called_once()
    processo.communicate.assert_called_once()
    audio.parar()


def test_audio_processo_retorna_erro_e_falar_usa_motor_local():
    processo = Mock(returncode=1)
    processo.poll.return_value = 1
    audio = ReprodutorAudio(Mock(return_value=processo))
    audio.reproduzir('Ajuda')
    assert 'Falha de áudio' in audio.verificar_erro()
    motor = Mock()
    motor.getProperty.return_value = [
        SimpleNamespace(name='Portuguese', languages=['pt_BR'], id='pt', gender='Male'),
        SimpleNamespace(name='Joana', languages=['pt_PT'], id='joana', gender='VoiceGenderFemale'),
        SimpleNamespace(name='Luciana', languages=['pt_BR'], id='luciana', gender='VoiceGenderFemale'),
    ]
    with patch('pyttsx3.init', return_value=motor):
        falar('Preciso de água')
    motor.setProperty.assert_called_once_with('voice', 'luciana')
    motor.say.assert_called_once_with('Preciso de água')
    motor.runAndWait.assert_called_once()
    motor.stop.assert_called_once()


def test_motor_reporta_falha_pelo_callback():
    motor = Mock()
    motor.getProperty.return_value = []
    callback = {}
    motor.connect.side_effect = lambda evento, funcao: callback.update(erro=funcao)
    motor.runAndWait.side_effect = lambda: callback['erro'](name='mensagem', exception=RuntimeError('Sem áudio'))
    with patch('pyttsx3.init', return_value=motor), pytest.raises(RuntimeError, match='síntese'):
        falar('Ajuda')
    motor.stop.assert_called_once()


def test_excecao_ao_consultar_audio_preserva_texto(ambiente, audio_simulado):
    mensagens.salvar_mensagem(ambiente.ana, 'Mao aberta', 'Água')
    audio_simulado.verificar_erro.side_effect = OSError('Processo indisponível')
    sessao = SessaoComunicacao(ambiente.ana, audio_simulado)
    texto, erro = sessao.atualizar('Mao aberta')
    assert texto == 'Água'
    assert 'Falha de áudio' in erro
