"""Poses básicas de uma mão em posição vertical, independentes da câmera."""

GESTOS = ('Mao aberta', 'Punho fechado', 'Um dedo', 'Dois dedos', 'Tres dedos')


def classificar_pose(landmarks):
    if landmarks is None or len(landmarks) != 21:
        return None
    estendidos = tuple(landmarks[p][1] < landmarks[a][1]
                       for p, a in ((8, 6), (12, 10), (16, 14), (20, 18)))
    return {
        (True, True, True, True): GESTOS[0],
        (False, False, False, False): GESTOS[1],
        (True, False, False, False): GESTOS[2],
        (True, True, False, False): GESTOS[3],
        (True, True, True, False): GESTOS[4],
    }.get(estendidos)
