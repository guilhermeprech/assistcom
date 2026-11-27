"""Tema AssistCom e componentes compartilhados pelas janelas Tk."""
from pathlib import Path
import tkinter as tk
import tkinter.font as tkfont
from tkinter import ttk

FUNDO = '#F1F3F6'
SUPERFICIE = '#FFFFFF'
TEXTO = '#062C4D'
PRIMARIA = '#263B55'
FOCO = '#1463A0'
ERRO = '#982E35'
TAMANHO_TEXTO = -16
TITULO = ('TkDefaultFont', -28, 'bold')


def configurar(root):
    for nome in ('TkDefaultFont', 'TkTextFont', 'TkMenuFont', 'TkHeadingFont'):
        tkfont.nametofont(nome, root=root).configure(size=TAMANHO_TEXTO)
    root.configure(background=FUNDO)
    for chave, valor in {
        '*background': SUPERFICIE, '*foreground': TEXTO,
        '*highlightColor': FOCO, '*highlightBackground': '#909BA9',
        '*Entry.highlightThickness': 2, '*Entry.relief': 'flat', '*Entry.readonlyBackground': '#F1F3F6',
        '*Text.highlightThickness': 2, '*Text.relief': 'flat',
        '*insertBackground': TEXTO, '*selectBackground': PRIMARIA,
        '*selectForeground': SUPERFICIE,
    }.items():
        root.option_add(chave, valor)
    estilo = ttk.Style(root)
    estilo.theme_use('clam')
    estilo.configure('.', font='TkDefaultFont', foreground=TEXTO, background=SUPERFICIE)
    for nome, base, hover, pressionado, texto in (
        ('TButton', '#EDF0F4', '#E0E5ED', '#CBD4E0', TEXTO),
        ('Principal.TButton', PRIMARIA, '#324D6D', '#1A2C43', SUPERFICIE),
    ):
        estilo.configure(nome, background=base, foreground=texto, padding=(14, 5),
                         borderwidth=1, relief='flat', focuscolor=texto)
        estilo.map(nome, background=[('disabled', '#EDF0F3'), ('pressed', pressionado),
                                     ('active', hover)], foreground=[('disabled', '#566171')])
    estilo.configure('Treeview', rowheight=32, fieldbackground=SUPERFICIE)
    estilo.map('Treeview', background=[('selected', PRIMARIA)],
               foreground=[('selected', SUPERFICIE)])
    estilo.configure('TCombobox', padding=6, fieldbackground=SUPERFICIE)


def arredondar_botoes(janela):
    from PIL import Image, ImageDraw, ImageTk

    raiz = janela._root()
    if hasattr(raiz, 'imagens_botoes'):
        return
    raiz.imagens_botoes = []
    estilo = ttk.Style(janela)
    for nome, raio in (('TButton', 15), ('Principal.TButton', 15),
                       ('Menu.TButton', 22), ('Menu.Principal.TButton', 22)):
        menu = nome.startswith('Menu.')
        if menu:
            estilo.configure(nome, padding=(22, 12), font=('TkDefaultFont', -17, 'bold'))
        lado = 2 * raio + 2

        def imagem(estado):
            cor = estilo.lookup(nome, 'background', state=estado)
            tamanho = lado * 4
            base = Image.new('RGBA', (tamanho, tamanho), SUPERFICIE if menu else (0, 0, 0, 0))
            ImageDraw.Draw(base).rounded_rectangle((0, 0, tamanho - 1, tamanho - 1),
                                                  radius=raio * 4, fill=cor)
            foto = ImageTk.PhotoImage(base.resize((lado, lado), Image.Resampling.LANCZOS), master=raiz)
            raiz.imagens_botoes.append(foto)
            return foto

        elemento = nome + '.arredondado'
        estilo.element_create(elemento, 'image', imagem(()),
                              *((estado, imagem((estado,))) for estado in ('disabled', 'pressed', 'active')),
                              border=raio, padding=0, sticky='nsew')
        estilo.layout(nome, [(elemento, {'sticky': 'nsew', 'children': [
            ('Button.padding', {'sticky': 'nsew', 'children': [
                ('Button.focus', {'sticky': 'nsew', 'children': [
                    ('Button.label', {'sticky': 'nsew'})]})]})]})])


