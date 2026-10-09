import sqlite3
from pathlib import Path

CAMINHO_BANCO = Path(__file__).resolve().parent.parent / "projeto.db"


def conectar():
    conexao = sqlite3.connect(CAMINHO_BANCO)
    conexao.execute("PRAGMA foreign_keys = ON")
    return conexao

def criar_tabelas():
    conexao = conectar()

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS usuarios (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            login TEXT UNIQUE NOT NULL,
            senha_hash TEXT NOT NULL,
            nome TEXT NOT NULL
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS doentes (
            usuario_id INTEGER PRIMARY KEY,
            observacoes TEXT,
            diagnostico TEXT,
            necessidades TEXT,
            idade INTEGER,
            alergias TEXT,
            medicacoes TEXT,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS cuidadores (
            usuario_id INTEGER PRIMARY KEY,
            email TEXT,
            telefone TEXT,
            doente_id INTEGER UNIQUE,
            FOREIGN KEY (usuario_id) REFERENCES usuarios(id),
            FOREIGN KEY (doente_id) REFERENCES doentes(usuario_id)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS gestos (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            mensagem TEXT NOT NULL,
            descricao TEXT,
            doente_id INTEGER UNIQUE,
            FOREIGN KEY (doente_id) REFERENCES doentes(usuario_id)
        )
    """)

    conexao.execute("""
        CREATE TABLE IF NOT EXISTS erros_captura (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            gesto_id INTEGER UNIQUE,
            tipo TEXT NOT NULL,
            FOREIGN KEY (gesto_id) REFERENCES gestos(id)
        )
    """)

    conexao.commit()
    conexao.close()
