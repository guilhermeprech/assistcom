
import json
import math
from contextlib import closing

from src.database import conectar
from src.controllers.usuario_controller import _paciente_do_cuidador


def cadastrar_gesto(cuidador_id, nome, mensagem, amostras):
    nome = nome.strip()
    mensagem = mensagem.strip()

    if not nome or not mensagem:
        raise ValueError("Preencha o nome e a mensagem do gesto.")

    if not amostras:
        raise ValueError("Capture pelo menos uma amostra do gesto.")

    for amostra in amostras:
        if (len(amostra) != 63 or any(type(valor) not in (int, float) or
                                     not math.isfinite(valor) for valor in amostra)):
            raise ValueError("A amostra deve conter 63 valores.")

    with closing(conectar()) as conexao:
        with conexao:
            doente_id = _paciente_do_cuidador(conexao, cuidador_id)

            if doente_id is None:
                raise ValueError("Cadastre um paciente primeiro.")

            existente = conexao.execute(
                """SELECT id FROM gestos
                   WHERE doente_id = ? AND nome = ?""",
                (doente_id, nome)
            ).fetchone()

            if existente:
                raise ValueError("Já existe um gesto com esse nome.")

            cursor = conexao.execute(
                """INSERT INTO gestos (nome, mensagem, doente_id)
                   VALUES (?, ?, ?)""",
                (nome, mensagem, doente_id)
            )

            gesto_id = cursor.lastrowid
            conexao.execute('INSERT OR IGNORE INTO mensagens(doente_id,texto) VALUES (?,?)',
                            (doente_id, mensagem))

            for amostra in amostras:
                conexao.execute(
                    """INSERT INTO amostras_gestos
                       (gesto_id, caracteristicas)
                       VALUES (?, ?)""",
                    (gesto_id, json.dumps(amostra))
                )

            return gesto_id


def listar_gestos(cuidador_id):
    with closing(conectar()) as conexao:
        doente_id = _paciente_do_cuidador(conexao, cuidador_id)

        if doente_id is None:
            return []

        return conexao.execute(
            """SELECT g.id, g.nome, g.mensagem,
                      COUNT(a.id) AS total_amostras
               FROM gestos g
               LEFT JOIN amostras_gestos a ON a.gesto_id = g.id
               WHERE g.doente_id = ?
               GROUP BY g.id, g.nome, g.mensagem
               ORDER BY g.nome""",
            (doente_id,)
        ).fetchall()

def buscar_amostras_gestos(cuidador_id):
    with closing(conectar()) as conexao:
        doente_id = _paciente_do_cuidador(conexao, cuidador_id)

        if doente_id is None:
            return []

        registros = conexao.execute(
            """
            SELECT g.nome, a.caracteristicas
            FROM gestos g
            JOIN amostras_gestos a ON a.gesto_id = g.id
            WHERE g.doente_id = ?
            ORDER BY g.id, a.id
            """,
            (doente_id,)
        ).fetchall()

        amostras = []

        for nome, caracteristicas in registros:
            pontos = json.loads(caracteristicas)

            if isinstance(pontos, list) and len(pontos) == 63:
                amostras.append((nome, pontos))

        return amostras


def editar_gesto(cuidador_id, gesto_id, nome, mensagem):
    nome = nome.strip()
    mensagem = mensagem.strip()

    if not nome or not mensagem:
        raise ValueError("Preencha o nome e a mensagem do gesto.")

    with closing(conectar()) as conexao:
        with conexao:
            doente_id = _paciente_do_cuidador(conexao, cuidador_id)

            if doente_id is None:
                raise ValueError("Paciente não encontrado.")

            gesto = conexao.execute(
                """SELECT id FROM gestos
                   WHERE id = ? AND doente_id = ?""",
                (gesto_id, doente_id)
            ).fetchone()

            if gesto is None:
                raise ValueError("Gesto não encontrado.")

            duplicado = conexao.execute(
                """SELECT id FROM gestos
                   WHERE doente_id = ? AND nome = ? AND id != ?""",
                (doente_id, nome, gesto_id)
            ).fetchone()

            if duplicado:
                raise ValueError("Já existe um gesto com esse nome.")

            conexao.execute(
                """UPDATE gestos
                   SET nome = ?, mensagem = ?
                   WHERE id = ? AND doente_id = ?""",
                (nome, mensagem, gesto_id, doente_id)
            )
            conexao.execute('INSERT OR IGNORE INTO mensagens(doente_id,texto) VALUES (?,?)',
                            (doente_id, mensagem))


def excluir_gesto(cuidador_id, gesto_id):
    with closing(conectar()) as conexao:
        with conexao:
            doente_id = _paciente_do_cuidador(conexao, cuidador_id)

            if doente_id is None:
                raise ValueError("Paciente não encontrado.")

            cursor = conexao.execute(
                """DELETE FROM gestos
                   WHERE id = ? AND doente_id = ?""",
                (gesto_id, doente_id)
            )

            if cursor.rowcount == 0:
                raise ValueError("Gesto não encontrado.")
