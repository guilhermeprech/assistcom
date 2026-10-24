# Projeto Temático 2

Sistema de comunicação por gestos para auxiliar pessoas com dificuldades de comunicação.

## Tecnologias

- Python
- Tkinter
- SQLite
- OpenCV
- MediaPipe 1.1.1

## Como executar

**1. Criar e ativar o ambiente virtual (Mac):**

```bash
python -m venv .venv
source .venv/bin/activate
```

**2. Instalar as dependências:**

```bash
pip install -r requirements.txt
```

**3. Baixar o modelo de reconhecimento, caso não esteja no projeto:**

```bash
curl -L --fail -o src/models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

**4. Executar:**

```bash
python main.py
```

## Funcionalidades

- Login e cadastro de usuários.
- Gerenciamento de cuidadores e pessoas assistidas.
- Reconhecimento de mãos pela webcam.
- Identificação de mão aberta, punho fechado e três dedos.
- Exibição dos gestos identificados.

## Estrutura

- `src/models/` — Classes e reconhecimento de gestos.
- `src/views/` — Interfaces gráficas.
- `src/controllers/` — Controle das funcionalidades.
- `src/database.py` — Banco de dados.
- `src/models/hand_landmarker.task` — Modelo do MediaPipe.
- `main.py` — Inicialização do sistema.

## Testes

```bash
python -m unittest discover -s tests -v
```

## Contas de demonstração

- **teste** — senha `1234`
- **maria** — senha `1234`
- **joao** — senha `1234`

As contas são utilizadas apenas para demonstração acadêmica. As senhas dos novos usuários são armazenadas com hash PBKDF2-SHA256.

## Desenvolvimento

O projeto está em desenvolvimento.

- `dev` — Desenvolvimento e integração.
- `main` — Versões estáveis.

**Entrega:** manter o código e a documentação atualizados no repositório.
