from .usuario import Usuario


class Doente(Usuario):
    def __init__(self, login, senha, nome, observacoes,
                 diagnostico, necessidades, idade, alergias,
                 medicacoes):
        super().__init__(login, senha, nome)
        self.observacoes = observacoes
        self.diagnostico = diagnostico
        self.necessidades = necessidades
        self.idade = idade
        self.alergias = alergias
        self.medicacoes = medicacoes
