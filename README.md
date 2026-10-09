# Projeto Temático 2

Sistema de comunicação por gestos para auxiliar pessoas com dificuldades de comunicação.

## Tecnologias
- Python
- Tkinter
- SQLite

## Como executar

Instalar as dependências:
```bash
pip install -r requirements.txt
```

Iniciar o programa:
```bash
python main.py
```

## Estrutura
- `models/` — Classes do sistema
- `views/` — Telas
- `controllers/` — Funcionalidades
- `database.py` — Banco de dados
- `main.py` — Inicialização

## Testes
Executar os testes de autenticação em banco temporário:
```bash
python -m unittest discover -s tests -v
```

O programa inicia pelo login. Para demonstração, são criadas as contas
`teste`, `maria` (cuidador) e `joao` (pessoa assistida), com senha `1234`.
Essas contas são apenas para o ambiente acadêmico de demonstração.
Novos cadastros armazenam senhas com PBKDF2-SHA256 e salt individual.
Na inicialização, senhas antigas em texto são convertidas para hash,
preservando a senha de acesso. Após entrar, o botão Sair encerra a sessão
e retorna ao login. Os demais botões do menu ainda aguardam integração.

Verificação manual: entrar com uma conta válida, tentar senha incorreta,
sair e entrar novamente. Fechar a janela encerra o aplicativo.

## Desenvolvimento
O projeto está em desenvolvimento. As alterações são integradas na branch `dev`, e as versões estáveis ficam na `main`.

**Entrega:** manter o código e a documentação atualizados no repositório.
