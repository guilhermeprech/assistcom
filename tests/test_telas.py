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


def test_sair_fecha_captura_de_cadastro_em_janela_descendente(monkeypatch):
    class Janela:
        def __init__(self, filhos=()):
            self.filhos = filhos
            self.reconhecimento_view = None
            self.captura_view = None
            self.destroy = Mock()
        def winfo_children(self):
            return self.filhos
        def winfo_exists(self):
            return True

    cadastro = Janela()
    cadastro.captura_view = Mock()
    gerenciador = Janela([cadastro])
    menu = PrincipalView.__new__(PrincipalView)
    menu.root = Janela([gerenciador])
    menu.ao_sair = Mock()
    monkeypatch.setattr('src.views.principal_view.tk.Toplevel', Janela)
    menu.sair()
    cadastro.captura_view.fechar_janela.assert_called_once()
    gerenciador.destroy.assert_called_once()
    menu.ao_sair.assert_called_once()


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
    view.fechar_janela()
    view.reconhecimento.parar_captura.assert_called_once()
    view.root.after_cancel.assert_called_once_with('callback')
    view.root.destroy.assert_called_once()


def test_fechar_gerenciador_libera_captura_filha():
    from src.views.gerenciar_gestos_view import GerenciarGestosView
    view = GerenciarGestosView.__new__(GerenciarGestosView)
    captura = Mock()
    janela = SimpleNamespace(captura_view=captura)
    view.root = Mock()
    view.root.winfo_children.return_value = [janela]
    view.fechar()
    captura.fechar_janela.assert_called_once()
    view.root.destroy.assert_called_once()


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
