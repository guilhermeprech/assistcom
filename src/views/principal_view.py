import tkinter as tk


class PrincipalView:
    def __init__(self, root):
        self.root = root

        self.root.title("Sistema de Comunicação por Gestos")
        self.root.geometry("500x400")

        titulo = tk.Label(
            self.root,
            text="Menu Principal",
            font=("Arial", 20)
        )
        titulo.pack(pady=30)

        botao_gesto = tk.Button(
            self.root,
            text="Reconhecer Gesto",
            width=25,
            height=2
        )
        botao_gesto.pack(pady=10)

        botao_cadastrar_gesto = tk.Button(
            self.root,
            text="Cadastrar Gestos",
            width=25,
            height=2
        )
        botao_cadastrar_gesto.pack(pady=10)

        botao_doente = tk.Button(
            self.root,
            text="Dados do Doente",
            width=25,
            height=2
        )
        botao_doente.pack(pady=10)

        botao_sair = tk.Button(
            self.root,
            text="Sair",
            width=25,
            height=2,
            command=self.root.destroy
        )
        botao_sair.pack(pady=10)


# Testando a tela
if __name__ == "__main__":
    root = tk.Tk()
    PrincipalView(root)
    root.mainloop()
