"""Apresentação e áudio testáveis sem Tk, webcam ou dispositivo de som."""
from src.controllers.mensagem_controller import listar_mensagens
from src.models.gestos_basicos import GESTOS


class SessaoComunicacao:
    def __init__(self, cuidador_id, audio, consultar=listar_mensagens):
        self.cuidador_id = cuidador_id
        self.audio = audio
        self.consultar = consultar
        self.ultima_comunicacao = None
        self.erro_audio = ''

    def atualizar(self, gesto):
        mensagens = self.consultar(self.cuidador_id)
        mensagem = mensagens.get(gesto)
        if not mensagem:
            if self.ultima_comunicacao is not None:
                self.audio.parar()
            self.ultima_comunicacao = None
            self.erro_audio = ''
            return ('Mensagem não configurada' if gesto in GESTOS or gesto in mensagens
                    else gesto), ''
        comunicacao = (gesto, mensagem)
        if comunicacao != self.ultima_comunicacao:
            self.ultima_comunicacao = comunicacao
            self.erro_audio = ''
            try:
                self.audio.reproduzir(mensagem)
            except Exception:
                self.erro_audio = 'Falha de áudio. A mensagem continua disponível na tela.'
        try:
            erro = self.audio.verificar_erro()
            if erro:
                self.erro_audio = erro
        except Exception:
            self.erro_audio = 'Falha de áudio. A mensagem continua disponível na tela.'
        return mensagem, self.erro_audio

    def parar(self):
        self.audio.parar()
        self.ultima_comunicacao = None
        self.erro_audio = ''
