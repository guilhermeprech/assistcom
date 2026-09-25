import tkinter as tk
from tkinter import messagebox


class CuidadorView:
    def __init__(self, root):
        self.root = root

        self.root.title("Cadastro do Cuidador")
        self.root.geometry("500x400")

        titulo = tk.Label(
            self.root,
            text="Dados do Cuidador",
            font=("Arial", 20)
        )
        titulo.pack(pady=20)

        tk.Label(self.root, text="Nome").pack()
        self.entry_nome = tk.Entry(
            self.root,
            width=40
        )
        self.entry_nome.pack(pady=5)

        tk.Label(self.root, text="E-mail").pack()
        self.entry_email = tk.Entry(
            self.root,
            width=40
        )
        self.entry_email.pack(pady=5)

        tk.Label(self.root, text="Telefone").pack()
        self.entry_telefone = tk.Entry(
            self.root,
            width=40
        )
        self.entry_telefone.pack(pady=5)

        tk.Label(self.root, text="Usuário relacionado").pack()
        self.entry_usuario = tk.Entry(
            self.root,
            width=40
        )
        self.entry_usuario.pack(pady=5)

        botao_salvar = tk.Button(
            self.root,
            text="Salvar",
            width=20,
            command=self.salvar
        )
        botao_salvar.pack(pady=20)

    def salvar(self):
        nome = self.entry_nome.get()
        email = self.entry_email.get()

        if nome and email:
            messagebox.showinfo(
                "Cuidador",
                "Dados do cuidador preenchidos."
            )
        else:
            messagebox.showwarning(
                "Atenção",
                "Preencha nome e e-mail."
            )


# Testando a tela
if __name__ == "__main__":
    root = tk.Tk()
    CuidadorView(root)
    root.mainloop()
