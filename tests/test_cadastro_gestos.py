
import sqlite3

import pytest

from src.controllers import cadastro_gesto_controller as controller


@pytest.fixture
def banco_teste(tmp_path, monkeypatch):
    caminho = tmp_path / "teste_gestos.db"

    def conectar_teste():
        conexao = sqlite3.connect(caminho)
        conexao.execute("PRAGMA foreign_keys = ON")
        return conexao

    with conectar_teste() as conexao:
        conexao.execute("""
            CREATE TABLE gestos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                mensagem TEXT NOT NULL,
                doente_id INTEGER NOT NULL,
                UNIQUE(doente_id, nome)
            )
        """)

        conexao.execute("""
            CREATE TABLE amostras_gestos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gesto_id INTEGER NOT NULL
                    REFERENCES gestos(id) ON DELETE CASCADE,
                caracteristicas TEXT NOT NULL
            )
        """)
        conexao.execute('''CREATE TABLE mensagens (
            id INTEGER PRIMARY KEY, doente_id INTEGER, texto TEXT,
            UNIQUE(doente_id,texto))''')

    monkeypatch.setattr(controller, "conectar", conectar_teste)
    monkeypatch.setattr(
        controller,
        "_paciente_do_cuidador",
        lambda conexao, cuidador_id: 1
    )

    return conectar_teste


def test_cadastrar_gesto(banco_teste):
    amostras = [[0.5] * 63, [0.7] * 63]

    gesto_id = controller.cadastrar_gesto(
        1,
        "Dois dedos",
        "Preciso de ajuda",
        amostras
    )

    assert gesto_id > 0

    gestos = controller.listar_gestos(1)

    assert len(gestos) == 1
    assert gestos[0][1] == "Dois dedos"
    assert gestos[0][2] == "Preciso de ajuda"
    assert gestos[0][3] == 2


def test_impedir_gesto_duplicado(banco_teste):
    amostras = [[0.5] * 63]

    controller.cadastrar_gesto(
        1, "Dois dedos", "Preciso de ajuda", amostras
    )

    with pytest.raises(ValueError, match="Já existe"):
        controller.cadastrar_gesto(
            1, "Dois dedos", "Outra mensagem", amostras
        )


def test_impedir_amostra_invalida(banco_teste):
    with pytest.raises(ValueError, match="63 valores"):
        controller.cadastrar_gesto(
            1,
            "Dois dedos",
            "Preciso de ajuda",
            [[0.5] * 10]
        )


def test_listar_gestos_sem_cadastro(banco_teste):
    assert controller.listar_gestos(1) == []


def test_editar_gesto(banco_teste):
    gesto_id = controller.cadastrar_gesto(
        1, "Dois dedos", "Preciso de ajuda", [[0.5] * 63]
    )

    controller.editar_gesto(
        1, gesto_id, "Sinal de ajuda", "Preciso de atendimento"
    )

    gestos = controller.listar_gestos(1)

    assert len(gestos) == 1
    assert gestos[0][1] == "Sinal de ajuda"
    assert gestos[0][2] == "Preciso de atendimento"
    assert gestos[0][3] == 1


def test_excluir_gesto(banco_teste):
    gesto_id = controller.cadastrar_gesto(
        1, "Dois dedos", "Preciso de ajuda", [[0.5] * 63]
    )

    controller.excluir_gesto(1, gesto_id)

    assert controller.listar_gestos(1) == []

    with banco_teste() as conexao:
        total = conexao.execute(
            "SELECT COUNT(*) FROM amostras_gestos"
        ).fetchone()[0]

    assert total == 0
