import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from src.controllers.mensagem_controller import GESTOS, listar_mensagens, salvar_mensagem


class GestoView:
    def __init__(self, root, cuidador_id):
        self.root = root
        self.cuidador_id = cuidador_id
        root.title('Mensagens do paciente')
        root.geometry('500x360')
        tk.Label(root, text='Configurar mensagens', font=('Arial', 20)).pack(pady=20)
        tk.Label(root, text='Gesto reconhecido pela câmera').pack()
        self.gesto = ttk.Combobox(root, values=GESTOS, state='readonly', width=35)
        self.gesto.pack(pady=5)
        self.gesto.bind('<<ComboboxSelected>>', self.carregar)
        tk.Label(root, text='Mensagem que o paciente deseja comunicar').pack()
        self.mensagem = tk.Entry(root, width=50)
        self.mensagem.pack(pady=10)
        tk.Button(root, text='Salvar mensagem', command=self.salvar).pack(pady=15)
        tk.Label(root, text='Exemplo: mão aberta → Preciso de água.').pack()
        self.gesto.current(0)
        self.carregar()

    def carregar(self, evento=None):
        try:
            mensagens = listar_mensagens(self.cuidador_id)
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Mensagens', str(erro), parent=self.root)
            return
        self.mensagem.delete(0, tk.END)
        self.mensagem.insert(0, mensagens.get(self.gesto.get(), ''))

    def salvar(self):
        try:
            salvar_mensagem(self.cuidador_id, self.gesto.get(), self.mensagem.get())
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Mensagens', str(erro), parent=self.root)
            return
        messagebox.showinfo('Mensagens', 'Mensagem salva. Reinicie a câmera se estiver em uso.', parent=self.root)
