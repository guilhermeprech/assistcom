class Doente:
    """Pessoa assistida: cadastro clínico, sem credenciais de acesso."""

    def __init__(self, nome, observacoes="", diagnostico="", necessidades="",
                 idade=None, alergias="", medicacoes=""):
        self.nome = nome
        self.observacoes = observacoes
        self.diagnostico = diagnostico
        self.necessidades = necessidades
        self.idade = idade
        self.alergias = alergias
        self.medicacoes = medicacoes
