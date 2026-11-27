from contextlib import closing
from types import SimpleNamespace
from unittest.mock import Mock

import numpy as np
import pytest

from src import database
from src.controllers import usuario_controller as usuarios
from src.models.cuidador import Cuidador
from src.models.doente import Doente
from src.models.reconhecimento import Gesto


@pytest.fixture
def ambiente(tmp_path, monkeypatch):
    monkeypatch.setattr(database, 'CAMINHO_BANCO', tmp_path / 'teste.db')
    database.criar_tabelas()
    ana = usuarios.cadastrar_cuidador(Cuidador('ana', 'segredo', 'Ana', '', ''))
    bia = usuarios.cadastrar_cuidador(Cuidador('bia', 'segredo', 'Bia', '', ''))
    paciente = usuarios.cadastrar_doente(Doente('Paciente', idade=65), ana)
    return SimpleNamespace(ana=ana, bia=bia, paciente=paciente)


def pontos_pose(quantidade):
    pontos = [(0.5 + i * 0.005, 0.7, 0.0) for i in range(21)]
    for indice, (ponta, articulacao) in enumerate(((8, 6), (12, 10), (16, 14), (20, 18))):
        pontos[articulacao] = (pontos[articulacao][0], 0.5, 0)
        pontos[ponta] = (pontos[ponta][0], 0.2 if indice < quantidade else 0.8, 0)
    return pontos


@pytest.fixture
def camera_simulada():
    def criar(quantidade=4, luminosidade=120, sem_mao=False, falha=False):
        gesto = Gesto()
        gesto.camera = Mock()
        gesto.camera.read.return_value = (not falha, np.full((32, 32, 3), luminosidade, dtype=np.uint8))
        gesto.detector_maos = Mock()
        landmarks = [SimpleNamespace(x=x, y=y, z=z) for x, y, z in pontos_pose(quantidade)]
        gesto.detector_maos.detect_for_video.return_value = SimpleNamespace(
            hand_landmarks=[] if sem_mao else [landmarks])
        gesto.inicio_tempo = 0
        return gesto
    return criar


@pytest.fixture
def audio_simulado():
    audio = Mock()
    audio.verificar_erro.return_value = None
    return audio
