from src.views.acessibilidade import painel, titulo, campo
import tkinter as tk
from tkinter import messagebox, ttk
import sqlite3

from src.controllers.usuario_controller import autenticar_usuario


class LoginView:
    def __init__(self, root, ao_autenticar):
        self.root = root
        self.ao_autenticar = ao_autenticar

        self.root.title("Sistema de Comunicação por Gestos")
        corpo = painel(root, destacar_marca=True)
        titulo(corpo, "Login do cuidador")
        self.entry_usuario = campo(corpo, "Usuário")
        self.entry_senha = campo(corpo, "Senha", show="*")
        self.aviso = tk.Label(corpo, fg="#982E35", anchor="w", wraplength=240)
        self.aviso.pack(fill="x")
        ttk.Button(corpo, text="Entrar", style="Menu.Principal.TButton",
                   command=self.entrar).pack(fill="x", pady=8)
        ttk.Button(corpo, text="Criar conta de cuidador", style="Menu.TButton",
                   command=self.cadastrar).pack(fill="x")
        self.entry_usuario.focus_set()
        for entrada in (self.entry_usuario, self.entry_senha):
            entrada.bind("<Return>", lambda evento: self.entrar())

    def cadastrar(self):
        from src.views.cuidador_view import CuidadorView
        self.root.abrir_tela(CuidadorView)

    def entrar(self):
        usuario = self.entry_usuario.get().strip()
        senha = self.entry_senha.get()

        if not usuario or not senha:
            self.aviso.config(text="Preencha usuário e senha.")
            (self.entry_usuario if not usuario else self.entry_senha).focus_set()
            return

        try:
            sessao = autenticar_usuario(usuario, senha)
        except sqlite3.Error:
            messagebox.showerror("Login", "Não foi possível acessar o banco de dados.")
            return
        self.entry_senha.delete(0, tk.END)
        if sessao is None:
            self.aviso.config(text="Usuário ou senha inválidos.")
            self.entry_senha.focus_set()
            return
        self.root.unbind("<Return>")
        self.ao_autenticar(sessao)

