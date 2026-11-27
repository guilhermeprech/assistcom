from src.views.acessibilidade import campo, painel, titulo
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from src.controllers.usuario_controller import cadastrar_cuidador
from src.models.cuidador import Cuidador


class CuidadorView:
    def __init__(self, root):
        self.root = root
        root.title('Cadastro do cuidador')
        self.corpo = painel(root)
        titulo(self.corpo, "Criar conta de cuidador")
        self.campos = {}
        for chave, rotulo in (('nome', 'Nome'), ('login', 'Usuário'), ('senha', 'Senha'),
                              ('email', 'E-mail'), ('telefone', 'Telefone')):
            self.campos[chave] = campo(self.corpo, rotulo, show='*' if chave == 'senha' else '')
        ttk.Button(self.corpo, style='Principal.TButton', text='Criar conta', command=self.salvar).pack(pady=20)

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
        self.root.voltar()
