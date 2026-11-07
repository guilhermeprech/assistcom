
import time
from pathlib import Path

import cv2
import mediapipe as mp

from src.models.erro_captura import ErroCaptura
from src.models.caracteristicas_gesto import (
    normalizar_landmarks,
    distancia_gestos,
)


class Gesto:
    CONEXOES_MAO = [
        (0, 1),
        (1, 2),
        (2, 3),
        (3, 4),
        (0, 5),
        (5, 6),
        (6, 7),
        (7, 8),
        (5, 9),
        (9, 10),
        (10, 11),
        (11, 12),
        (9, 13),
        (13, 14),
        (14, 15),
        (15, 16),
        (16, 17),
        (17, 18),
        (18, 19),
        (19, 20),
        (0, 17),
    ]

    def __init__(self, nome="", mensagem="", descricao=""):
        self.nome = nome
        self.mensagem = mensagem
        self.descricao = descricao

        self.erro_captura = ErroCaptura()
        self.camera = None
        self.detector_maos = None

        # Guarda os 21 pontos da última mão detectada
        self.ultimos_landmarks = None
        self.amostras_cadastradas = []

        self.inicio_tempo = None
        self.ultimo_timestamp = -1

        self.modelo = (
            Path(__file__).resolve().parent
            / "hand_landmarker.task"
        )

    # cadastro de gestos

    def cadastrar_gesto(self, mensagem):
        self.mensagem = mensagem

    def alterar_gesto(self, mensagem):
        self.mensagem = mensagem

    def excluir_gesto(self):
        self.nome = ""
        self.mensagem = ""
        self.descricao = ""

    def exibir_mensagem(self):
        return self.mensagem

    def reproduzir_audio(self):
        raise NotImplementedError(
            "Reproducao de audio ainda nao implementada."
        )

    # webcam

    def permitir_webcam(self):
        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            camera.release()
            return None

        return camera

    # reconhecimento de dedos

    def contar_dedos(self, landmarks):
        dedos = 0

        for ponta, articulacao in [
            (8, 6),
            (12, 10),
            (16, 14),
            (20, 18)
        ]:
            if landmarks[ponta].y < landmarks[articulacao].y:
                dedos += 1

        return dedos

    def verificar_polegar(self, landmarks):
        return landmarks[4].y < landmarks[3].y

    def interpretar_gesto(
        self,
        quantidade_dedos,
        polegar_levantado
    ):
        if quantidade_dedos == 4:
            return "Mao aberta"

        if quantidade_dedos == 0:
            return "Punho fechado"

        if quantidade_dedos == 3:
            return "Tres dedos"

        return self.erro_captura.gesto_nao_reconhecido()

    # inicializar captura

    def iniciar_captura(self):
        if self.camera is not None:
            return

        if not self.modelo.is_file():
            raise FileNotFoundError(
                f"Modelo MediaPipe nao encontrado: {self.modelo}"
            )

        self.camera = self.permitir_webcam()

        if self.camera is None:
            raise RuntimeError(
                self.erro_captura.camera_indisponivel()
            )

        try:
            opcoes = mp.tasks.vision.HandLandmarkerOptions(
                base_options=mp.tasks.BaseOptions(
                    model_asset_path=str(self.modelo)
                ),
                running_mode=mp.tasks.vision.RunningMode.VIDEO,
                num_hands=1,
                min_hand_detection_confidence=0.5,
                min_hand_presence_confidence=0.5,
                min_tracking_confidence=0.5,
            )

            self.detector_maos = (
                mp.tasks.vision.HandLandmarker.create_from_options(
                    opcoes
                )
            )

            self.inicio_tempo = time.monotonic()
            self.ultimo_timestamp = -1
            self.ultimos_landmarks = None

        except Exception:
            self.parar_captura()
            raise

    def capturar_gesto(self):
        return self.processar_frame()

    # desenhar pontos da mão

    def desenhar_mao(self, frame, landmarks):
        altura, largura = frame.shape[:2]

        pontos = [
            (
                int(ponto.x * largura),
                int(ponto.y * altura)
            )
            for ponto in landmarks
        ]

        for inicio, fim in self.CONEXOES_MAO:
            cv2.line(
                frame,
                pontos[inicio],
                pontos[fim],
                (0, 255, 0),
                2
            )

        for ponto in pontos:
            cv2.circle(
                frame,
                ponto,
                4,
                (0, 0, 255),
                -1
            )

    # comparar movimentos cadastrados

    def configurar_amostras(self, amostras):
        self.amostras_cadastradas = amostras

    def reconhecer_gesto_cadastrado(self, landmarks):
        if not self.amostras_cadastradas:
            return None

        caracteristicas = normalizar_landmarks(landmarks)

        melhor_nome = None
        menor_distancia = float("inf")

        for nome, amostra in self.amostras_cadastradas:
            distancia = distancia_gestos(caracteristicas, amostra)

            if distancia < menor_distancia:
                menor_distancia = distancia
                melhor_nome = nome

        # limite inicial para comparar os gestos
        if menor_distancia <= 0.12:
            return melhor_nome

        return None

    # processar imagem da webcam

    def processar_frame(self):
        if self.camera is None or self.detector_maos is None:
            self.ultimos_landmarks = None
            return None, "Camera desligada"

        sucesso, frame = self.camera.read()

        if not sucesso:
            self.ultimos_landmarks = None
            raise RuntimeError(
                "Nao foi possivel capturar a imagem."
            )

        frame = cv2.flip(frame, 1)

        frame_rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        imagem_mp = mp.Image(
            image_format=mp.ImageFormat.SRGB,
            data=frame_rgb
        )

        timestamp = int(
            (time.monotonic() - self.inicio_tempo) * 1000
        )

        timestamp = max(
            timestamp,
            self.ultimo_timestamp + 1
        )

        self.ultimo_timestamp = timestamp

        resultado = self.detector_maos.detect_for_video(
            imagem_mp,
            timestamp
        )

        gesto = "Nenhum gesto"

        # limpa os pontos do frame anterior
        self.ultimos_landmarks = None

        if resultado.hand_landmarks:
            landmarks = resultado.hand_landmarks[0]

            # armazena os 21 pontos da mão
            self.ultimos_landmarks = [
                (ponto.x, ponto.y, ponto.z)
                for ponto in landmarks
            ]

            self.desenhar_mao(frame, landmarks)

            quantidade_dedos = self.contar_dedos(
                landmarks
            )

            polegar_levantado = self.verificar_polegar(
                landmarks
            )

            gesto = self.interpretar_gesto(
                quantidade_dedos,
                polegar_levantado
            )

            gesto_cadastrado = self.reconhecer_gesto_cadastrado(
                self.ultimos_landmarks
            )

            if gesto_cadastrado is not None:
                gesto = gesto_cadastrado

        return frame, gesto

    # encerrar captura

    def parar_captura(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None

        if self.detector_maos is not None:
            self.detector_maos.close()
            self.detector_maos = None

        self.inicio_tempo = None
        self.ultimo_timestamp = -1
        self.ultimos_landmarks = None
