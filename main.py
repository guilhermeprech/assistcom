import tkinter as tk
from src.database import criar_tabelas
from src.controllers.usuario_controller import setup_inicial, migrar_senhas_legadas
from src.views.login_view import LoginView
from src.views.principal_view import PrincipalView
from src.views.acessibilidade import configurar


class Aplicacao:
    def __init__(self, root):
        self.root = root
        self.historico = []
        self.ao_deixar = None
        root.abrir_tela = self.abrir
        root.voltar = self.voltar
        root.protocol('WM_DELETE_WINDOW', self.fechar)
        root.bind('<Escape>', lambda evento: self.voltar())
        largura = min(880, root.winfo_screenwidth() - 32)
        altura = min(728, root.winfo_screenheight() - 88)
        root.geometry(f'{largura}x{altura}')
        self.mostrar_login()

    def limpar_tela(self):
        if self.ao_deixar:
            self.ao_deixar()
            self.ao_deixar = None
        for componente in self.root.winfo_children():
            componente.destroy()

    def exibir(self):
        self.limpar_tela()
        montar, argumentos = self.historico[-1]
        self.root.pode_voltar = len(self.historico) > 1
        tela = montar(self.root, *argumentos)
        if tela is not None:
            self.ao_deixar = getattr(tela, 'ao_deixar', None)

    def abrir(self, montar, *argumentos):
        self.historico.append((montar, argumentos))
        self.exibir()

    def voltar(self):
        if len(self.historico) > 1:
            self.historico.pop()
            self.exibir()

    def fechar(self):
        self.limpar_tela()
        self.root.destroy()

    def mostrar_login(self):
        self.historico.clear()
        self.abrir(LoginView, self.mostrar_menu)

    def mostrar_menu(self, sessao):
        self.historico.clear()
        self.abrir(PrincipalView, sessao, self.mostrar_login)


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
