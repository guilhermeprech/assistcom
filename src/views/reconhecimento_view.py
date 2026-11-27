
import tkinter as tk
import time
from tkinter import messagebox

import cv2
from PIL import Image, ImageTk

from src.controllers.gesto_controller import GestoController
from src.controllers.comunicacao_controller import SessaoComunicacao
from src.audio import ReprodutorAudio


class ReconhecimentoView:
    def __init__(self, root, cuidador_id):
        self.root = root
        self.root.reconhecimento_view = self
        self.cuidador_id = cuidador_id
        self.controller = GestoController()
        self.comunicacao = SessaoComunicacao(cuidador_id, ReprodutorAudio())
        self.proxima_atualizacao = 0

        self.camera_ativa = False
        self.after_id = None
        self.imagem_camera = None

        self.root.title("Reconhecimento de Gestos")
        self.root.geometry("750x800")
        self.root.minsize(700, 750)

        titulo = tk.Label(
            self.root,
            text="Reconhecimento de Gestos",
            font=("Arial", 20)
        )
        titulo.pack(pady=20)
        self.label_estado = tk.Label(self.root, text='Câmera desligada')
        self.label_estado.pack()
        self.label_audio = tk.Label(self.root, text='', wraplength=630)
        self.label_audio.pack()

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
            font=("Arial", -22), wraplength=630
        )
        self.label_mensagem.pack()

        frame_botoes = tk.Frame(self.root)
        frame_botoes.pack(pady=25)

        self.botao_iniciar = tk.Button(
            frame_botoes,
            text="Iniciar Câmera",
            width=15,
            command=self.iniciar_camera
        )
        self.botao_iniciar.pack(side="left", padx=10)

        self.botao_parar = tk.Button(
            frame_botoes,
            text="Parar Câmera",
            width=15,
            command=self.parar_camera,
            state="disabled"
        )
        self.botao_parar.pack(side="left", padx=10)

        self.root.protocol(
            "WM_DELETE_WINDOW",
            self.fechar_janela
        )

    def iniciar_camera(self):
        if self.camera_ativa:
            return

        try:
            self.controller.carregar_gestos_cadastrados(self.cuidador_id)
            self.controller.iniciar_reconhecimento()
        except Exception as erro:
            messagebox.showerror(
                "Erro na câmera",
                str(erro),
                parent=self.root
            )
            return

        self.camera_ativa = True
        self.label_estado.config(text='Câmera ativa — processamento local')
        self.label_audio.config(text='')

        self.botao_iniciar.config(state="disabled")
        self.botao_parar.config(state="normal")

        self.label_gesto.config(
            text="Aguardando gesto..."
        )

        self.label_mensagem.config(
            text="Mostre sua mão para a câmera"
        )

        self.atualizar_camera()

    def atualizar_camera(self):
        if not self.camera_ativa:
            return

        self.after_id = None

        try:
            if time.monotonic() >= self.proxima_atualizacao:
                self.controller.carregar_gestos_cadastrados(self.cuidador_id)
                self.proxima_atualizacao = time.monotonic() + 0.5
            frame, gesto = self.controller.processar_frame()

            if frame is None:
                self.parar_camera()
                return

            frame_rgb = cv2.cvtColor(
                frame,
                cv2.COLOR_BGR2RGB
            )

            imagem = Image.fromarray(frame_rgb)
            imagem.thumbnail((630, 330))

            self.imagem_camera = ImageTk.PhotoImage(imagem)

            self.area_camera.config(
                image=self.imagem_camera,
                text="",
                width=630,
                height=330
            )

            self.label_gesto.config(
                text=gesto
            )

            mensagem, erro_audio = self.comunicacao.atualizar(gesto)
            self.label_mensagem.config(text=mensagem)
            self.label_audio.config(text=erro_audio)

        except Exception as erro:
            self.parar_camera()
            messagebox.showerror(
                "Erro no reconhecimento",
                str(erro),
                parent=self.root
            )
            return

        if self.camera_ativa:
            self.after_id = self.root.after(
                30,
                self.atualizar_camera
            )

    def parar_camera(self):
        self.camera_ativa = False

        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

        self.controller.parar_reconhecimento()
        self.comunicacao.parar()
        self.label_estado.config(text='Câmera desligada')
        self.label_audio.config(text='')

        self.imagem_camera = None

        self.area_camera.config(
            image="",
            text="Câmera desligada",
            width=70,
            height=20
        )

        self.botao_iniciar.config(state="normal")
        self.botao_parar.config(state="disabled")

        self.label_gesto.config(
            text="Nenhum gesto reconhecido"
        )

        self.label_mensagem.config(
            text="Câmera desligada"
        )

    def fechar_janela(self):
        self.parar_camera()
        self.root.destroy()
