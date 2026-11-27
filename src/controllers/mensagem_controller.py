from contextlib import closing
from src.database import conectar
from src.controllers.usuario_controller import _paciente_do_cuidador

from src.models.gestos_basicos import GESTOS


def listar_mensagens(cuidador_id):
    with closing(conectar()) as c:
        doente_id = _paciente_do_cuidador(c, cuidador_id)
        return dict(c.execute('SELECT nome, mensagem FROM gestos WHERE doente_id = ?', (doente_id,)).fetchall())


def salvar_mensagem(cuidador_id, gesto, mensagem):
    if not gesto or not mensagem.strip():
        raise ValueError('Selecione um gesto e preencha a mensagem.')
    with closing(conectar()) as c, c:
        doente_id = _paciente_do_cuidador(c, cuidador_id)
        if doente_id is None:
            raise ValueError('Cadastre o paciente antes de configurar as mensagens.')
        if gesto not in GESTOS and not c.execute(
                'SELECT 1 FROM gestos WHERE doente_id=? AND nome=?', (doente_id, gesto)).fetchone():
            raise ValueError('Selecione um gesto cadastrado.')
        c.execute('INSERT OR IGNORE INTO mensagens(doente_id,texto) VALUES (?,?)',
                  (doente_id, mensagem.strip()))
        c.execute('''INSERT INTO gestos(nome, mensagem, doente_id) VALUES (?, ?, ?)
            ON CONFLICT(doente_id, nome) DO UPDATE SET mensagem=excluded.mensagem''',
            (gesto, mensagem.strip(), doente_id))


def cadastrar_mensagem(cuidador_id, texto):
    if not texto.strip():
        raise ValueError('A mensagem é obrigatória.')
    with closing(conectar()) as c, c:
        paciente = _paciente_do_cuidador(c, cuidador_id)
        if paciente is None:
            raise ValueError('Cadastre o paciente primeiro.')
        c.execute('INSERT OR IGNORE INTO mensagens(doente_id,texto) VALUES (?,?)',
                  (paciente, texto.strip()))
        return c.execute('SELECT id FROM mensagens WHERE doente_id=? AND texto=?',
                         (paciente, texto.strip())).fetchone()[0]


def listar_catalogo(cuidador_id):
    with closing(conectar()) as c:
        paciente = _paciente_do_cuidador(c, cuidador_id)
        return c.execute('SELECT id,texto FROM mensagens WHERE doente_id=? ORDER BY texto',
                         (paciente,)).fetchall()


def associar_mensagem(cuidador_id, gesto, mensagem_id):
    with closing(conectar()) as c, c:
        paciente = _paciente_do_cuidador(c, cuidador_id)
        registro = c.execute('SELECT texto FROM mensagens WHERE id=? AND doente_id=?',
                             (mensagem_id, paciente)).fetchone()
        if not registro or not gesto:
            raise ValueError('Selecione um gesto e uma mensagem do paciente.')
        if gesto not in GESTOS and not c.execute(
                'SELECT 1 FROM gestos WHERE doente_id=? AND nome=?', (paciente, gesto)).fetchone():
            raise ValueError('Selecione um gesto cadastrado.')
        c.execute('''INSERT INTO gestos(nome,mensagem,doente_id) VALUES (?,?,?)
            ON CONFLICT(doente_id,nome) DO UPDATE SET mensagem=excluded.mensagem''',
                  (gesto, registro[0], paciente))
