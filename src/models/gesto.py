class Gesto:
    def __init__(self, nome, mensagem, descricao):
        self.nome = nome
        self.mensagem = mensagem
        self.descricao = descricao

    def capturar_gesto(self):
        pass

    def permitir_webcam(self):
        pass

    def cadastrar_gesto(self, mensagem):
        self.mensagem = mensagem

    def alterar_gesto(self, mensagem):
        self.mensagem = mensagem

    def excluir_gesto(self):
        pass

    def exibir_mensagem(self):
        return self.mensagem

    def reproduzir_audio(self):
        pass
