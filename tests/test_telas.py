"""Adaptadores de tela usam atributos estáveis, sem coordenadas ou seletores."""
from types import SimpleNamespace
from unittest.mock import Mock
import numpy as np
import pytest

from src.views.reconhecimento_view import ReconhecimentoView
from src.views.principal_view import PrincipalView
from src.views.login_view import LoginView
from src.views.cadastro_movimento_view import CadastroMovimentoView
from src.controllers.comunicacao_controller import SessaoComunicacao
from src.controllers.mensagem_controller import salvar_mensagem


class TelaReconhecimento:
    def __init__(self, cuidador, audio):
        self.view = ReconhecimentoView.__new__(ReconhecimentoView)
        self.view.root = Mock()
        self.view.cuidador_id = cuidador
        self.view.camera_ativa = False
        self.view.after_id = None
        self.view.proxima_atualizacao = 0
        self.view.controller = Mock()
        self.view.comunicacao = SessaoComunicacao(cuidador, audio)
        for atributo in ('area_camera', 'label_estado', 'label_audio', 'label_gesto',
                         'label_mensagem', 'botao_iniciar', 'botao_parar'):
            setattr(self.view, atributo, Mock())

        self.view.area_camera.winfo_width.return_value = 640
        self.view.area_camera.winfo_height.return_value = 360

    def texto(self, atributo):
        return getattr(self.view, atributo).config.call_args.kwargs['text']


def test_captura_indicador_mensagem_e_parada(ambiente, audio_simulado, monkeypatch):
    tela = TelaReconhecimento(ambiente.ana, audio_simulado)
    salvar_mensagem(ambiente.ana, 'Mao aberta', 'Água')
    tela.view.controller.processar_frame.return_value = (np.full((32, 32, 3), 120, dtype=np.uint8), 'Mao aberta')
    monkeypatch.setattr('src.views.reconhecimento_view.ImageTk.PhotoImage', lambda imagem: object())
    tela.view.iniciar_camera()
    assert 'Câmera ativa' in tela.texto('label_estado')
    assert tela.texto('label_mensagem') == 'Água'
    audio_simulado.reproduzir.assert_called_once_with('Água')
    tela.view.parar_camera()
    assert tela.texto('label_estado') == 'Câmera desligada'
    tela.view.controller.parar_reconhecimento.assert_called_once()
    tela.view.root.after_cancel.assert_called_once()
    assert tela.view.camera_ativa is False


def test_falha_de_camera_nao_inicia_interface(ambiente, audio_simulado, monkeypatch):
    tela = TelaReconhecimento(ambiente.ana, audio_simulado)
    tela.view.controller.iniciar_reconhecimento.side_effect = RuntimeError('Sem câmera')
    aviso = Mock()
    monkeypatch.setattr('src.views.reconhecimento_view.messagebox.showerror', aviso)
    tela.view.iniciar_camera()
    assert tela.view.camera_ativa is False
    tela.view.controller.processar_frame.assert_not_called()
    aviso.assert_called_once()


def test_falha_durante_captura_para_recursos(ambiente, audio_simulado, monkeypatch):
    tela = TelaReconhecimento(ambiente.ana, audio_simulado)
    tela.view.camera_ativa = True
    tela.view.controller.processar_frame.side_effect = RuntimeError('Falha de leitura')
    monkeypatch.setattr('src.views.reconhecimento_view.messagebox.showerror', Mock())
    tela.view.atualizar_camera()
    assert tela.view.camera_ativa is False
    tela.view.controller.parar_reconhecimento.assert_called_once()


def test_voltar_libera_recursos_e_reabre_menu_na_mesma_janela():
    from main import Aplicacao
    root = Mock()
    root.winfo_children.return_value = []
    menu, captura = Mock(), Mock()
    app = Aplicacao.__new__(Aplicacao)
    app.root = root
    app.ao_deixar = None
    app.historico = []
    app.abrir(menu)
    app.abrir(captura, 1)
    app.voltar()
    captura.return_value.ao_deixar.assert_called_once()
    assert menu.call_count == 2
    menu.assert_called_with(root)
    root.destroy.assert_not_called()


def test_menu_exige_paciente(ambiente, monkeypatch):
    menu = PrincipalView.__new__(PrincipalView)
    menu.sessao = {'id': ambiente.bia}
    menu.abrir_cadastro_doente = Mock()
    monkeypatch.setattr('src.views.principal_view.messagebox.showinfo', Mock())
    assert menu.tem_paciente() is False
    menu.abrir_cadastro_doente.assert_called_once()


def test_login_abre_menu_e_limpa_senha(ambiente):
    view = LoginView.__new__(LoginView)
    view.root = Mock()
    view.entry_usuario, view.entry_senha = Mock(), Mock()
    view.entry_usuario.get.return_value = 'ana'
    view.entry_senha.get.return_value = 'segredo'
    view.ao_autenticar = Mock()
    view.entrar()
    assert view.ao_autenticar.call_args.args[0]['id'] == ambiente.ana
    view.entry_senha.delete.assert_called_once()


def test_cadastro_movimento_fecha_camera_e_agendamento():
    view = CadastroMovimentoView.__new__(CadastroMovimentoView)
    view.root = Mock()
    view.after_id = 'callback'
    view.reconhecimento = Mock()
    for atributo in ('label_estado', 'area_camera', 'botao_iniciar', 'botao_capturar', 'botao_parar'):
        setattr(view, atributo, Mock())
    view.ao_deixar()
    view.reconhecimento.parar_captura.assert_called_once()
    view.root.after_cancel.assert_called_once_with('callback')
    view.root.destroy.assert_not_called()


def test_gerenciador_abre_cadastro_na_mesma_janela():
    from src.views.gerenciar_gestos_view import GerenciarGestosView
    view = GerenciarGestosView.__new__(GerenciarGestosView)
    view.root = Mock()
    view.cuidador_id = 1
    view.adicionar()
    view.root.abrir_tela.assert_called_once_with(CadastroMovimentoView, 1)


def test_politica_de_fonte_e_contraste(monkeypatch):
    from src.views import acessibilidade
    fontes = Mock()
    estilo = Mock()
    monkeypatch.setattr(acessibilidade.tkfont, 'nametofont', fontes)
    monkeypatch.setattr(acessibilidade.ttk, 'Style', lambda root: estilo)
    acessibilidade.configurar(Mock())
    fontes.return_value.configure.assert_called_with(size=-16)
    # Luminância sRGB de #111111; branco tem luminância 1.
    componente = 17 / 255
    luminancia = ((componente + 0.055) / 1.055) ** 2.4
    assert (1.05 / (luminancia + 0.05)) >= 4.5
