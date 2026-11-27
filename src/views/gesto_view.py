import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from src.controllers.mensagem_controller import (
    GESTOS, listar_mensagens, cadastrar_mensagem, listar_catalogo, associar_mensagem,
)


class GestoView:
    def __init__(self, root, cuidador_id):
        self.root = root
        self.cuidador_id = cuidador_id
        root.title('Mensagens do paciente')
        root.geometry('680x530')
        tk.Label(root, text='Configurar mensagens', font=('Arial', 20)).pack(pady=20)
        tk.Label(root, text='Nova mensagem personalizada').pack()
        self.nova = tk.Entry(root, width=45)
        self.nova.pack(pady=5)
        tk.Button(root, text='Cadastrar mensagem', command=self.cadastrar).pack(pady=5)
        tk.Label(root, text='Gesto reconhecido pela câmera').pack()
        nomes = tuple(dict.fromkeys((*GESTOS, *listar_mensagens(cuidador_id))))
        self.gesto = ttk.Combobox(root, values=nomes, state='readonly', width=35)
        self.gesto.pack(pady=5)
        self.gesto.bind('<<ComboboxSelected>>', self.carregar)
        tk.Label(root, text='Mensagem que o paciente deseja comunicar').pack()
        self.mensagem = ttk.Combobox(root, state='readonly', width=45)
        self.mensagem.pack(pady=10)
        tk.Button(root, text='Salvar associação', command=self.salvar).pack(pady=15)
        tk.Button(root, text='Cancelar alteração', command=self.carregar).pack()
        tk.Label(root, text='Exemplo: mão aberta → Preciso de água.').pack()
        self.gesto.current(0)
        self.carregar()

    def carregar(self, evento=None):
        try:
            mensagens = listar_mensagens(self.cuidador_id)
            self.catalogo = listar_catalogo(self.cuidador_id)
            self.mensagem.configure(values=[texto for _, texto in self.catalogo])
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Mensagens', str(erro), parent=self.root)
            return
        self.mensagem.set(mensagens.get(self.gesto.get(), ''))

    def cadastrar(self):
        try:
            cadastrar_mensagem(self.cuidador_id, self.nova.get())
            self.nova.delete(0, tk.END)
            self.carregar()
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Mensagens', str(erro), parent=self.root)

    def salvar(self):
        try:
            indice = self.mensagem.current()
            if indice < 0:
                raise ValueError('Selecione uma mensagem cadastrada.')
            associar_mensagem(self.cuidador_id, self.gesto.get(), self.catalogo[indice][0])
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Mensagens', str(erro), parent=self.root)
            return
        messagebox.showinfo('Mensagens', 'Associação salva.', parent=self.root)
