# Projeto Temático 2 — Comunicação por gestos

Aplicativo desktop acadêmico para auxiliar a comunicação de pessoas com dificuldades
de fala e locomoção. O cuidador entra na própria conta, cadastra a pessoa assistida,
configura mensagens e prepara a câmera. O paciente usa os gestos disponíveis para
comunicar suas necessidades, sem precisar de login ou senha.

<<<<<<< HEAD
## Tecnologias

- Python
- Tkinter
- SQLite
- OpenCV
- MediaPipe 1.1.1
=======
## O que já funciona
>>>>>>> dev

- Autenticação exclusiva de cuidadores, com senha armazenada como hash.
- Cadastro e edição dos dados de um paciente por cuidador.
- Vínculo de paciente existente que ainda não possui cuidador.
- Gravação e alteração de uma mensagem por gesto e por paciente.
- Captura da câmera padrão, visualização da mão e identificação de três gestos.
- Exibição da mensagem configurada para o gesto reconhecido.
- Encerramento da captura ao parar a câmera, fechar sua janela ou sair pelo menu.
- Banco SQLite local, migração do esquema antigo e cópia de segurança prévia.

<<<<<<< HEAD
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
=======
## Tecnologias e dependências

| Componente | Uso |
|---|---|
| Python | Aplicação e regras de negócio |
| Tkinter e ttk | Interface desktop; requer instalação Python com suporte a Tk |
| SQLite / sqlite3 | Persistência local, pela biblioteca padrão |
| MediaPipe | Detecção dos pontos da mão |
| OpenCV | Leitura e processamento da câmera |
| Pillow / PIL | Conversão de imagem para a interface Tkinter |
| unittest | Suíte automatizada atual, pela biblioteca padrão |

O `requirements.txt` declara `mediapipe==0.10.21`,
`opencv-contrib-python==4.11.0.86` e `pytest` sem versão fixada. Pillow é importado
pelo aplicativo, mas ainda não é declarado diretamente nesse arquivo. Os comandos
abaixo o instalam explicitamente. A versão de Python deve ser compatível com os
pacotes binários instalados; o projeto ainda não define uma matriz de versões e
sistemas operacionais homologados.

## Instalação e execução

Execute os comandos na raiz do repositório.

### Windows / PowerShell

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install Pillow
.\.venv\Scripts\python.exe main.py
```

### macOS / Linux
>>>>>>> dev

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pip install Pillow
.venv/bin/python main.py
```

<<<<<<< HEAD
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
=======
Além das bibliotecas, são necessários uma sessão gráfica, suporte ao Tkinter,
uma webcam disponível e permissão do sistema para acessá-la. A instalação de Tk
pode exigir um pacote do sistema operacional.

O modelo deve estar em `src/models/hand_landmarker.task`. Ele já consta no
repositório. Caso esteja ausente, obtenha-o antes de iniciar a câmera:

```bash
curl -L --fail -o src/models/hand_landmarker.task https://storage.googleapis.com/mediapipe-models/hand_landmarker/hand_landmarker/float16/1/hand_landmarker.task
```

No PowerShell, use `curl.exe` no lugar de `curl` se este nome for um alias.
A aplicação não baixa o modelo automaticamente.

## Demonstração e primeiro acesso

Em banco vazio, o sistema cria a cuidadora **maria**, senha **1234**, e o paciente
**João**, já vinculado a ela. Essas credenciais são de demonstração acadêmica.
As mensagens começam sem configuração.

Em banco existente, o sistema preserva os cuidadores e não recria automaticamente
a conta de demonstração. Contas exclusivas de pacientes deixam de existir após a
migração; contas genéricas sem perfil de cuidador não autenticam. Assim, os antigos
logins `joao` e `teste` não dão acesso como antes.

1. Entre com a conta do cuidador.
2. Abra **Dados do paciente** para cadastrar, revisar ou vincular um paciente.
3. Abra **Configurar mensagens**, selecione cada gesto e salve sua mensagem.
4. Abra **Iniciar comunicação** e clique em **Iniciar Câmera**.
5. Para encerrar a sessão, clique em **Sair** no menu.

Consulte o [manual de uso](docs/MANUAL_USUARIO.md) para os detalhes das telas e
soluções para problemas comuns.

## Limites da versão atual

Cada cuidador atende um paciente, e cada paciente pode estar vinculado a um
cuidador. Os gestos disponíveis são mão aberta, punho fechado e três dedos.
É possível personalizar as mensagens, mas não treinar gestos novos pela interface.
A identificação depende da posição da mão e não foi validada para diferentes
condições motoras.

Não há reprodução de áudio, histórico de comunicações, recuperação de senha,
exclusão de cadastros pela interface ou cadastro funcional de novas contas pelo
menu. O cadastro de cuidador existe no controlador; `CuidadorView` é uma tela
preliminar sem persistência e sem acesso pelo menu.

## Dados e atualização

O banco `projeto.db` fica na raiz do projeto. Na primeira abertura com o esquema
antigo, o sistema cria `projeto.db.antes_pacientes.bak` e migra os pacientes para
cadastros sem credenciais, mantendo os vínculos existentes. Pacientes sem cuidador
podem ser associados explicitamente na tela **Dados do paciente**.

O banco e sua cópia podem conter informações pessoais e de saúde. Ambos estão
ignorados pelo Git. A cópia da migração não substitui uma rotina de backup.
Veja os [detalhes do banco e da migração](docs/BANCO_DADOS.md).

## Testes

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

No macOS/Linux, substitua o executável por `.venv/bin/python`. São seis testes,
com bancos temporários, para autenticação, dados, mensagens, vínculos e migração.
Webcam e interface exigem validação manual conforme o [roteiro de testes](docs/TESTES.md).

## Organização e documentação

- `main.py`: inicialização e transição entre login e menu.
- `src/`: [mapa do código-fonte](src/README.md).
- `tests/`: testes automatizados.
- `docs/`: [índice completo da documentação](docs/README.md).
- `docs/equipe/`: registros individuais da equipe.
- `output/pdf/`: relatório de análise já existente; não é atualizado automaticamente
  quando o código ou os documentos Markdown mudam.
>>>>>>> dev

O desenvolvimento usa `dev` para integração e `main` para versões estáveis.
Consulte [CONTRIBUTING.md](CONTRIBUTING.md) para as regras de colaboração e
[LICENSE](LICENSE) para a licença do repositório.
