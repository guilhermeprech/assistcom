import sqlite3
import tkinter as tk
from tkinter import messagebox
from src.controllers.usuario_controller import cadastrar_cuidador
from src.models.cuidador import Cuidador


class CuidadorView:
    def __init__(self, root):
        self.root = root
        root.title('Cadastro do cuidador')
        root.geometry('500x580')
        self.campos = {}
        for chave, titulo in (('nome', 'Nome'), ('login', 'Usuário'), ('senha', 'Senha'),
                              ('email', 'E-mail'), ('telefone', 'Telefone')):
            tk.Label(root, text=titulo).pack(pady=(10, 0))
            campo = tk.Entry(root, width=35, show='*' if chave == 'senha' else '')
            campo.pack(pady=5)
            self.campos[chave] = campo
        tk.Button(root, text='Criar conta', command=self.salvar).pack(pady=20)

    def salvar(self):
        valores = {chave: campo.get() for chave, campo in self.campos.items()}
        try:
            cadastrar_cuidador(Cuidador(**valores))
        except sqlite3.IntegrityError:
            messagebox.showwarning('Cadastro', 'Usuário já cadastrado.', parent=self.root)
            return
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Cadastro', str(erro), parent=self.root)
            return
        messagebox.showinfo('Cadastro', 'Conta criada. Entre com suas credenciais.', parent=self.root)
        self.root.destroy()
