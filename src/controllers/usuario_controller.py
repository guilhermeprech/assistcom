from src.database import conectar
from src.models.usuario import Usuario
from src.models.cuidador import Cuidador
from src.models.doente import Doente


def cadastrar_usuario(usuario):
    conexao = conectar()

    try:
        cursor = conexao.execute("""
            INSERT INTO usuarios (login, senha_hash, nome)
            VALUES (?, ?, ?)
        """, (usuario.login, usuario.senha, usuario.nome))

        conexao.commit()
        return cursor.lastrowid

    finally:
        conexao.close()


def cadastrar_cuidador(cuidador):
    conexao = conectar()

    try:
        cursor = conexao.execute("""
            INSERT INTO usuarios (login, senha_hash, nome)
            VALUES (?, ?, ?)
        """, (cuidador.login, cuidador.senha, cuidador.nome))

        usuario_id = cursor.lastrowid

        conexao.execute("""
            INSERT INTO cuidadores (usuario_id, email, telefone)
            VALUES (?, ?, ?)
        """, (usuario_id, cuidador.email, cuidador.telefone))

        conexao.commit()
        return usuario_id

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def cadastrar_doente(doente):
    conexao = conectar()

    try:
        cursor = conexao.execute("""
            INSERT INTO usuarios (login, senha_hash, nome)
            VALUES (?, ?, ?)
        """, (doente.login, doente.senha, doente.nome))

        usuario_id = cursor.lastrowid

        conexao.execute("""
            INSERT INTO doentes
            (usuario_id, observacoes, diagnostico,
             necessidades, idade, alergias, medicacoes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            usuario_id,
            doente.observacoes,
            doente.diagnostico,
            doente.necessidades,
            doente.idade,
            doente.alergias,
            doente.medicacoes
        ))

        conexao.commit()
        return usuario_id

    except Exception:
        conexao.rollback()
        raise

    finally:
        conexao.close()


def listar_usuarios():
    conexao = conectar()

    usuarios = conexao.execute("""
        SELECT id, nome, login
        FROM usuarios
    """).fetchall()

    conexao.close()
    return usuarios


def usuario_existe(login):
    conexao = conectar()

    usuario = conexao.execute(
        "SELECT id FROM usuarios WHERE login = ?", (login,)
    ).fetchone()

    conexao.close()

    return usuario is not None


def setup_inicial():
    if not usuario_existe("teste"):
        usuario = Usuario("teste", "1234", "Usuário Teste")
        cadastrar_usuario(usuario)

    if not usuario_existe("maria"):
        cuidador = Cuidador(
            "maria", "1234", "Maria",
            "maria@email.com", "54999999999"
        )
        cadastrar_cuidador(cuidador)

    if not usuario_existe("joao"):
        doente = Doente(
            "joao", "1234", "João",
            "Precisa de acompanhamento",
            "Diagnóstico de exemplo",
            "Ajuda na comunicação",
            65, "Nenhuma", "Nenhuma"
        )
        cadastrar_doente(doente)
