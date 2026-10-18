import cv2
import mediapipe as mp

from erro_captura import ErroCaptura


class Gesto:
    def __init__(self):
        self.erro_captura = ErroCaptura()

    def permitir_webcam(self):
        camera = cv2.VideoCapture(0)

        if not camera.isOpened():
            return None

        return camera

    def contar_dedos(self, landmarks):
        dedos = 0

        # Indicador
        if landmarks[8].y < landmarks[6].y:
            dedos += 1

        # Medio
        if landmarks[12].y < landmarks[10].y:
            dedos += 1

        # Anelar
        if landmarks[16].y < landmarks[14].y:
            dedos += 1

        # Minimo
        if landmarks[20].y < landmarks[18].y:
            dedos += 1

        return dedos

    def verificar_polegar(self, landmarks):
        return landmarks[4].y < landmarks[3].y

    def interpretar_gesto(self, quantidade_dedos, polegar_levantado):
        if polegar_levantado and quantidade_dedos == 0:
            return "Fechar camera"

        if quantidade_dedos == 4:
            return "Mao aberta"

        if quantidade_dedos == 0:
            return "Punho fechado"

        if quantidade_dedos == 3:
            return "Tres dedos"

        return self.erro_captura.gesto_nao_reconhecido()

    def capturar_gesto(self):
        camera = self.permitir_webcam()

        if camera is None:
            print(self.erro_captura.camera_indisponivel())
            return

        mp_maos = mp.solutions.hands
        mp_desenho = mp.solutions.drawing_utils

        with mp_maos.Hands(
            static_image_mode=False,
            max_num_hands=1,
            min_detection_confidence=0.5,
            min_tracking_confidence=0.5
        ) as detector_maos:

            while True:
                sucesso, frame = camera.read()

                if not sucesso:
                    print("Nao foi possivel capturar a imagem.")
                    break

                frame = cv2.flip(frame, 1)

                frame_rgb = cv2.cvtColor(
                    frame,
                    cv2.COLOR_BGR2RGB
                )

                resultado = detector_maos.process(frame_rgb)

                gesto = "Nenhum gesto"

                if resultado.multi_hand_landmarks:
                    mao = resultado.multi_hand_landmarks[0]

                    mp_desenho.draw_landmarks(
                        frame,
                        mao,
                        mp_maos.HAND_CONNECTIONS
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

                    if gesto == "Fechar camera":
                        cv2.putText(
                            frame,
                            "Fechando camera...",
                            (20, 50),
                            cv2.FONT_HERSHEY_SIMPLEX,
                            1,
                            (0, 255, 0),
                            2
                        )

                        cv2.imshow(
                            "AssistCom - pressione Q para sair",
                            frame
                        )

                        cv2.waitKey(1000)
                        break

                cv2.putText(
                    frame,
                    gesto,
                    (20, 50),
                    cv2.FONT_HERSHEY_SIMPLEX,
                    1,
                    (0, 255, 0),
                    2
                )

                cv2.imshow(
                    "AssistCom - pressione Q para sair",
                    frame
                )

                if cv2.waitKey(1) & 0xFF == ord("q"):
                    break

        camera.release()
        cv2.destroyAllWindows()