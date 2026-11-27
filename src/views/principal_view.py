from src.views.acessibilidade import painel, titulo

import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3

from src.views.doente_view import DoenteView
from src.views.reconhecimento_view import ReconhecimentoView
from src.controllers.usuario_controller import buscar_dados_doente
from src.views.configurar_gestos_view import ConfigurarGestosView


class PrincipalView:

    def abrir_mensagens(self):
        if self.tem_paciente():
            self.root.abrir_tela(ConfigurarGestosView, self.sessao['id'])

    def abrir_cadastro_doente(self):
        self.root.abrir_tela(DoenteView, self.sessao["id"])

    def abrir_reconhecimento(self):
        if not self.tem_paciente():
            return

        self.root.abrir_tela(ReconhecimentoView, self.sessao["id"])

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

    def sair(self):
        self.ao_sair()

    def __init__(self, root, sessao, ao_sair):
        self.root = root
        self.sessao = sessao
        self.ao_sair = ao_sair

        self.root.title("Sistema de Comunicação por Gestos")
        corpo = painel(root)
        titulo(corpo, "Comunicação")
        tk.Label(corpo, text=f"Cuidador(a) · {sessao['nome']}", wraplength=240,
                 justify="left").pack(anchor="w", pady=(0, 16))
        ttk.Button(corpo, text="Iniciar comunicação", command=self.abrir_reconhecimento,
                   style="Menu.Principal.TButton").pack(fill="x")
        tk.Label(corpo, text="Configuração do paciente",
                 font="TkHeadingFont").pack(anchor="w", pady=(24, 8))
        for texto, acao in (("Dados do paciente", self.abrir_cadastro_doente),
                            ("Gestos e frases", self.abrir_mensagens)):
            ttk.Button(corpo, text=texto, command=acao, style="Menu.TButton").pack(fill="x", pady=(0, 8))
        ttk.Button(corpo, text="Sair", command=self.sair, style="Menu.TButton").pack(anchor="e", pady=(16, 0))
