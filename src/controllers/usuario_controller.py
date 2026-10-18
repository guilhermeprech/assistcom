from src.database import conectar
from src.models.cuidador import Cuidador
from src.models.doente import Doente
from src.models.usuario import Usuario
from src.seguranca import PREFIXO, gerar_hash, verificar_senha


def cadastrar_usuario(usuario):
    conexao = conectar()

    try:
        cursor = conexao.execute(
            """
            INSERT INTO usuarios (login, senha_hash, nome)
            VALUES (?, ?, ?)
        """,
            (usuario.login, gerar_hash(usuario.senha), usuario.nome),
        )

        conexao.commit()
        return cursor.lastrowid

    finally:
        conexao.close()


def cadastrar_cuidador(cuidador):
    conexao = conectar()

    try:
        cursor = conexao.execute(
            """
            INSERT INTO usuarios (login, senha_hash, nome)
            VALUES (?, ?, ?)
        """,
            (cuidador.login, gerar_hash(cuidador.senha), cuidador.nome),
        )

        usuario_id = cursor.lastrowid

        conexao.execute(
            """
            INSERT INTO cuidadores (usuario_id, email, telefone)
            VALUES (?, ?, ?)
        """,
            (usuario_id, cuidador.email, cuidador.telefone),
        )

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
        cursor = conexao.execute(
            """
            INSERT INTO usuarios (login, senha_hash, nome)
            VALUES (?, ?, ?)
        """,
            (doente.login, gerar_hash(doente.senha), doente.nome),
        )

        usuario_id = cursor.lastrowid

        conexao.execute(
            """
            INSERT INTO doentes
            (usuario_id, observacoes, diagnostico,
             necessidades, idade, alergias, medicacoes)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """,
            (
                usuario_id,
                doente.observacoes,
                doente.diagnostico,
                doente.necessidades,
                doente.idade,
                doente.alergias,
                doente.medicacoes,
            ),
        )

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


def migrar_senhas_legadas():
    """Converte as senhas em texto dos cadastros antigos em uma transação."""
    conexao = conectar()
    try:
        with conexao:
            for usuario_id, senha in conexao.execute(
                "SELECT id, senha_hash FROM usuarios"
            ).fetchall():
                if not senha.startswith(PREFIXO):
                    conexao.execute(
                        "UPDATE usuarios SET senha_hash = ? WHERE id = ?",
                        (gerar_hash(senha), usuario_id),
                    )
    finally:
        conexao.close()


def autenticar_usuario(login, senha):
    if not login.strip() or not senha:
        return None
    conexao = conectar()
    try:
        usuario = conexao.execute(
            """SELECT u.id, u.nome, u.login, u.senha_hash,
                      CASE WHEN c.usuario_id IS NOT NULL THEN 'cuidador'
                           WHEN d.usuario_id IS NOT NULL THEN 'doente'
                           ELSE 'usuario' END
               FROM usuarios u
               LEFT JOIN cuidadores c ON c.usuario_id = u.id
               LEFT JOIN doentes d ON d.usuario_id = u.id
               WHERE u.login = ?""",
            (login.strip(),),
        ).fetchone()
        if usuario is None or not verificar_senha(senha, usuario[3]):
            return None
        return dict(id=usuario[0], nome=usuario[1], login=usuario[2], perfil=usuario[4])
    finally:
        conexao.close()


def setup_inicial():
    if not usuario_existe("teste"):
        usuario = Usuario("teste", "1234", "Usuário Teste")
        cadastrar_usuario(usuario)

    if not usuario_existe("maria"):
        cuidador = Cuidador("maria", "1234", "Maria", "maria@email.com", "54999999999")
        cadastrar_cuidador(cuidador)

    if not usuario_existe("joao"):
        doente = Doente(
            "joao",
            "1234",
            "João",
            "Precisa de acompanhamento",
            "Diagnóstico de exemplo",
            "Ajuda na comunicação",
            65,
            "Nenhuma",
            "Nenhuma",
        )
        cadastrar_doente(doente)


def buscar_dados_doente(usuario_id):
    conexao = conectar()

    try:
        return conexao.execute(
            """
            SELECT u.nome, d.idade, d.diagnostico,
                   d.necessidades, d.alergias,
                   d.medicacoes, d.observacoes
            FROM usuarios u
            LEFT JOIN doentes d ON d.usuario_id = u.id
            WHERE u.id = ?
        """,
            (usuario_id,),
        ).fetchone()
    finally:
        conexao.close()


def salvar_dados_doente(
    usuario_id,
    nome,
    idade,
    diagnostico,
    necessidades,
    alergias,
    medicacoes,
    observacoes,
):
    conexao = conectar()

    try:
        with conexao:
            conexao.execute(
                """
                UPDATE usuarios SET nome = ? WHERE id = ?
            """,
                (nome, usuario_id),
            )

            conexao.execute(
                """
                INSERT INTO doentes (
                    usuario_id, idade, diagnostico, necessidades,
                    alergias, medicacoes, observacoes
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                ON CONFLICT(usuario_id) DO UPDATE SET
                    idade = excluded.idade,
                    diagnostico = excluded.diagnostico,
                    necessidades = excluded.necessidades,
                    alergias = excluded.alergias,
                    medicacoes = excluded.medicacoes,
                    observacoes = excluded.observacoes
            """,
                (
                    usuario_id,
                    idade,
                    diagnostico,
                    necessidades,
                    alergias,
                    medicacoes,
                    observacoes,
                ),
            )
    finally:
        conexao.close()
