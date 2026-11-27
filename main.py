import tkinter as tk
from src.database import criar_tabelas
from src.controllers.usuario_controller import setup_inicial, migrar_senhas_legadas
from src.views.login_view import LoginView
from src.views.principal_view import PrincipalView
from src.views.acessibilidade import configurar


class Aplicacao:
    def __init__(self, root):
        self.root = root
        self.sessao = None
        self.mostrar_login()

    def limpar_tela(self):
        self.root.unbind('<Return>')
        for componente in self.root.winfo_children():
            componente.destroy()

    def mostrar_login(self):
        self.sessao = None
        self.limpar_tela()
        LoginView(self.root, self.mostrar_menu)

    def mostrar_menu(self, sessao):
        self.sessao = sessao
        self.limpar_tela()
        PrincipalView(self.root, sessao, self.mostrar_login)


def main():
    criar_tabelas()
    migrar_senhas_legadas()
    setup_inicial()
    janela = tk.Tk()
    configurar(janela)
    Aplicacao(janela)
    janela.mainloop()


if __name__ == '__main__':
    main()
