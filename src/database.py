import sqlite3
from pathlib import Path
from contextlib import closing

CAMINHO_BANCO = Path(__file__).resolve().parent.parent / 'projeto.db'


def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.execute('PRAGMA foreign_keys = ON')
    return conexao


def criar_tabelas():
    conexao = conectar()
    try:
        legado = any(c[1] == 'usuario_id' for c in conexao.execute('PRAGMA table_info(doentes)'))
        if legado:
            with closing(sqlite3.connect(str(CAMINHO_BANCO) + '.antes_pacientes.bak')) as backup:
                conexao.backup(backup)
            conexao.execute('PRAGMA foreign_keys = OFF')
        with conexao:
            conexao.execute('BEGIN IMMEDIATE')
            conexao.execute('''CREATE TABLE IF NOT EXISTS usuarios (
                id INTEGER PRIMARY KEY AUTOINCREMENT, login TEXT UNIQUE NOT NULL,
                senha_hash TEXT NOT NULL, nome TEXT NOT NULL)''')
            if legado:
                for tabela in ('doentes', 'cuidadores', 'gestos', 'erros_captura'):
                    conexao.execute(f'ALTER TABLE {tabela} RENAME TO {tabela}_legado')
            conexao.execute('''CREATE TABLE IF NOT EXISTS doentes (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                observacoes TEXT, diagnostico TEXT, necessidades TEXT,
                idade INTEGER, alergias TEXT, medicacoes TEXT)''')
            conexao.execute('''CREATE TABLE IF NOT EXISTS cuidadores (
                usuario_id INTEGER PRIMARY KEY REFERENCES usuarios(id), email TEXT, telefone TEXT,
                doente_id INTEGER UNIQUE REFERENCES doentes(id))''')
            conexao.execute('''CREATE TABLE IF NOT EXISTS gestos (
                id INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT NOT NULL,
                mensagem TEXT NOT NULL, descricao TEXT,
                doente_id INTEGER REFERENCES doentes(id), UNIQUE(doente_id, nome))''')
            conexao.execute('''CREATE TABLE IF NOT EXISTS amostras_gestos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gesto_id INTEGER NOT NULL REFERENCES gestos(id) ON DELETE CASCADE,
                caracteristicas TEXT NOT NULL)''')
            conexao.execute('''CREATE TABLE IF NOT EXISTS erros_captura (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                gesto_id INTEGER UNIQUE REFERENCES gestos(id), tipo TEXT NOT NULL)''')
            if legado:
                conexao.execute('''INSERT INTO doentes
                    SELECT d.usuario_id, u.nome, d.observacoes, d.diagnostico,
                    d.necessidades, d.idade, d.alergias, d.medicacoes
                    FROM doentes_legado d JOIN usuarios u ON u.id = d.usuario_id''')
                for tabela in ('cuidadores', 'gestos', 'erros_captura'):
                    conexao.execute(f'INSERT INTO {tabela} SELECT * FROM {tabela}_legado')
                conexao.execute('''DELETE FROM usuarios WHERE id IN
                    (SELECT usuario_id FROM doentes_legado) AND id NOT IN
                    (SELECT usuario_id FROM cuidadores)''')
                for tabela in ('erros_captura', 'gestos', 'cuidadores', 'doentes'):
                    conexao.execute(f'DROP TABLE {tabela}_legado')
            if conexao.execute('PRAGMA foreign_key_check').fetchall():
                raise sqlite3.IntegrityError('Vínculos inválidos no banco de dados.')
            conexao.execute('''CREATE TABLE IF NOT EXISTS mensagens (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                doente_id INTEGER NOT NULL REFERENCES doentes(id),
                texto TEXT NOT NULL CHECK(length(trim(texto)) > 0),
                UNIQUE(doente_id, texto))''')
            conexao.execute('''INSERT OR IGNORE INTO mensagens(doente_id, texto)
                SELECT doente_id, trim(mensagem) FROM gestos
                WHERE doente_id IS NOT NULL AND length(trim(mensagem)) > 0''')
    finally:
        conexao.close()
