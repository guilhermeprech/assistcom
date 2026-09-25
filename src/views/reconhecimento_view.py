import tkinter as tk


class ReconhecimentoView:
    def __init__(self, root):
        self.root = root

        self.root.title("Reconhecimento de Gestos")
        self.root.geometry("700x600")

        titulo = tk.Label(
            self.root,
            text="Reconhecimento de Gestos",
            font=("Arial", 20)
        )
        titulo.pack(pady=20)

        self.area_camera = tk.Label(
            self.root,
            text="Área da câmera",
            width=70,
            height=20,
            relief="solid",
            borderwidth=1
        )
        self.area_camera.pack(pady=10)

        tk.Label(
            self.root,
            text="Gesto reconhecido:",
            font=("Arial", 12, "bold")
        ).pack(pady=(15, 5))

        self.label_gesto = tk.Label(
            self.root,
            text="Nenhum gesto reconhecido"
        )
        self.label_gesto.pack()

        tk.Label(
            self.root,
            text="Mensagem:",
            font=("Arial", 12, "bold")
        ).pack(pady=(15, 5))

        self.label_mensagem = tk.Label(
            self.root,
            text="Aguardando reconhecimento...",
            font=("Arial", 14)
        )
        self.label_mensagem.pack()

        frame_botoes = tk.Frame(self.root)
        frame_botoes.pack(pady=25)

        botao_iniciar = tk.Button(
            frame_botoes,
            text="Iniciar Câmera",
            width=15,
            command=self.iniciar_camera
        )
        botao_iniciar.pack(side="left", padx=10)

        botao_parar = tk.Button(
            frame_botoes,
            text="Parar Câmera",
            width=15,
            command=self.parar_camera
        )
        botao_parar.pack(side="left", padx=10)

    def iniciar_camera(self):
        self.area_camera.config(
            text="Câmera iniciada"
        )

        self.label_gesto.config(
            text="Aguardando gesto..."
        )

        self.label_mensagem.config(
            text="Aguardando reconhecimento..."
        )

    def parar_camera(self):
        self.area_camera.config(
            text="Câmera parada"
        )

        self.label_gesto.config(
            text="Nenhum gesto reconhecido"
        )

        self.label_mensagem.config(
            text="Câmera desligada"
        )


# Testando a tela
if __name__ == "__main__":
    root = tk.Tk()
    ReconhecimentoView(root)
    root.mainloop()
