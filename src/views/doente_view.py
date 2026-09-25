import tkinter as tk
from tkinter import messagebox


class DoenteView:
    def __init__(self, root):
        self.root = root

        self.root.title("Cadastro do Doente")
        self.root.geometry("500x500")

        titulo = tk.Label(
            self.root,
            text="Dados do Doente",
            font=("Arial", 20)
        )
        titulo.pack(pady=20)

        tk.Label(self.root, text="Nome").pack()
        self.entry_nome = tk.Entry(self.root, width=40)
        self.entry_nome.pack(pady=5)

        tk.Label(self.root, text="Idade").pack()
        self.entry_idade = tk.Entry(self.root, width=40)
        self.entry_idade.pack(pady=5)

        tk.Label(self.root, text="Diagnóstico").pack()
        self.entry_diagnostico = tk.Entry(self.root, width=40)
        self.entry_diagnostico.pack(pady=5)

        tk.Label(self.root, text="Necessidades").pack()
        self.entry_necessidades = tk.Entry(self.root, width=40)
        self.entry_necessidades.pack(pady=5)

        tk.Label(self.root, text="Alergias").pack()
        self.entry_alergias = tk.Entry(self.root, width=40)
        self.entry_alergias.pack(pady=5)

        tk.Label(self.root, text="Medicações").pack()
        self.entry_medicacoes = tk.Entry(self.root, width=40)
        self.entry_medicacoes.pack(pady=5)

        tk.Label(self.root, text="Observações").pack()
        self.text_observacoes = tk.Text(
            self.root,
            width=40,
            height=4
        )
        self.text_observacoes.pack(pady=5)

        botao_salvar = tk.Button(
            self.root,
            text="Salvar",
            width=20,
            command=self.salvar
        )
        botao_salvar.pack(pady=20)

    def salvar(self):
        messagebox.showinfo(
            "Cadastro",
            "Dados preenchidos."
        )


# Testando a tela
if __name__ == "__main__":
    root = tk.Tk()
    DoenteView(root)
    root.mainloop()
