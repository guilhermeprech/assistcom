from src.views.acessibilidade import painel, TITULO

from src.views.previa_camera import layout_camera, ajustar_imagem

import tkinter as tk
from tkinter import messagebox, ttk

import cv2
from PIL import Image, ImageTk

from src.models.reconhecimento import Gesto
from src.models.caracteristicas_gesto import normalizar_landmarks
from src.controllers.cadastro_gesto_controller import cadastrar_gesto


class CadastroMovimentoView:
    TOTAL_AMOSTRAS = 10

    def __init__(self, root, cuidador_id, *, corpo=None):
        self.root = root
        self.cuidador_id = cuidador_id
        self.reconhecimento = Gesto()

        self.camera_ativa = False
        self.after_id = None
        self.imagem_camera = None
        self.amostras = []

        integrado = corpo is not None
        if corpo is None:
            root.title("Cadastrar movimento")
            corpo = painel(root, expandir=True)
        self.corpo = corpo

        tk.Label(
            self.corpo,
            text="Gestos e frases" if integrado else "Cadastrar movimento",
            font=TITULO
        ).pack(pady=8)

        self.area_camera, controles = layout_camera(self.corpo, largura_lateral=420 if integrado else 680)
        self.controles = controles
        tk.Label(controles, text="Nome do movimento").pack(anchor="w")
        self.nome = tk.Entry(controles, width=20)
        self.nome.pack(fill="x", pady=(0, 8))
        tk.Label(controles, text="Frase falada").pack(anchor="w")
        self.mensagem = tk.Entry(controles, width=20)
        self.mensagem.pack(fill="x", pady=(0, 8))

        self.botao_salvar = ttk.Button(controles, style="Principal.TButton", text="Salvar",
                                       command=self.salvar_movimento)
        self.botao_salvar.pack(fill="x", pady=4)

        self.label_amostras = tk.Label(
            controles,
            text=f"Amostras capturadas: 0/{self.TOTAL_AMOSTRAS}"
        )
        self.label_amostras.pack(pady=5)
        self.label_estado = tk.Label(controles, text='Câmera desligada', wraplength=212)
        self.label_estado.pack()

        pai_botoes = self.area_camera.master.master if integrado else controles
        botoes_camera = self.botoes_camera = tk.Frame(pai_botoes)
        botoes_camera.pack(side="bottom", fill="x", pady=4)

        self.botao_iniciar = ttk.Button(
            botoes_camera,
            text="Iniciar câmera",
            command=self.iniciar_camera
        )
        self.botao_iniciar.pack(fill="x", pady=2)

        self.botao_capturar = ttk.Button(
            botoes_camera,
            text="Capturar amostra",
            command=self.capturar_amostra,
            state="disabled"
        )
        self.botao_capturar.pack(fill="x", pady=2)

        self.botao_parar = ttk.Button(
            botoes_camera,
            text="Parar câmera",
            command=self.parar_camera,
            state="disabled"
        )
        self.botao_parar.pack(fill="x", pady=2)


    def iniciar_camera(self):
        if self.camera_ativa:
            return

        self.label_estado.config(text="Iniciando câmera…")
        self.root.update_idletasks()
        try:
            self.reconhecimento.iniciar_captura()
        except Exception as erro:
            self.label_estado.config(text="Falha ao iniciar a câmera")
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
            imagem = ajustar_imagem(imagem, self.area_camera.winfo_width(),
                                    self.area_camera.winfo_height())

            self.imagem_camera = ImageTk.PhotoImage(imagem)

            self.area_camera.config(
                image=self.imagem_camera,
                text=""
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
            text="Câmera desligada"
        )

        self.botao_iniciar.config(state="normal")
        self.botao_capturar.config(state="disabled")
        self.botao_parar.config(state="disabled")

    def ao_deixar(self):
        self.parar_camera()
