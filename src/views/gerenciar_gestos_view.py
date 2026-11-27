import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.cadastro_gesto_controller import (
    listar_gestos,
    editar_gesto,
    excluir_gesto,
)
from src.views.cadastro_movimento_view import CadastroMovimentoView


class GerenciarGestosView:
    def __init__(self, root, cuidador_id):
        self.root = root
        self.cuidador_id = cuidador_id
        self.root.protocol('WM_DELETE_WINDOW', self.fechar)

        self.root.title("Gerenciar gestos")
        self.root.geometry("760x500")
        self.root.minsize(650, 420)

        tk.Label(
            self.root,
            text="Gerenciar gestos",
            font=("Arial", 20)
        ).pack(pady=20)

        tk.Label(
            self.root,
            text="Movimentos cadastrados para o paciente"
        ).pack(pady=(0, 10))

        frame_lista = tk.Frame(self.root)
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

        botoes = tk.Frame(self.root)
        botoes.pack(pady=20)

        tk.Button(
            botoes,
            text="Adicionar",
            width=15,
            command=self.adicionar
        ).pack(side="left", padx=5)

        tk.Button(
            botoes,
            text="Editar",
            width=15,
            command=self.editar
        ).pack(side="left", padx=5)

        tk.Button(
            botoes,
            text="Excluir",
            width=15,
            command=self.excluir
        ).pack(side="left", padx=5)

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

    def fechar(self):
        for janela in self.root.winfo_children():
            captura = getattr(janela, 'captura_view', None)
            if captura:
                captura.fechar_janela()
        self.root.destroy()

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
        janela = tk.Toplevel(self.root)

        CadastroMovimentoView(
            janela,
            self.cuidador_id
        )

        def atualizar_ao_fechar(evento):
            if evento.widget is janela:
                self.atualizar_lista()

        janela.bind("<Destroy>", atualizar_ao_fechar)

    def editar(self):
        gesto_id = self.gesto_selecionado()

        if gesto_id is None:
            return

        dados = self.tabela.item(str(gesto_id), "values")
        nome_atual = dados[0]
        mensagem_atual = dados[1]

        janela = tk.Toplevel(self.root)
        janela.title("Editar gesto")
        janela.geometry("420x260")
        janela.resizable(False, False)

        tk.Label(
            janela,
            text="Editar gesto",
            font=("Arial", 18)
        ).pack(pady=15)

        tk.Label(
            janela,
            text="Nome do gesto"
        ).pack()

        campo_nome = tk.Entry(janela, width=40)
        campo_nome.insert(0, nome_atual)
        campo_nome.pack(pady=5)

        tk.Label(
            janela,
            text="Mensagem"
        ).pack()

        campo_mensagem = tk.Entry(janela, width=40)
        campo_mensagem.insert(0, mensagem_atual)
        campo_mensagem.pack(pady=5)

        def salvar():
            try:
                editar_gesto(
                    self.cuidador_id,
                    gesto_id,
                    campo_nome.get(),
                    campo_mensagem.get()
                )

                self.atualizar_lista()
                janela.destroy()

            except Exception as erro:
                messagebox.showerror(
                    "Gestos",
                    str(erro),
                    parent=janela
                )

        tk.Button(
            janela,
            text="Salvar alterações",
            width=20,
            command=salvar
        ).pack(pady=20)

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
