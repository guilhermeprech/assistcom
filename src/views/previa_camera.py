"""Prévia de vídeo elástica, independente das dimensões do frame recebido."""
import tkinter as tk
from PIL import Image


def previa_camera(pai):
    fundo = '#202936'
    espaco = tk.Frame(pai, height=160, background=fundo)
    espaco.pack(fill='both', expand=True, pady=8)
    video = tk.Label(espaco, text='Câmera desligada', background=fundo,
                     foreground='white', borderwidth=0, highlightthickness=0)
    video.place(relwidth=1, relheight=1)
    return video


def layout_camera(pai, *, largura_lateral=680):
    linha = tk.Frame(pai)
    linha.pack(fill='both', expand=True)
    video = tk.Frame(linha)
    controles = tk.Frame(linha)

    def distribuir(evento):
        video.pack_forget()
        controles.pack_forget()
        if evento.width >= largura_lateral:
            controles.pack(side='right', fill='y', padx=(16, 0))
            video.pack(fill='both', expand=True)
        else:
            controles.pack(side='bottom', fill='x')
            video.pack(fill='both', expand=True)

    linha.bind('<Configure>', distribuir)
    return previa_camera(video), controles


def ajustar_imagem(imagem, largura, altura):
    escala = min(max(1, largura) / imagem.width, max(1, altura) / imagem.height)
    tamanho = (max(1, round(imagem.width * escala)), max(1, round(imagem.height * escala)))
    return imagem.resize(tamanho, Image.Resampling.BILINEAR)
