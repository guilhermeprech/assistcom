from contextlib import closing
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest
from pytest_bdd import scenarios, given, when, then, parsers

from src import database
from src.controllers import usuario_controller as usuarios
from src.controllers import mensagem_controller as mensagens
from src.controllers.comunicacao_controller import SessaoComunicacao
from src.models.doente import Doente
from src.views.configurar_gestos_view import ConfigurarGestosView

scenarios('features/assistcom.feature')


@pytest.fixture
def contexto(ambiente, audio_simulado):
    return SimpleNamespace(ambiente=ambiente, audio=audio_simulado,
                           sessao=SessaoComunicacao(ambiente.ana, audio_simulado))


@given('um cuidador com paciente cadastrado')
def cuidador(contexto):
    assert usuarios.buscar_dados_doente(contexto.ambiente.ana)


@when(parsers.re('entrar com usuário "(?P<usuario>[^\"]*)" e senha "(?P<senha>[^\"]*)"'))
def entrar(contexto, usuario, senha):
    contexto.login = usuarios.autenticar_usuario(usuario, senha)


@then('a sessão deverá pertencer à cuidadora Ana e não conter segredos')
def sessao_valida(contexto):
    assert contexto.login == dict(id=contexto.ambiente.ana, nome='Ana', login='ana', perfil='cuidador')


@then('nenhuma sessão deverá ser aberta')
def sessao_invalida(contexto):
    assert contexto.login is None


@when(parsers.parse('atualizar o paciente para "{nome}" com idade {idade:d}'))
def atualizar_paciente(contexto, nome, idade):
    usuarios.salvar_dados_doente(contexto.ambiente.ana, nome, idade, '', '', '', '', '')


@then('os dados atualizados deverão persistir sem criar outro usuário')
def paciente_persistido(contexto):
    assert usuarios.buscar_dados_doente(contexto.ambiente.ana)[:2] == ('João Silva', 66)
    assert len(usuarios.listar_usuarios()) == 2


@then('outro cuidador não deverá consultar esse paciente')
def isolamento(contexto):
    assert usuarios.buscar_dados_doente(contexto.ambiente.bia) is None


@given('um paciente antigo sem cuidador com mensagem salva')
def paciente_livre(contexto):
    mensagens.salvar_mensagem(contexto.ambiente.ana, 'Mao aberta', 'Água')
    with closing(database.conectar()) as c, c:
        c.execute('UPDATE cuidadores SET doente_id=NULL WHERE usuario_id=?', (contexto.ambiente.ana,))


@when('a cuidadora Bia vincular esse paciente')
def vincular(contexto):
    usuarios.vincular_paciente(contexto.ambiente.bia, contexto.ambiente.paciente)


@then('seus dados e mensagens deverão permanecer disponíveis')
def vinculo_preservado(contexto):
    assert usuarios.buscar_dados_doente(contexto.ambiente.bia)[0] == 'Paciente'
    assert mensagens.listar_mensagens(contexto.ambiente.bia) == {'Mao aberta': 'Água'}


@when('a cuidadora Bia tentar vincular o paciente de Ana')
def vinculo_ocupado(contexto):
    with pytest.raises(ValueError, match='já vinculado'):
        usuarios.vincular_paciente(contexto.ambiente.bia, contexto.ambiente.paciente)


@then('o vínculo deverá ser rejeitado sem alterar o responsável')
def responsavel(contexto):
    assert usuarios.buscar_dados_doente(contexto.ambiente.ana)[0] == 'Paciente'
    assert usuarios.buscar_dados_doente(contexto.ambiente.bia) is None


@when(parsers.parse('salvar a frase "{texto}" para o gesto "{gesto}"'))
def salvar_frase(contexto, texto, gesto):
    mensagens.salvar_mensagem(contexto.ambiente.ana, gesto, texto)


@then('a mensagem deverá estar na configuração do gesto')
def frase_salva(contexto):
    assert mensagens.listar_mensagens(contexto.ambiente.ana) == {'Mao aberta': 'Preciso de água'}


@when('tentar salvar uma frase vazia para um gesto')
def vazio(contexto):
    with pytest.raises(ValueError, match='preencha a mensagem'):
        mensagens.salvar_mensagem(contexto.ambiente.ana, 'Mao aberta', '   ')


@then('nenhum registro de mensagem deverá ser criado')
def sem_registro(contexto):
    assert mensagens.listar_mensagens(contexto.ambiente.ana) == {}


@given(parsers.parse('uma câmera simulada com {dedos:d} dedos estendidos'))
def camera(contexto, camera_simulada, dedos):
    contexto.camera = camera_simulada(dedos)


@given(parsers.parse('a mensagem "{texto}" associada ao gesto "{gesto}"'))
def mensagem(contexto, texto, gesto):
    mensagens.salvar_mensagem(contexto.ambiente.ana, gesto, texto)


@when('processar o quadro e comunicar o gesto')
def processar_comunicar(contexto):
    contexto.frame, contexto.gesto = contexto.camera.processar_frame()
    contexto.texto, contexto.erro = contexto.sessao.atualizar(contexto.gesto)


@then(parsers.parse('o gesto reconhecido deverá ser "{gesto}"'))
def reconhecido(contexto, gesto):
    assert contexto.gesto == gesto
    assert contexto.frame is not None


