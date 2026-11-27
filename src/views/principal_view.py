
import tkinter as tk
from tkinter import messagebox
import sqlite3

from src.views.doente_view import DoenteView
from src.views.reconhecimento_view import ReconhecimentoView
from src.views.cadastro_movimento_view import CadastroMovimentoView
from src.controllers.usuario_controller import buscar_dados_doente
from src.views.gerenciar_gestos_view import GerenciarGestosView
from src.views.gesto_view import GestoView


class PrincipalView:

    def abrir_mensagens(self):
        if self.tem_paciente():
            GestoView(tk.Toplevel(self.root), self.sessao['id'])

    def abrir_cadastro_doente(self):
        janela_cadastro = tk.Toplevel(self.root)
        DoenteView(janela_cadastro, self.sessao["id"])

    def abrir_reconhecimento(self):
        if not self.tem_paciente():
            return

        janela = tk.Toplevel(self.root)
        ReconhecimentoView(janela, self.sessao["id"])

    def tem_paciente(self):
        try:
            dados = buscar_dados_doente(self.sessao["id"])
        except (sqlite3.Error, ValueError):
            messagebox.showerror(
                "Paciente",
                "Não foi possível consultar o paciente."
            )
            return False

        if dados is None:
            messagebox.showinfo(
                "Paciente",
                "Cadastre os dados do paciente primeiro."
            )
            self.abrir_cadastro_doente()
            return False

        return True

    def abrir_gerenciar_gestos(self):
        if self.tem_paciente():
            janela = tk.Toplevel(self.root)
            GerenciarGestosView(janela, self.sessao["id"])

    def abrir_cadastro_movimento(self):
        if self.tem_paciente():
            janela = tk.Toplevel(self.root)
            CadastroMovimentoView(janela, self.sessao["id"])

    def sair(self):
        def descendentes(widget):
            for filho in widget.winfo_children():
                yield from descendentes(filho)
                yield filho

        for janela in list(descendentes(self.root)):
            if isinstance(janela, tk.Toplevel) and janela.winfo_exists():
                view = (getattr(janela, "reconhecimento_view", None)
                        or getattr(janela, 'captura_view', None))

                if view:
                    view.fechar_janela()
                else:
                    janela.destroy()

        self.ao_sair()

    def fechar(self):
        self.sair()
        self.root.destroy()

    def __init__(self, root, sessao, ao_sair):
        self.root = root
        self.sessao = sessao
        self.ao_sair = ao_sair

        self.root.title("Sistema de Comunicação por Gestos")
        self.root.geometry("550x650")
        self.root.protocol('WM_DELETE_WINDOW', self.fechar)

        titulo = tk.Label(
            self.root,
            text="Menu Principal",
            font=("Arial", 20)
        )
        titulo.pack(pady=30)

        tk.Label(
            self.root,
            text=f"Bem-vindo(a), {sessao['nome']}"
        ).pack()

        botao_gesto = tk.Button(
            self.root,
            text="Iniciar comunicação",
            width=25,
            height=2,
            command=self.abrir_reconhecimento
        )
        botao_gesto.pack(pady=10)

        botao_gerenciar = tk.Button(
            self.root,
            text="Gerenciar gestos",
            width=25,
            height=2,
            command=self.abrir_gerenciar_gestos
        )
        botao_gerenciar.pack(pady=10)
        tk.Button(self.root, text='Configurar mensagens', width=25, height=2,
                  command=self.abrir_mensagens).pack(pady=10)

        botao_doente = tk.Button(
            self.root,
            text="Dados do paciente",
            width=25,
            height=2,
            command=self.abrir_cadastro_doente
        )
        botao_doente.pack(pady=10)

        botao_sair = tk.Button(
            self.root,
            text="Sair",
            width=25,
            height=2,
            command=self.sair
        )
        botao_sair.pack(pady=10)
