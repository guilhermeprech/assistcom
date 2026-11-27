import tkinter as tk
from tkinter import messagebox
import sqlite3

from src.controllers.usuario_controller import autenticar_usuario


class LoginView:
    def __init__(self, root, ao_autenticar):
        self.root = root
        self.root.protocol('WM_DELETE_WINDOW', self.root.destroy)
        self.ao_autenticar = ao_autenticar

        self.root.title("Sistema de Comunicação por Gestos")
        self.root.geometry("450x420")

        titulo = tk.Label(
            self.root,
            text="Login do cuidador",
            font=("Arial", 20)
        )
        titulo.pack(pady=20)

        label_usuario = tk.Label(
            self.root,
            text="Usuário"
        )
        label_usuario.pack()

        self.entry_usuario = tk.Entry(
            self.root,
            width=30
        )
        self.entry_usuario.pack(pady=5)

        label_senha = tk.Label(
            self.root,
            text="Senha"
        )
        label_senha.pack()

        self.entry_senha = tk.Entry(
            self.root,
            width=30,
            show="*"
        )
        self.entry_senha.pack(pady=5)

        botao_entrar = tk.Button(
            self.root,
            text="Entrar",
            command=self.entrar
        )
        botao_entrar.pack(pady=20)
        tk.Button(root, text='Criar conta de cuidador', command=self.cadastrar).pack()
        self.entry_usuario.focus_set()
        self.root.bind("<Return>", lambda evento: self.entrar())

    def cadastrar(self):
        from src.views.cuidador_view import CuidadorView
        CuidadorView(tk.Toplevel(self.root))

    def entrar(self):
        usuario = self.entry_usuario.get().strip()
        senha = self.entry_senha.get()

        if not usuario or not senha:
            messagebox.showwarning(
                "Atenção",
                "Preencha usuário e senha."
            )
            return

        try:
            sessao = autenticar_usuario(usuario, senha)
        except sqlite3.Error:
            messagebox.showerror("Login", "Não foi possível acessar o banco de dados.")
            return
        self.entry_senha.delete(0, tk.END)
        if sessao is None:
            messagebox.showwarning("Login", "Usuário ou senha inválidos.")
            self.entry_senha.focus_set()
            return
        self.root.unbind("<Return>")
        self.ao_autenticar(sessao)

