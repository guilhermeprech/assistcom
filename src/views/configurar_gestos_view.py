"""Gravação, edição e frases na mesma tela."""
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.cadastro_gesto_controller import editar_gesto, excluir_gesto, listar_gestos
from src.controllers.mensagem_controller import GESTOS, salvar_mensagem
from src.views.acessibilidade import marca, arredondar_botoes
from src.views.cadastro_movimento_view import CadastroMovimentoView


class ConfigurarGestosView(CadastroMovimentoView):
    NOVO = "Novo movimento…"

    def __init__(self, root, cuidador_id):
        root.title("Gestos e frases")
        corpo = tk.Frame(root, padx=16, pady=8)
        corpo.pack(fill="both", expand=True)
        arredondar_botoes(root)
        marca(corpo, False)
        super().__init__(root, cuidador_id, corpo=corpo)

        seletor = tk.Frame(self.controles)
        seletor.pack(fill="x", before=self.controles.winfo_children()[0], pady=(0, 8))
        tk.Label(seletor, text="Gesto").pack(anchor="w")
        self.gesto = ttk.Combobox(seletor, state="readonly", width=24)
        self.gesto.pack(fill="x")
        self.gesto.bind("<<ComboboxSelected>>", self.selecionar)
        self.excluir = ttk.Button(self.controles, text="Excluir gesto", command=self.excluir_gesto)
        self.excluir.pack(fill="x", pady=4)
        self.carregar()

    def carregar(self, nome=None):
        self.registros = {linha[1]: linha for linha in listar_gestos(self.cuidador_id)}
        self.opcoes = tuple(dict.fromkeys((*GESTOS, *self.registros)))
        self.gesto.configure(values=(self.NOVO, *self.opcoes))
        self.gesto.current(self.opcoes.index(nome) + 1 if nome in self.opcoes else 0)
        self.selecionar()

    def selecionar(self, evento=None):
        self.parar_camera()
        self.amostras.clear()
        self.label_amostras.configure(text=f"Amostras capturadas: 0/{self.TOTAL_AMOSTRAS}")
        nome = self.gesto.get()
        novo = self.gesto.current() == 0
        registro = self.registros.get(nome) if not novo else None
        for campo, valor in ((self.nome, "" if novo else nome),
                             (self.mensagem, registro[2] if registro else "")):
            campo.configure(state="normal")
            campo.delete(0, tk.END)
            campo.insert(0, valor)
        if nome in GESTOS and not novo:
            self.nome.configure(state="readonly")
        self.botao_iniciar.configure(state="normal" if novo else "disabled")
        if novo:
            self.label_amostras.pack(before=self.label_estado, pady=2)
            self.botoes_camera.pack(side="bottom", fill="x", pady=4)
        else:
            self.label_amostras.pack_forget()
            self.botoes_camera.pack_forget()
            self.label_estado.configure(text="")
        self.excluir.configure(state="normal" if registro and nome not in GESTOS else "disabled")

    def salvar_movimento(self):
        nome = self.nome.get().strip()
        if self.gesto.current() == 0:
            pronto = len(self.amostras) >= self.TOTAL_AMOSTRAS
            super().salvar_movimento()
            if pronto and not self.amostras:
                self.carregar(nome)
            return

        anterior = self.gesto.get()
        frase = self.mensagem.get()
        try:
            if anterior in GESTOS:
                salvar_mensagem(self.cuidador_id, anterior, frase)
            else:
                editar_gesto(self.cuidador_id, self.registros[anterior][0], nome, frase)
        except (ValueError, sqlite3.Error) as erro:
            messagebox.showerror("Gestos e frases", str(erro), parent=self.root)
            return
        self.carregar(nome)
        self.label_estado.configure(text="Alterações salvas")

    def excluir_gesto(self):
        nome = self.gesto.get()
        if not messagebox.askyesno("Excluir gesto", f"Excluir «{nome}»?", parent=self.root):
            return
        try:
            excluir_gesto(self.cuidador_id, self.registros[nome][0])
        except (ValueError, sqlite3.Error) as erro:
            messagebox.showerror("Gestos e frases", str(erro), parent=self.root)
            return
        self.carregar()
