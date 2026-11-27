from src.views.acessibilidade import painel, TITULO, campo, titulo
import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.cadastro_gesto_controller import (
    listar_gestos,
    editar_gesto,
    excluir_gesto,
)
from src.views.cadastro_movimento_view import CadastroMovimentoView


class GerenciarGestosView:
    def __init__(self, root, cuidador_id, *, corpo=None, gravar=None):
        self.root = root
        self.cuidador_id = cuidador_id

        self.integrado = corpo is not None
        if corpo is None:
            root.title("Movimentos personalizados")
            corpo = painel(root)
        self.corpo = corpo

        tk.Label(
            self.corpo,
            text="Movimentos personalizados",
            font=TITULO
        ).pack(pady=8)

        tk.Label(
            self.corpo,
            text="Movimentos cadastrados para o paciente"
        ).pack(pady=(0, 10))

        frame_lista = tk.Frame(self.corpo)
        frame_lista.pack(
            fill="both",
            expand=True,
            padx=20,
            pady=10
        )

        self.tabela = ttk.Treeview(
            frame_lista,
            columns=("nome", "mensagem", "amostras"),
            show="headings",
            selectmode="browse"
        )

        self.tabela.heading("nome", text="Gesto")
        self.tabela.heading("mensagem", text="Mensagem")
        self.tabela.heading("amostras", text="Amostras")

        self.tabela.column("nome", width=170)
        self.tabela.column("mensagem", width=350)
        self.tabela.column(
            "amostras",
            width=90,
            anchor="center"
        )

        barra = ttk.Scrollbar(
            frame_lista,
            orient="vertical",
            command=self.tabela.yview
        )

        self.tabela.configure(yscrollcommand=barra.set)

        self.tabela.pack(
            side="left",
            fill="both",
            expand=True
        )

        barra.pack(side="right", fill="y")

        botoes = tk.Frame(self.corpo)
        botoes.pack(pady=8)

        ttk.Button(
            botoes,
            style="Principal.TButton", text="Gravar movimento",
            width=0,
            command=gravar or self.adicionar
        ).pack(side="left", padx=4)

        ttk.Button(
            botoes,
            text="Editar",
            width=0,
            command=self.editar
        ).pack(side="left", padx=4)

        ttk.Button(
            botoes,
            text="Excluir",
            width=0,
            command=self.excluir
        ).pack(side="left", padx=4)

        self.atualizar_lista()

    def atualizar_lista(self):
        for item in self.tabela.get_children():
            self.tabela.delete(item)

        try:
            gestos = listar_gestos(self.cuidador_id)

            for gesto_id, nome, mensagem, amostras in gestos:
                self.tabela.insert(
                    "",
                    "end",
                    iid=str(gesto_id),
                    values=(nome, mensagem, amostras)
                )

        except Exception as erro:
            messagebox.showerror(
                "Gestos",
                str(erro),
                parent=self.root
            )

    def gesto_selecionado(self):
        selecionados = self.tabela.selection()

        if not selecionados:
            messagebox.showwarning(
                "Gestos",
                "Selecione um gesto primeiro.",
                parent=self.root
            )
            return None

        return int(selecionados[0])

    def adicionar(self):
        self.root.abrir_tela(CadastroMovimentoView, self.cuidador_id)

    def editar(self):
        gesto_id = self.gesto_selecionado()

        if gesto_id is None:
            return

        dados = self.tabela.item(str(gesto_id), "values")
        nome_atual = dados[0]
        mensagem_atual = dados[1]

        if self.integrado:
            self.formulario_edicao(self.root, gesto_id, nome_atual, mensagem_atual, pai=self.corpo)
        else:
            self.root.abrir_tela(self.formulario_edicao, gesto_id, nome_atual, mensagem_atual)

    def formulario_edicao(self, janela, gesto_id, nome_atual, mensagem_atual, *, pai=None):
        if pai is None:
            janela.title("Editar gesto")
            corpo = painel(janela)
            fechar = janela.voltar
        else:
            if getattr(self, 'editor', None) is not None and self.editor.winfo_exists():
                self.editor.destroy()
            corpo = self.editor = tk.Frame(pai)
            corpo.pack(fill='x', before=self.tabela.master)
            fechar = corpo.destroy
            ttk.Button(corpo, text="Cancelar", command=fechar).pack(anchor='e')
        titulo(corpo, "Editar gesto")
        campo_nome = campo(corpo, "Nome do gesto")
        campo_nome.insert(0, nome_atual)
        campo_mensagem = campo(corpo, "Mensagem")
        campo_mensagem.insert(0, mensagem_atual)

        def salvar():
            try:
                editar_gesto(
                    self.cuidador_id,
                    gesto_id,
                    campo_nome.get(),
                    campo_mensagem.get()
                )

                fechar()
                if pai is not None:
                    self.atualizar_lista()

            except Exception as erro:
                messagebox.showerror(
                    "Gestos",
                    str(erro),
                    parent=janela
                )

        ttk.Button(
            corpo, style="Principal.TButton",
            text="Salvar alterações",
            width=20,
            command=salvar
        ).pack(pady=8)

        campo_nome.focus_set()

    def excluir(self):
        gesto_id = self.gesto_selecionado()

        if gesto_id is None:
            return

        dados = self.tabela.item(
            str(gesto_id),
            "values"
        )

        nome = dados[0]

        confirmar = messagebox.askyesno(
            "Excluir gesto",
            f"Deseja excluir o gesto '{nome}'?",
            parent=self.root
        )

        if not confirmar:
            return

        try:
            excluir_gesto(
                self.cuidador_id,
                gesto_id
            )

            self.atualizar_lista()

            messagebox.showinfo(
                "Gestos",
                "Gesto excluído com sucesso.",
                parent=self.root
            )

        except Exception as erro:
            messagebox.showerror(
                "Gestos",
                str(erro),
                parent=self.root
            )
