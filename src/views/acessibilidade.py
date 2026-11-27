"""Fontes em pixels e contraste explícito para os controles da aplicação."""
import tkinter.font as tkfont
from tkinter import ttk

FUNDO = '#FFFFFF'
TEXTO = '#111111'
TAMANHO_TEXTO = -16


def configurar(root):
    for nome in ('TkDefaultFont', 'TkTextFont', 'TkMenuFont', 'TkHeadingFont'):
        tkfont.nametofont(nome, root=root).configure(size=TAMANHO_TEXTO)
    root.configure(background=FUNDO)
    for classe in ('Label', 'Frame', 'Button', 'Entry'):
        root.option_add(f'*{classe}.background', FUNDO)
        root.option_add(f'*{classe}.foreground', TEXTO)
    estilo = ttk.Style(root)
    estilo.theme_use('clam')
    estilo.configure('.', font=('Arial', TAMANHO_TEXTO), foreground=TEXTO, background=FUNDO)
    estilo.configure('Treeview', rowheight=30, fieldbackground=FUNDO)
    estilo.configure('TCombobox', fieldbackground=FUNDO)