@then(parsers.parse('o texto e o áudio deverão corresponder a "{texto}"'))
def texto_audio(contexto, texto):
    assert contexto.texto == texto
    contexto.audio.reproduzir.assert_called_once_with(texto)


@when(parsers.parse('comunicar "{gesto}" sem mensagem configurada'))
@when(parsers.parse('comunicar o gesto "{gesto}"'))
def comunicar(contexto, gesto):
    contexto.texto, contexto.erro = contexto.sessao.atualizar(gesto)


@then(parsers.parse('deverá informar "{texto}" sem produzir áudio'))
def aviso(contexto, texto):
    assert contexto.texto == texto
    contexto.audio.reproduzir.assert_not_called()


@given('um sintetizador de áudio indisponível')
def falha_audio(contexto):
    contexto.audio.reproduzir.side_effect = RuntimeError('Sem dispositivo')


@then('o texto deverá permanecer visível com aviso de falha de áudio')
def texto_sem_audio(contexto):
    assert contexto.texto == 'Preciso de água'
    assert 'Falha de áudio' in contexto.erro


@when(parsers.parse('comunicar duas vezes o gesto e alterar sua mensagem para "{texto}"'))
def alterar_em_captura(contexto, texto):
    contexto.sessao.atualizar('Mao aberta')
    contexto.sessao.atualizar('Mao aberta')
    mensagens.salvar_mensagem(contexto.ambiente.ana, 'Mao aberta', texto)
    contexto.texto, _ = contexto.sessao.atualizar('Mao aberta')


@then('a nova mensagem deverá ser exibida e falada uma única vez')
def nova_mensagem(contexto):
    assert contexto.texto == 'Estou com frio'
    assert [chamada.args[0] for chamada in contexto.audio.reproduzir.call_args_list] == ['Preciso de água', 'Estou com frio']


@when('reabrir a configuração do gesto sem salvar uma nova frase')
def recarregar_frase(contexto):
    view = ConfigurarGestosView.__new__(ConfigurarGestosView)
    view.cuidador_id = contexto.ambiente.ana
    view.gesto = Mock()
    view.gesto.get.return_value = 'Mao aberta'
    view.gesto.current.return_value = 1
    view.mensagem = Mock()
    view.mensagem.get.return_value = 'Estou com frio'
    view.parar_camera = Mock()
    view.amostras = []
    for atributo in ('nome', 'label_amostras', 'botao_iniciar',
                     'botoes_camera', 'label_estado', 'excluir'):
        setattr(view, atributo, Mock())
    view.carregar('Mao aberta')
    view.mensagem.insert.assert_called_once_with(0, 'Preciso de água')


@then('a associação anterior deverá permanecer no banco')
def associacao_preservada(contexto):
    assert mensagens.listar_mensagens(contexto.ambiente.ana) == {'Mao aberta': 'Preciso de água'}


@given('uma câmera simulada sem mão visível')
def sem_mao(contexto, camera_simulada):
    contexto.camera = camera_simulada(sem_mao=True)


@given(parsers.parse('uma câmera simulada com luminosidade {luz:d}'))
def luz(contexto, camera_simulada, luz):
    contexto.camera = camera_simulada(luminosidade=luz)


@when('processar o quadro')
def processar(contexto):
    _, contexto.gesto = contexto.camera.processar_frame()


@then('deverá orientar a posicionar a mão na câmera')
def enquadramento(contexto):
    assert 'Posicione a mão' in contexto.gesto
    assert contexto.camera.ultimos_landmarks is None


@then('deverá orientar a ajustar a iluminação')
def aviso_luz(contexto):
    assert 'Iluminação inadequada' in contexto.gesto
    assert contexto.camera.ultimos_landmarks is None


@then('após corrigir a iluminação o reconhecimento deverá funcionar')
def recuperar(contexto):
    contexto.camera.camera.read.return_value = (True, np.full((32, 32, 3), 120, dtype=np.uint8))
    assert contexto.camera.processar_frame()[1] == 'Mao aberta'


@given('uma câmera simulada que falha ao ler')
def camera_falha(contexto, camera_simulada):
    contexto.camera = camera_simulada(falha=True)


@when('tentar processar o quadro')
def tentar_processar(contexto):
    with pytest.raises(RuntimeError, match='capturar a imagem') as erro:
        contexto.camera.processar_frame()
    contexto.erro = erro.value


@then('deverá informar a falha de captura')
def erro_captura(contexto):
    assert 'capturar a imagem' in str(contexto.erro)


@when('parar a captura duas vezes')
def parar(contexto):
    contexto.hardware = contexto.camera.camera
    contexto.detector = contexto.camera.detector_maos
    contexto.camera.parar_captura()
    contexto.camera.parar_captura()


@then('a câmera e o detector deverão ser liberados uma única vez')
def recursos_liberados(contexto):
    contexto.hardware.release.assert_called_once()
    contexto.detector.close.assert_called_once()
    assert contexto.camera.camera is None
    assert contexto.camera.detector_maos is None


@when('repetir a inicialização do banco')
def reinicializar():
    database.criar_tabelas()
    database.criar_tabelas()
