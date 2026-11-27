from contextlib import closing
from src.database import conectar
from src.models.cuidador import Cuidador
from src.models.doente import Doente
from src.seguranca import PREFIXO, gerar_hash, verificar_senha


def cadastrar_cuidador(cuidador):
    if not cuidador.login.strip() or not cuidador.nome.strip() or not cuidador.senha.strip():
        raise ValueError('Preencha nome, usuário e senha.')
    with closing(conectar()) as c, c:
        cursor = c.execute('INSERT INTO usuarios(login, senha_hash, nome) VALUES (?, ?, ?)',
                           (cuidador.login.strip(), gerar_hash(cuidador.senha), cuidador.nome.strip()))
        usuario_id = cursor.lastrowid
        c.execute('INSERT INTO cuidadores(usuario_id, email, telefone) VALUES (?, ?, ?)',
                  (usuario_id, cuidador.email, cuidador.telefone))
        return usuario_id


def listar_usuarios():
    with closing(conectar()) as c:
        return c.execute('SELECT id, nome, login FROM usuarios').fetchall()


def usuario_existe(login):
    with closing(conectar()) as c:
        return c.execute('SELECT id FROM usuarios WHERE login = ?', (login,)).fetchone() is not None


def migrar_senhas_legadas():
    with closing(conectar()) as c, c:
        for usuario_id, senha in c.execute('SELECT id, senha_hash FROM usuarios').fetchall():
            if not senha.startswith(PREFIXO):
                c.execute('UPDATE usuarios SET senha_hash = ? WHERE id = ?', (gerar_hash(senha), usuario_id))


def autenticar_usuario(login, senha):
    if not login.strip() or not senha:
        return None
    with closing(conectar()) as c:
        usuario = c.execute('''SELECT u.id, u.nome, u.login, u.senha_hash
            FROM usuarios u JOIN cuidadores c ON c.usuario_id = u.id
            WHERE u.login = ?''', (login.strip(),)).fetchone()
        if usuario is None or not verificar_senha(senha, usuario[3]):
            return None
        return dict(id=usuario[0], nome=usuario[1], login=usuario[2], perfil='cuidador')


def _paciente_do_cuidador(c, cuidador_id):
    cuidador = c.execute('SELECT doente_id FROM cuidadores WHERE usuario_id = ?', (cuidador_id,)).fetchone()
    if cuidador is None:
        raise ValueError('Conta de cuidador não encontrada.')
    return cuidador[0]


def buscar_dados_doente(cuidador_id):
    with closing(conectar()) as c:
        doente_id = _paciente_do_cuidador(c, cuidador_id)
        return c.execute('''SELECT nome, idade, diagnostico, necessidades,
            alergias, medicacoes, observacoes FROM doentes WHERE id = ?''', (doente_id,)).fetchone()


def listar_pacientes_sem_cuidador():
    with closing(conectar()) as c:
        return c.execute('''SELECT id, nome FROM doentes WHERE id NOT IN
            (SELECT doente_id FROM cuidadores WHERE doente_id IS NOT NULL)''').fetchall()


def vincular_paciente(cuidador_id, paciente_id):
    with closing(conectar()) as c, c:
        c.execute('BEGIN IMMEDIATE')
        if _paciente_do_cuidador(c, cuidador_id) is not None:
            raise ValueError('Esta conta já possui um paciente.')
        if not c.execute('SELECT id FROM doentes WHERE id = ?', (paciente_id,)).fetchone():
            raise ValueError('Paciente não encontrado.')
        if c.execute('SELECT usuario_id FROM cuidadores WHERE doente_id = ?', (paciente_id,)).fetchone():
            raise ValueError('Paciente já vinculado a outro cuidador.')
        c.execute('UPDATE cuidadores SET doente_id = ? WHERE usuario_id = ?', (paciente_id, cuidador_id))


def salvar_dados_doente(cuidador_id, nome, idade, diagnostico, necessidades, alergias, medicacoes, observacoes):
    if not nome.strip() or type(idade) is not int or idade < 0:
        raise ValueError('Informe nome e idade inteira não negativa.')
    valores = (nome.strip(), idade, diagnostico, necessidades, alergias, medicacoes, observacoes)
    with closing(conectar()) as c, c:
        doente_id = _paciente_do_cuidador(c, cuidador_id)
        if doente_id is None:
            cursor = c.execute('''INSERT INTO doentes
                (nome, idade, diagnostico, necessidades, alergias, medicacoes, observacoes)
                VALUES (?, ?, ?, ?, ?, ?, ?)''', valores)
            doente_id = cursor.lastrowid
            c.execute('UPDATE cuidadores SET doente_id = ? WHERE usuario_id = ?', (doente_id, cuidador_id))
        else:
            c.execute('''UPDATE doentes SET nome=?, idade=?, diagnostico=?, necessidades=?,
                alergias=?, medicacoes=?, observacoes=? WHERE id=?''', (*valores, doente_id))
        return doente_id


def cadastrar_doente(doente, cuidador_id):
    return salvar_dados_doente(cuidador_id, doente.nome, doente.idade, doente.diagnostico,
                              doente.necessidades, doente.alergias, doente.medicacoes, doente.observacoes)


def setup_inicial():
    # Não modifica contas nem vínculos de bancos já existentes.
    with closing(conectar()) as c:
        if c.execute('SELECT COUNT(*) FROM usuarios').fetchone()[0] or c.execute('SELECT COUNT(*) FROM doentes').fetchone()[0]:
            return
    cuidador_id = cadastrar_cuidador(Cuidador('maria', '1234', 'Maria', 'maria@email.com', '54999999999'))
    cadastrar_doente(Doente('João', 'Precisa de acompanhamento', 'Diagnóstico de exemplo',
                           'Ajuda na comunicação', 65, 'Nenhuma', 'Nenhuma'), cuidador_id)
