
import math


def normalizar_landmarks(landmarks):
    #ajusta os pontos da mão para facilitar a comparação dos gestos
    if landmarks is None or len(landmarks) != 21:
        raise ValueError("São necessários 21 pontos da mão.")

    pulso = landmarks[0]
    base_indicador = landmarks[5]
    base_mindinho = landmarks[17]

    # usa a largura da palma como referência
    escala = math.dist(base_indicador, base_mindinho)

    if escala < 1e-6:
        raise ValueError("Não foi possível normalizar a mão.")

    caracteristicas = []

    # ajusta cada ponto em relação ao pulso e ao tamanho da mão
    for ponto in landmarks:
        caracteristicas.extend([
            (ponto[0] - pulso[0]) / escala,
            (ponto[1] - pulso[1]) / escala,
            (ponto[2] - pulso[2]) / escala
        ])

    return caracteristicas

def distancia_gestos(amostra1, amostra2):
    if len(amostra1) != 63 or len(amostra2) != 63:
        raise ValueError("As amostras devem conter 63 valores.")

    return math.sqrt(
        sum(
            (valor1 - valor2) ** 2
            for valor1, valor2 in zip(amostra1, amostra2)
        ) / 63
    )