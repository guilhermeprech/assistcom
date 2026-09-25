import tkinter as tk
from tkinter import messagebox


class GestoView:
    def __init__(self, root):
        self.root = root

        self.root.title("Cadastro de Gestos")
        self.root.geometry("500x400")

        titulo = tk.Label(
            self.root,
            text="Cadastro de Gestos",
            font=("Arial", 20)
        )
        titulo.pack(pady=20)

        tk.Label(self.root, text="Nome do Gesto").pack()
        self.entry_nome = tk.Entry(
            self.root,
            width=40
        )
        self.entry_nome.pack(pady=5)

        tk.Label(self.root, text="Mensagem Associada").pack()
        self.entry_mensagem = tk.Entry(
            self.root,
            width=40
        )
        self.entry_mensagem.pack(pady=5)

        tk.Label(
            self.root,
            text="Descrição / Dados para reconhecimento"
        ).pack()

        self.text_descricao = tk.Text(
            self.root,
            width=40,
            height=5
        )
        self.text_descricao.pack(pady=5)

        botao_salvar = tk.Button(
            self.root,
            text="Salvar Gesto",
            width=20,
            command=self.salvar
        )
        botao_salvar.pack(pady=20)

    def salvar(self):
        nome = self.entry_nome.get()
        mensagem = self.entry_mensagem.get()

        if nome and mensagem:
            messagebox.showinfo(
                "Gesto",
                "Dados do gesto preenchidos."
            )
        else:
            messagebox.showwarning(
                "Atenção",
                "Preencha o nome e a mensagem do gesto."
            )


# Testando a tela
if __name__ == "__main__":
    root = tk.Tk()
    GestoView(root)
    root.mainloop()
