
import tkinter as tk
from tkinter import messagebox

import cv2
from PIL import Image, ImageTk

from src.models.reconhecimento import Gesto
from src.models.caracteristicas_gesto import normalizar_landmarks
from src.controllers.cadastro_gesto_controller import cadastrar_gesto


class CadastroMovimentoView:
    TOTAL_AMOSTRAS = 10

    def __init__(self, root, cuidador_id):
        self.root = root
        self.root.captura_view = self
        self.cuidador_id = cuidador_id
        self.reconhecimento = Gesto()

        self.camera_ativa = False
        self.after_id = None
        self.imagem_camera = None
        self.amostras = []

        self.root.title("Cadastrar movimento")
        self.root.geometry("750x780")
        self.root.minsize(700, 700)

        tk.Label(
            self.root,
            text="Cadastrar movimento",
            font=("Arial", 20)
        ).pack(pady=15)

        tk.Label(self.root, text="Nome do movimento").pack()

        self.nome = tk.Entry(self.root, width=45)
        self.nome.pack(pady=5)

        tk.Label(self.root, text="Mensagem do movimento").pack()

        self.mensagem = tk.Entry(self.root, width=45)
        self.mensagem.pack(pady=5)

        self.area_camera = tk.Label(
            self.root,
            text="Câmera desligada",
            width=70,
            height=20,
            relief="solid",
            borderwidth=1
        )
        self.area_camera.pack(pady=15)

        self.label_amostras = tk.Label(
            self.root,
            text=f"Amostras capturadas: 0/{self.TOTAL_AMOSTRAS}"
        )
        self.label_amostras.pack(pady=5)
        self.label_estado = tk.Label(root, text='Câmera desligada')
        self.label_estado.pack()

        botoes_camera = tk.Frame(self.root)
        botoes_camera.pack(pady=10)

        self.botao_iniciar = tk.Button(
            botoes_camera,
            text="Iniciar câmera",
            command=self.iniciar_camera
        )
        self.botao_iniciar.pack(side="left", padx=5)

        self.botao_capturar = tk.Button(
            botoes_camera,
            text="Capturar amostra",
            command=self.capturar_amostra,
            state="disabled"
        )
        self.botao_capturar.pack(side="left", padx=5)

        self.botao_parar = tk.Button(
            botoes_camera,
            text="Parar câmera",
            command=self.parar_camera,
            state="disabled"
        )
        self.botao_parar.pack(side="left", padx=5)

        tk.Button(
            self.root,
            text="Salvar movimento",
            command=self.salvar_movimento
        ).pack(pady=15)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_janela
        )

    def iniciar_camera(self):
        if self.camera_ativa:
            return

        try:
            self.reconhecimento.iniciar_captura()
        except Exception as erro:
            messagebox.showerror(
                "Câmera",
                str(erro),
                parent=self.root
            )
            return

        self.camera_ativa = True
        self.label_estado.config(text='Câmera ativa — processamento local')
        self.botao_iniciar.config(state="disabled")
        self.botao_parar.config(state="normal")

        if len(self.amostras) < self.TOTAL_AMOSTRAS:
            self.botao_capturar.config(state="normal")

        self.atualizar_camera()

    def atualizar_camera(self):
        if not self.camera_ativa:
            return

        self.after_id = None

        try:
            frame, orientacao = self.reconhecimento.processar_frame()
            self.label_estado.config(text=f'Câmera ativa — {orientacao}')

            if frame is None:
                self.parar_camera()
                return

            imagem_rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            imagem = Image.fromarray(imagem_rgb)
            imagem.thumbnail((630, 330))

            self.imagem_camera = ImageTk.PhotoImage(imagem)

            self.area_camera.config(
                image=self.imagem_camera,
                text="",
                width=630,
                height=330
            )

        except Exception as erro:
            self.parar_camera()
            messagebox.showerror(
                "Câmera",
                str(erro),
                parent=self.root
            )
            return

        if self.camera_ativa:
            self.after_id = self.root.after(
                30,
                self.atualizar_camera
            )

    def capturar_amostra(self):
        landmarks = self.reconhecimento.ultimos_landmarks

        if landmarks is None:
            messagebox.showwarning(
                "Captura",
                "Mostre a mão para a câmera.",
                parent=self.root
            )
            return

        try:
            caracteristicas = normalizar_landmarks(landmarks)
        except ValueError as erro:
            messagebox.showwarning(
                "Captura",
                str(erro),
                parent=self.root
            )
            return

        self.amostras.append(caracteristicas)

        total = len(self.amostras)

        self.label_amostras.config(
            text=f"Amostras capturadas: {total}/{self.TOTAL_AMOSTRAS}"
        )

        if total >= self.TOTAL_AMOSTRAS:
            self.botao_capturar.config(state="disabled")

    def salvar_movimento(self):
        if len(self.amostras) < self.TOTAL_AMOSTRAS:
            messagebox.showwarning(
                "Cadastro",
                "Capture as 10 amostras antes de salvar.",
                parent=self.root
            )
            return

        try:
            cadastrar_gesto(
                self.cuidador_id,
                self.nome.get(),
                self.mensagem.get(),
                self.amostras
            )
        except Exception as erro:
            messagebox.showerror(
                "Cadastro",
                str(erro),
                parent=self.root
            )
            return

        messagebox.showinfo(
            "Cadastro",
            "Movimento cadastrado com sucesso.",
            parent=self.root
        )

        self.parar_camera()
        self.amostras.clear()
        self.nome.delete(0, tk.END)
        self.mensagem.delete(0, tk.END)

        self.label_amostras.config(
            text=f"Amostras capturadas: 0/{self.TOTAL_AMOSTRAS}"
        )

    def parar_camera(self):
        self.camera_ativa = False

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.reconhecimento.parar_captura()
        self.label_estado.config(text='Câmera desligada')

        self.imagem_camera = None
        self.area_camera.config(
            image="",
            text="Câmera desligada",
            width=70,
            height=20
        )

        self.botao_iniciar.config(state="normal")
        self.botao_capturar.config(state="disabled")
        self.botao_parar.config(state="disabled")

    def fechar_janela(self):
        self.parar_camera()
        self.root.destroy()
