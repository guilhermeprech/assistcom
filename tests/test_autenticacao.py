from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from src import database
from src.controllers import usuario_controller as controller
from src.controllers.mensagem_controller import listar_mensagens, salvar_mensagem, GESTOS
from src.models.cuidador import Cuidador
from src.models.doente import Doente
from src.seguranca import gerar_hash, verificar_senha


class AutenticacaoTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.patch = patch.object(database, 'CAMINHO_BANCO', Path(self.temp.name) / 'teste.db')
        self.patch.start()
        database.criar_tabelas()

    def tearDown(self):
        self.patch.stop()
        self.temp.cleanup()

    def cuidador(self, login='ana'):
        return controller.cadastrar_cuidador(Cuidador(login, ' senha ', login.title(), '', ''))

    def test_hash_e_autenticacao_apenas_cuidador(self):
        primeiro = gerar_hash('senha')
        self.assertNotEqual(primeiro, gerar_hash('senha'))
        self.assertTrue(verificar_senha('senha', primeiro))
        self.assertFalse(verificar_senha('outra', primeiro))
        self.cuidador()
        sessao = controller.autenticar_usuario(' ana ', ' senha ')
        self.assertEqual(sessao['perfil'], 'cuidador')
        self.assertNotIn('senha_hash', sessao)
        self.assertIsNone(controller.autenticar_usuario('ana', 'senha'))
        with closing(database.conectar()) as c, c:
            c.execute('INSERT INTO usuarios(login,senha_hash,nome) VALUES (?,?,?)', ('avulso', gerar_hash('1234'), 'Avulso'))
        self.assertIsNone(controller.autenticar_usuario('avulso', '1234'))

    def test_paciente_sem_conta_e_dados_isolados(self):
        ana = self.cuidador()
        bia = self.cuidador('bia')
        paciente = Doente('João', idade=65)
        self.assertFalse(hasattr(paciente, 'login'))
        paciente_id = controller.cadastrar_doente(paciente, ana)
        self.assertEqual(len(controller.listar_usuarios()), 2)
        self.assertIsNone(controller.buscar_dados_doente(bia))
        self.assertEqual(controller.buscar_dados_doente(ana)[0], 'João')
        controller.salvar_dados_doente(ana, 'João Silva', 66, '', '', '', '', '')
        self.assertEqual(controller.buscar_dados_doente(ana)[:2], ('João Silva', 66))
        self.assertIsNone(controller.autenticar_usuario('joao', '1234'))
        with self.assertRaises(ValueError):
            controller.vincular_paciente(bia, paciente_id)

    def test_mensagens_multiplas_atualizacao_e_isolamento(self):
        ana = self.cuidador()
        bia = self.cuidador('bia')
        with self.assertRaises(ValueError):
            salvar_mensagem(ana, GESTOS[0], 'Água')
        controller.cadastrar_doente(Doente('João', idade=65), ana)
        controller.cadastrar_doente(Doente('José', idade=60), bia)
        for gesto in GESTOS:
            salvar_mensagem(ana, gesto, 'Ajuda')
        salvar_mensagem(ana, GESTOS[0], 'Preciso de água')
        self.assertEqual(len(listar_mensagens(ana)), len(GESTOS))
        self.assertEqual(listar_mensagens(ana)[GESTOS[0]], 'Preciso de água')
        self.assertEqual(listar_mensagens(bia), {})
        with self.assertRaises(ValueError):
            salvar_mensagem(ana, 'gesto livre', 'Água')

    def test_setup_idempotente(self):
        controller.setup_inicial()
        controller.setup_inicial()
        self.assertEqual(len(controller.listar_usuarios()), 1)
        maria = controller.autenticar_usuario('maria', '1234')
        self.assertEqual(controller.buscar_dados_doente(maria['id'])[0], 'João')

    def test_duplicacao_reverte_transacao(self):
        self.cuidador()
        with self.assertRaises(sqlite3.IntegrityError):
            self.cuidador()
        self.assertEqual(len(controller.listar_usuarios()), 1)

    def test_migracao_preserva_vinculos_mensagens_e_paciente_sem_cuidador(self):
        with closing(database.conectar()) as c, c:
            c.execute('PRAGMA foreign_keys = OFF')
            for tabela in ('mensagens', 'amostras_gestos', 'erros_captura', 'gestos', 'cuidadores', 'doentes', 'usuarios'):
                c.execute(f'DROP TABLE {tabela}')
            c.execute('CREATE TABLE usuarios(id INTEGER PRIMARY KEY, login TEXT UNIQUE, senha_hash TEXT, nome TEXT)')
            c.execute('CREATE TABLE doentes(usuario_id INTEGER PRIMARY KEY REFERENCES usuarios(id), observacoes TEXT, diagnostico TEXT, necessidades TEXT, idade INTEGER, alergias TEXT, medicacoes TEXT)')
            c.execute('CREATE TABLE cuidadores(usuario_id INTEGER PRIMARY KEY REFERENCES usuarios(id), email TEXT, telefone TEXT, doente_id INTEGER UNIQUE REFERENCES doentes(usuario_id))')
            c.execute('CREATE TABLE gestos(id INTEGER PRIMARY KEY, nome TEXT, mensagem TEXT, descricao TEXT, doente_id INTEGER UNIQUE REFERENCES doentes(usuario_id))')
            c.execute('CREATE TABLE erros_captura(id INTEGER PRIMARY KEY, gesto_id INTEGER UNIQUE REFERENCES gestos(id), tipo TEXT)')
            c.executemany('INSERT INTO usuarios VALUES (?,?,?,?)', [(1,'maria','1234','Maria'), (2,'joao','1234','João'), (3,'jose','1234','José')])
            c.executemany('INSERT INTO doentes VALUES (?, ?, ?, ?, ?, ?, ?)', [(2,'obs','diag','nec',65,'al','med'), (3,'','','',70,'','')])
            c.execute('INSERT INTO cuidadores VALUES (1, ?, ?, 2)', ('email','telefone'))
            c.execute("INSERT INTO gestos VALUES (1, 'Mao aberta', 'Água', 'descrição', 2)")
            c.execute("INSERT INTO erros_captura VALUES (1,1,'teste')")
        database.criar_tabelas()
        controller.migrar_senhas_legadas()
        database.criar_tabelas()
        controller.migrar_senhas_legadas()
        self.assertTrue(Path(str(database.CAMINHO_BANCO) + '.antes_pacientes.bak').exists())
        self.assertIsNotNone(controller.autenticar_usuario('maria','1234'))
        self.assertIsNone(controller.autenticar_usuario('joao','1234'))
        self.assertEqual(controller.buscar_dados_doente(1)[0], 'João')
        self.assertEqual(listar_mensagens(1), {'Mao aberta':'Água'})
        self.assertEqual(controller.listar_pacientes_sem_cuidador(), [(3, 'José')])
        bia = self.cuidador('bia')
        controller.vincular_paciente(bia, 3)
        self.assertEqual(controller.buscar_dados_doente(bia)[0], 'José')
        with closing(database.conectar()) as c:
            self.assertEqual(c.execute('PRAGMA foreign_key_check').fetchall(), [])
            self.assertEqual(c.execute('SELECT tipo FROM erros_captura').fetchone()[0], 'teste')


if __name__ == '__main__':
    unittest.main()