def marca(pai, destaque):
    linha = tk.Frame(pai)
    linha.pack(fill='x' if not destaque else 'none', pady=(0, 12 if destaque else 4))
    janela = pai.winfo_toplevel()
    if getattr(janela, 'pode_voltar', False):
        ttk.Button(linha, text='Voltar', command=janela.voltar).pack(side='right')
    from PIL import Image, ImageTk

    tamanho = (220, 190) if destaque else (48, 48)
    imagens = getattr(janela, 'imagens_marca', None)
    if imagens is None:
        imagens = janela.imagens_marca = {}
    if destaque not in imagens:
        caminho = Path(__file__).with_name('assets') / 'assistcom.jpeg'
        with Image.open(caminho) as original:
            escala = original.width / 1254
            area = (52, 132, 1202, 1128) if destaque else (224, 132, 1026, 914)
            imagem = original.crop(tuple(round(valor * escala) for valor in area))
            imagem.thumbnail(tamanho, Image.Resampling.LANCZOS)
            imagens[destaque] = ImageTk.PhotoImage(imagem, master=janela)

    tk.Label(linha, image=imagens[destaque], borderwidth=0).pack(side='left')
    if not destaque:
        tk.Label(linha, text='AssistCom', fg=TEXTO,
                 font=('TkDefaultFont', -16, 'bold')).pack(side='left', padx=6)


def painel(janela, *, destacar_marca=False, expandir=False):
    """Superfície contínua e rolagem apenas quando indispensável."""
    arredondar_botoes(janela)
    if expandir:
        cabecalho = tk.Frame(janela)
        cabecalho.pack(fill='x', padx=16, pady=(8, 0))
        marca(cabecalho, destacar_marca)
    tela = tk.Canvas(janela, bg=SUPERFICIE, highlightthickness=0)
    barra = ttk.Scrollbar(janela, command=tela.yview)
    tela.pack(expand=True, fill='both')
    tela.configure(yscrollcommand=barra.set)
    corpo = tk.Frame(tela)
    if not expandir:
        marca(corpo, destacar_marca)
    item = tela.create_window(0, 0, window=corpo, anchor='n')

    def ajustar(evento=None):
        w, h = tela.winfo_width(), tela.winfo_height()
        largura = max(1, w - 32 if expandir else min(720, w - 48))
        tela.itemconfigure(item, width=largura)
        for filho in corpo.winfo_children():
            if isinstance(filho, tk.Label):
                filho.configure(wraplength=largura)
        altura = corpo.winfo_reqheight()
        if expandir:
            altura = max(altura, h - 24)
            tela.itemconfigure(item, height=altura)
        topo = max(12, (h - altura) // 2)
        tela.coords(item, w / 2, topo)
        total = max(h, topo + altura + 12)
        tela.configure(scrollregion=(0, 0, w, total))
        if total > h and not barra.winfo_manager():
            barra.pack(side='right', fill='y', before=tela)
        elif total <= h and barra.winfo_manager():
            barra.pack_forget()
            tela.yview_moveto(0)

    def mostrar_foco(evento):
        if not str(evento.widget).startswith(str(corpo) + '.'):
            return
        y = evento.widget.winfo_rooty() - tela.winfo_rooty()
        h = evento.widget.winfo_height()
        deslocamento = min(0, y) if y < 0 else max(0, y + h - tela.winfo_height())
        if deslocamento and barra.winfo_manager():
            tela.yview_moveto((tela.canvasy(0) + deslocamento) / (corpo.winfo_height() + 32))

    tela.bind('<Configure>', ajustar)
    corpo.bind('<Configure>', ajustar)
    vinculo = janela.bind('<FocusIn>', mostrar_foco, add='+')
    def rolar(evento):
        if isinstance(evento.widget, (tk.Text, ttk.Treeview, ttk.Combobox)):
            return
        delta = evento.delta
        if delta and barra.winfo_manager():
            tela.yview_scroll(-1 if delta > 0 else 1, 'units')

    roda = janela.bind('<MouseWheel>', rolar, add='+')

    def limpar(evento):
        janela.unbind('<FocusIn>', vinculo)
        janela.unbind('<MouseWheel>', roda)

    corpo.bind('<Destroy>', limpar)
    return corpo


def campo(pai, rotulo, **opcoes):
    tk.Label(pai, text=rotulo).pack(anchor='w')
    entrada = tk.Entry(pai, **opcoes)
    entrada.pack(fill='x', ipady=6, pady=(0, 16))
    return entrada


def titulo(pai, texto):
    tk.Label(pai, text=texto, font=TITULO, anchor='w', justify='left',
             wraplength=260).pack(fill='x', pady=(0, 16))
