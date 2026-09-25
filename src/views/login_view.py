import tkinter as tk
from tkinter import messagebox


class LoginView:
    def __init__(self, root):
        self.root = root

        self.root.title("Sistema de Comunicação por Gestos")
        self.root.geometry("400x300")

        titulo = tk.Label(
            self.root,
            text="Login",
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

    def entrar(self):
        usuario = self.entry_usuario.get()
        senha = self.entry_senha.get()

        if usuario and senha:
            messagebox.showinfo(
                "Login",
                "Dados preenchidos."
            )
        else:
            messagebox.showwarning(
                "Atenção",
                "Preencha usuário e senha."
            )


# Testando a tela
if __name__ == "__main__":
    root = tk.Tk()
    LoginView(root)
    root.mainloop()
