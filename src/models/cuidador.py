from .usuario import Usuario


class Cuidador(Usuario):
    def __init__(self, login, senha, nome, email, telefone):
        super().__init__(login, senha, nome)
        self.email = email
        self.telefone = telefone
