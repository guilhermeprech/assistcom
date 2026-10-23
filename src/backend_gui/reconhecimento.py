
import cv2
import mediapipe as mp

from src.backend_gui.erro_captura import ErroCaptura


class Gesto:
    def __init__(self):
        self.erro_captura = ErroCaptura()
        self.camera = None
        self.detector_maos = None
        self.mp_maos = mp.solutions.hands
        self.mp_desenho = mp.solutions.drawing_utils

    def permitir_webcam(self):
        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            camera.release()
            return None

        return camera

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

    def interpretar_gesto(self, quantidade_dedos, polegar_levantado):
        if quantidade_dedos == 4:
            return "Mao aberta"

        if quantidade_dedos == 0:
            return "Punho fechado"

        if quantidade_dedos == 3:
            return "Tres dedos"

        return self.erro_captura.gesto_nao_reconhecido()

    def iniciar_captura(self):
        if self.camera is not None:
            return

        self.camera = self.permitir_webcam()

        if self.camera is None:
            raise RuntimeError(
                self.erro_captura.camera_indisponivel()
            )

        try:
            self.detector_maos = self.mp_maos.Hands(
                static_image_mode=False,
                max_num_hands=1,
                min_detection_confidence=0.5,
                min_tracking_confidence=0.5
            )
        except Exception:
            self.parar_captura()
            raise

    def processar_frame(self):
        if self.camera is None or self.detector_maos is None:
            return None, "Camera desligada"

        sucesso, frame = self.camera.read()

        if not sucesso:
            raise RuntimeError(
                "Nao foi possivel capturar a imagem."
            )

        frame = cv2.flip(frame, 1)

        frame_rgb = cv2.cvtColor(
            frame,
            cv2.COLOR_BGR2RGB
        )

        resultado = self.detector_maos.process(frame_rgb)
        gesto = "Nenhum gesto"

        if resultado.multi_hand_landmarks:
            mao = resultado.multi_hand_landmarks[0]

            self.mp_desenho.draw_landmarks(
                frame,
                mao,
                self.mp_maos.HAND_CONNECTIONS
            )

            quantidade_dedos = self.contar_dedos(
                mao.landmark
            )

            polegar_levantado = self.verificar_polegar(
                mao.landmark
            )

            gesto = self.interpretar_gesto(
                quantidade_dedos,
                polegar_levantado
            )

        return frame, gesto

    def parar_captura(self):
        if self.camera is not None:
            self.camera.release()
            self.camera = None

        if self.detector_maos is not None:
            self.detector_maos.close()
            self.detector_maos = None
