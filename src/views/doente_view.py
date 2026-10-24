import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk

from src.controllers.usuario_controller import buscar_dados_doente, salvar_dados_doente
from src.controllers.usuario_controller import listar_pacientes_sem_cuidador, vincular_paciente


class DoenteView:
    def __init__(self, root, usuario_id):
        self.root = root
        self.usuario_id = usuario_id

        self.root.title("Cadastro do Paciente")
        self.root.geometry("500x850")

        titulo = tk.Label(self.root, text="Dados do Paciente", font=("Arial", 20))
        titulo.pack(pady=20)

        tk.Label(self.root, text="Nome").pack()
        self.entry_nome = tk.Entry(self.root, width=40)
        self.entry_nome.pack(pady=5)

        tk.Label(self.root, text="Idade").pack()
        self.entry_idade = tk.Entry(self.root, width=40)
        self.entry_idade.pack(pady=5)

        tk.Label(self.root, text="Diagnóstico").pack()
        self.entry_diagnostico = tk.Entry(self.root, width=40)
        self.entry_diagnostico.pack(pady=5)

        tk.Label(self.root, text="Necessidades").pack()
        self.entry_necessidades = tk.Entry(self.root, width=40)
        self.entry_necessidades.pack(pady=5)

        tk.Label(self.root, text="Alergias").pack()
        self.entry_alergias = tk.Entry(self.root, width=40)
        self.entry_alergias.pack(pady=5)

        tk.Label(self.root, text="Medicações").pack()
        self.entry_medicacoes = tk.Entry(self.root, width=40)
        self.entry_medicacoes.pack(pady=5)

        tk.Label(self.root, text="Observações").pack()
        self.text_observacoes = tk.Text(self.root, width=40, height=4)
        self.text_observacoes.pack(pady=5)

        botao_salvar = tk.Button(
            self.root, text="Salvar", width=20, command=self.salvar
        )
        botao_salvar.pack(pady=20)
        self.carregar()

    def carregar(self):
        try:
            dados = buscar_dados_doente(self.usuario_id)
        except (sqlite3.Error, ValueError):
            messagebox.showerror("Erro", "Não foi possível carregar os dados.")
            self.root.destroy()
            return

        if dados is None:
            self.pacientes_legados = listar_pacientes_sem_cuidador()
            if self.pacientes_legados and not hasattr(self, 'seletor_paciente'):
                tk.Label(self.root, text='Ou vincule um cadastro existente sem cuidador:').pack()
                self.seletor_paciente = ttk.Combobox(self.root, state='readonly', width=40,
                    values=[f'{p[0]} — {p[1]}' for p in self.pacientes_legados])
                self.seletor_paciente.pack()
                self.botao_vincular = tk.Button(self.root, text='Vincular paciente existente', command=self.vincular)
                self.botao_vincular.pack(pady=5)
            return

        campos = [
            self.entry_nome,
            self.entry_idade,
            self.entry_diagnostico,
            self.entry_necessidades,
            self.entry_alergias,
            self.entry_medicacoes,
        ]

        for campo, valor in zip(campos, dados[:6]):
            campo.delete(0, tk.END)
            campo.insert(0, "" if valor is None else str(valor))

        self.text_observacoes.delete("1.0", tk.END)
        self.text_observacoes.insert("1.0", dados[6] or "")

    def vincular(self):
        indice = self.seletor_paciente.current()
        if indice < 0:
            return
        try:
            vincular_paciente(self.usuario_id, self.pacientes_legados[indice][0])
        except (sqlite3.Error, ValueError) as erro:
            messagebox.showerror('Paciente', str(erro), parent=self.root)
            return
        self.seletor_paciente.config(state='disabled')
        self.botao_vincular.config(state='disabled')
        self.carregar()

    def salvar(self):
        nome = self.entry_nome.get().strip()
        idade_texto = self.entry_idade.get().strip()

        if not nome:
            messagebox.showwarning("Atenção", "Preencha o nome.")
            return

        try:
            idade = int(idade_texto)
            if idade < 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Atenção", "Informe uma idade inteira e não negativa."
            )
            return

        try:
            salvar_dados_doente(
                self.usuario_id,
                nome,
                idade,
                self.entry_diagnostico.get().strip(),
                self.entry_necessidades.get().strip(),
                self.entry_alergias.get().strip(),
                self.entry_medicacoes.get().strip(),
                self.text_observacoes.get("1.0", "end-1c").strip(),
            )
        except (sqlite3.Error, ValueError):
            messagebox.showerror("Erro", "Não foi possível salvar os dados.")
            return

        messagebox.showinfo("Sucesso", "Dados salvos!")
