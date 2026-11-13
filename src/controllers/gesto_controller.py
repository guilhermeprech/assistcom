from src.models.reconhecimento import Gesto
from src.controllers.cadastro_gesto_controller import buscar_amostras_gestos


class GestoController:
    def __init__(self):
        self.reconhecimento = Gesto()

    def iniciar_reconhecimento(self):
        self.reconhecimento.iniciar_captura()

    def processar_frame(self):
        return self.reconhecimento.processar_frame()

    def parar_reconhecimento(self):
        self.reconhecimento.parar_captura()

    def carregar_gestos_cadastrados(self, cuidador_id):
        amostras = buscar_amostras_gestos(cuidador_id)
        self.reconhecimento.configurar_amostras(amostras)
