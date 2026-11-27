"""Execute com python -m exemplos.interface para explorar os estados do tema."""
import tkinter as tk
from tkinter import messagebox, ttk

from src.views.acessibilidade import ERRO, PRIMARIA, campo, configurar, painel, titulo


def main():
    janela = tk.Tk()
    configurar(janela)
    janela.title("AssistCom · Demonstração da interface")
    janela.geometry("480x560")
    corpo = painel(janela)
    titulo(corpo, "Componentes da interface")
    entrada = campo(corpo, "Mensagem de exemplo")
    estado = tk.Label(corpo, anchor="w", justify="left")
    estado.pack(fill="x", pady=(0, 8))
    progresso = ttk.Progressbar(corpo, mode="indeterminate")

    def concluir():
        progresso.stop()
        progresso.pack_forget()
        estado.configure(text="Mensagem pronta.", fg=PRIMARIA)
        enviar.state(["!disabled"])

    def enviar_mensagem():
        if not entrada.get().strip():
            estado.configure(text="Digite uma mensagem para continuar.", fg=ERRO)
            entrada.focus_set()
            return
        enviar.state(["disabled"])
        estado.configure(text="Preparando mensagem…", fg=PRIMARIA)
        progresso.pack(fill="x", before=enviar, pady=8)
        progresso.start(30)
        janela.after(1400, concluir)

    enviar = ttk.Button(corpo, text="Preparar mensagem", style="Principal.TButton",
                        command=enviar_mensagem)
    enviar.pack(fill="x", pady=8)
    ttk.Button(corpo, text="Abrir aviso", command=lambda: messagebox.showinfo(
        "AssistCom", "Exemplo de aviso ao cuidador.", parent=janela)).pack(fill="x")
    entrada.focus_set()
    janela.mainloop()


if __name__ == "__main__":
    main()
