from contextlib import closing
import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from src import database
from src.controllers import usuario_controller as controller
from src.models.usuario import Usuario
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

    def test_hash_com_salt_e_senha_incorreta(self):
        primeiro = gerar_hash('minha senha')
        self.assertNotEqual(primeiro, gerar_hash('minha senha'))
        self.assertTrue(verificar_senha('minha senha', primeiro))
        self.assertFalse(verificar_senha('outra', primeiro))
        self.assertFalse(verificar_senha('senha', 'hash-invalido'))

    def test_cadastro_login_e_rejeicao(self):
        controller.cadastrar_usuario(Usuario('ana', ' senha ', 'Ana'))
        sessao = controller.autenticar_usuario(' ana ', ' senha ')
        self.assertEqual(sessao['nome'], 'Ana')
        self.assertEqual(sessao['perfil'], 'usuario')
        self.assertNotIn('senha_hash', sessao)
        self.assertIsNone(controller.autenticar_usuario('ana', 'senha'))
        self.assertIsNone(controller.autenticar_usuario('inexistente', ' senha '))
        self.assertIsNone(controller.autenticar_usuario('', ''))
        with closing(sqlite3.connect(database.CAMINHO_BANCO)) as c, c:
            armazenada = c.execute('SELECT senha_hash FROM usuarios').fetchone()[0]
        self.assertNotEqual(armazenada, ' senha ')

    def test_migracao_preserva_acesso_e_e_idempotente(self):
        with closing(sqlite3.connect(database.CAMINHO_BANCO)) as c, c:
            c.execute('INSERT INTO usuarios(login, senha_hash, nome) VALUES (?, ?, ?)',
                      ('antigo', '1234', 'Antigo'))
        controller.migrar_senhas_legadas()
        self.assertIsNotNone(controller.autenticar_usuario('antigo', '1234'))
        with closing(sqlite3.connect(database.CAMINHO_BANCO)) as c, c:
            antes = c.execute('SELECT senha_hash FROM usuarios').fetchone()[0]
        controller.migrar_senhas_legadas()
        with closing(sqlite3.connect(database.CAMINHO_BANCO)) as c, c:
            depois = c.execute('SELECT senha_hash FROM usuarios').fetchone()[0]
        self.assertEqual(antes, depois)

    def test_perfis_e_setup_sem_duplicacao(self):
        controller.setup_inicial()
        controller.setup_inicial()
        self.assertEqual(len(controller.listar_usuarios()), 3)
        self.assertEqual(controller.autenticar_usuario('maria', '1234')['perfil'], 'cuidador')
        self.assertEqual(controller.autenticar_usuario('joao', '1234')['perfil'], 'doente')

    def test_cadastro_duplicado_nao_cria_perfil_orfao(self):
        controller.cadastrar_usuario(Usuario('ana', '1234', 'Ana'))
        with self.assertRaises(sqlite3.IntegrityError):
            controller.cadastrar_cuidador(Cuidador('ana', 'outra', 'Ana', '', ''))
        self.assertEqual(len(controller.listar_usuarios()), 1)
        with closing(sqlite3.connect(database.CAMINHO_BANCO)) as c, c:
            self.assertEqual(c.execute('SELECT COUNT(*) FROM cuidadores').fetchone()[0], 0)


if __name__ == '__main__':
    unittest.main()

