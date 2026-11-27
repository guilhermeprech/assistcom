import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from src.controllers.mensagem_controller import (
    GESTOS, listar_mensagens, listar_catalogo, salvar_mensagem,
)


class GestoView:
    def __init__(self, root, cuidador_id, corpo):
        self.root = root
        self.cuidador_id = cuidador_id
        self.corpo = corpo
        tk.Label(corpo, text='Escolha o gesto que a câmera deve reconhecer.').pack(anchor='w')
        self.gesto = ttk.Combobox(corpo, state='readonly', width=35)
        self.gesto.pack(fill='x', pady=(0, 8))
        self.gesto.bind('<<ComboboxSelected>>', self.carregar)
        tk.Label(self.corpo, text='Frase que o AssistCom vai falar').pack()
        self.mensagem = ttk.Combobox(self.corpo, width=45)
        self.mensagem.pack(fill='x', pady=(0, 8))
        tk.Label(self.corpo, text='Digite uma frase ou escolha uma já salva na lista.').pack(anchor='w')
        ttk.Button(self.corpo, style='Principal.TButton', text='Salvar frase',
                   command=self.salvar).pack(fill='x', pady=8)
        self.feedback = tk.Label(self.corpo, fg="#075E58")
        self.feedback.pack(fill="x", pady=8)
        self.carregar()

    def carregar(self, evento=None):
        try:
            mensagens = listar_mensagens(self.cuidador_id)
            catalogo = listar_catalogo(self.cuidador_id)
            nomes = tuple(dict.fromkeys((*GESTOS, *mensagens)))
            self.gesto.configure(values=nomes)
            if self.gesto.get() not in nomes:
                self.gesto.current(0)
            self.mensagem.configure(values=[texto for _, texto in catalogo])
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Mensagens', str(erro), parent=self.root)
            return
        self.mensagem.set(mensagens.get(self.gesto.get(), ''))

    def salvar(self):
        gesto = self.gesto.get()
        try:
            salvar_mensagem(self.cuidador_id, gesto, self.mensagem.get())
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Frase do gesto', str(erro), parent=self.root)
            return
        self.carregar()
        self.confirmar(f'Frase salva para {gesto}.')

    def confirmar(self, mensagem):
        self.feedback.config(text=mensagem, background='#CDE8E1')
        if getattr(self, 'animacao', None):
            self.feedback.after_cancel(self.animacao)

        def suavizar(passo=0):
            cor = tuple(inicio + (255 - inicio) * passo // 8 for inicio in (205, 232, 225))
            self.feedback.config(background='#%02x%02x%02x' % cor)
            self.animacao = self.feedback.after(40, suavizar, passo + 1) if passo < 8 else None

        self.animacao = self.feedback.after(800, suavizar)


    def ao_deixar(self):
        if getattr(self, 'animacao', None):
            self.feedback.after_cancel(self.animacao)
