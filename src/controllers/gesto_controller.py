
from src.backend_gui.reconhecimento import Gesto


class GestoController:
    def __init__(self):
        self.reconhecimento = Gesto()

    def iniciar_reconhecimento(self):
        self.reconhecimento.iniciar_captura()

    def processar_frame(self):
        return self.reconhecimento.processar_frame()

    def parar_reconhecimento(self):
        self.reconhecimento.parar_captura()
