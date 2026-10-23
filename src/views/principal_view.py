import tkinter as tk

from src.views.doente_view import DoenteView
from src.views.reconhecimento_view import ReconhecimentoView

class PrincipalView:

    def abrir_cadastro_doente(self):
        janela_cadastro = tk.Toplevel(self.root)
        DoenteView(janela_cadastro, self.sessao["id"])

    def abrir_reconhecimento(self):
        janela = tk.Toplevel(self.root)
        ReconhecimentoView(janela)

    def __init__(self, root, sessao, ao_sair):
        self.root = root
        self.sessao = sessao


        self.root.title("Sistema de Comunicação por Gestos")
        self.root.geometry("500x500")

        titulo = tk.Label(self.root, text="Menu Principal", font=("Arial", 20))
        titulo.pack(pady=30)
        tk.Label(self.root, text=f"Bem-vindo(a), {sessao['nome']}").pack()

        botao_gesto = tk.Button(
            self.root,
            text="Reconhecer Gesto",
            width=25,
            height=2,
            command=self.abrir_reconhecimento
        )
        botao_gesto.pack(pady=10)

        botao_cadastrar_gesto = tk.Button(
            self.root, text="Cadastrar Gestos", width=25, height=2
        )
        botao_cadastrar_gesto.pack(pady=10)

        botao_doente = tk.Button(
            self.root,
            text="Dados do Doente",
            width=25,
            height=2,
            command=self.abrir_cadastro_doente,
        )
        botao_doente.pack(pady=10)

        botao_sair = tk.Button(
            self.root, text="Sair", width=25, height=2, command=ao_sair
        )
        botao_sair.pack(pady=10)
