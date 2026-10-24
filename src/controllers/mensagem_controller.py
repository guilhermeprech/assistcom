from contextlib import closing
from src.database import conectar
from src.controllers.usuario_controller import _paciente_do_cuidador

GESTOS = ('Mao aberta', 'Punho fechado', 'Tres dedos')


def listar_mensagens(cuidador_id):
    with closing(conectar()) as c:
        doente_id = _paciente_do_cuidador(c, cuidador_id)
        return dict(c.execute('SELECT nome, mensagem FROM gestos WHERE doente_id = ?', (doente_id,)).fetchall())


def salvar_mensagem(cuidador_id, gesto, mensagem):
    if gesto not in GESTOS or not mensagem.strip():
        raise ValueError('Selecione um gesto e preencha a mensagem.')
    with closing(conectar()) as c, c:
        doente_id = _paciente_do_cuidador(c, cuidador_id)
        if doente_id is None:
            raise ValueError('Cadastre o paciente antes de configurar as mensagens.')
        c.execute('''INSERT INTO gestos(nome, mensagem, doente_id) VALUES (?, ?, ?)
            ON CONFLICT(doente_id, nome) DO UPDATE SET mensagem=excluded.mensagem''',
            (gesto, mensagem.strip(), doente_id))
