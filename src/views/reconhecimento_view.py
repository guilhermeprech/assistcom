from src.views.acessibilidade import arredondar_botoes, marca, TITULO

from src.views.previa_camera import layout_camera, ajustar_imagem

import tkinter as tk
import time
from tkinter import messagebox, ttk

import cv2
from PIL import Image, ImageTk

from src.controllers.gesto_controller import GestoController
from src.controllers.comunicacao_controller import SessaoComunicacao
from src.audio import ReprodutorAudio


class ReconhecimentoView:
    def __init__(self, root, cuidador_id):
        self.root = root
        self.cuidador_id = cuidador_id
        self.controller = GestoController()
        self.comunicacao = SessaoComunicacao(cuidador_id, ReprodutorAudio())
        self.proxima_atualizacao = 0

        self.camera_ativa = False
        self.after_id = None
        self.imagem_camera = None

        self.root.title("Reconhecimento de Gestos")
        self.corpo = tk.Frame(root, padx=16, pady=8)
        self.corpo.pack(fill="both", expand=True)
        arredondar_botoes(root)
        marca(self.corpo, False)

        titulo = tk.Label(
            self.corpo,
            text="Reconhecimento de Gestos",
            font=TITULO
        )
        titulo.pack(pady=8)
        self.area_camera, controles = layout_camera(self.corpo, largura_lateral=540)
        frame_botoes = tk.Frame(controles)
        frame_botoes.pack(pady=8)

        self.botao_iniciar = ttk.Button(
            frame_botoes,
            style="Principal.TButton", text="Iniciar Câmera",
            width=0,
            command=self.iniciar_camera
        )
        self.botao_iniciar.pack(fill="x", pady=2)

        self.botao_parar = ttk.Button(
            frame_botoes,
            text="Parar Câmera",
            width=0,
            command=self.parar_camera,
            state="disabled"
        )
        self.botao_parar.pack(fill="x", pady=2)

        self.label_estado = tk.Label(controles, text='Câmera desligada', wraplength=212)
        self.label_estado.pack()
        self.label_audio = tk.Label(controles, text='', wraplength=212)
        self.label_audio.pack()


        tk.Label(
            controles,
            text="Gesto reconhecido:",
            font=("Arial", 12, "bold")
        ).pack(pady=(8, 0))

        self.label_gesto = tk.Label(
            controles,
            text="Nenhum gesto reconhecido", wraplength=212
        )
        self.label_gesto.pack()

        tk.Label(
            controles,
            text="Mensagem:",
            font=("Arial", 12, "bold")
        ).pack(pady=(8, 0))

        self.label_mensagem = tk.Label(
            controles,
            text="Aguardando reconhecimento...",
            font=("Arial", -22), wraplength=212
        )
        self.label_mensagem.pack()

    def iniciar_camera(self):
        if self.camera_ativa:
            return

        self.label_estado.config(text="Iniciando câmera…")
        self.root.update_idletasks()
        try:
            self.controller.carregar_gestos_cadastrados(self.cuidador_id)
            self.controller.iniciar_reconhecimento()
        except Exception as erro:
            self.label_estado.config(text="Falha ao iniciar a câmera")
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
            imagem = ajustar_imagem(imagem, self.area_camera.winfo_width(),
                                    self.area_camera.winfo_height())

            self.imagem_camera = ImageTk.PhotoImage(imagem)

            self.area_camera.config(
                image=self.imagem_camera,
                text=""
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
            text="Câmera desligada"
        )

        self.botao_iniciar.config(state="normal")
        self.botao_parar.config(state="disabled")

        self.label_gesto.config(
            text="Nenhum gesto reconhecido"
        )

        self.label_mensagem.config(
            text="Câmera desligada"
        )

    def ao_deixar(self):
        self.parar_camera()
