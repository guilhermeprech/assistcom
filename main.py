import tkinter as tk
from tkinter import messagebox

from src.database import criar_tabelas
from src.controllers.usuario_controller import setup_inicial, listar_usuarios


def mostrar_usuarios():
    usuarios = listar_usuarios()

    texto = ""

    for usuario in usuarios:
        texto += f"ID: {usuario[0]} - Nome: {usuario[1]} - Login: {usuario[2]}\n"

    messagebox.showinfo("Usuários cadastrados", texto)


def main():
    criar_tabelas()
    setup_inicial()

    janela = tk.Tk()
    janela.title("Sistema de Comunicação por Gestos")
    janela.geometry("450x300")

    titulo = tk.Label(
        janela,
        text="Sistema de Comunicação por Gestos",
        font=("Arial", 14)
    )
    titulo.pack(pady=30)

    botao = tk.Button(
        janela,
        text="Listar Usuários",
        command=mostrar_usuarios
    )
    botao.pack(pady=10)

    janela.mainloop()


if __name__ == "__main__":
    main()
