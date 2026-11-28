# AssistCom

**[Apresentação final do AssistCom (PDF)](docs/Apresentacao_Final_AssistCom.pdf)**

**[Relatório técnico final do AssistCom (Word)](docs/Relatorio_Final_AssistCom.docx)**

Aplicativo desktop de comunicação por gestos. O cuidador configura o paciente e as
mensagens; o paciente comunica necessidades sem login. Imagens são processadas
localmente com OpenCV e MediaPipe. Mensagens podem ser exibidas e faladas pelo
sintetizador local do sistema operacional.

## Pré-requisitos

Ambiente validado: Windows, Python 3.15.1 de 64 bits com Tkinter. As dependências
diretas estão fixadas em `requirements.txt`. Outros sistemas não foram homologados.
Para uso real são necessários webcam, permissão de câmera, saída de áudio e voz
instalada no sistema (preferencialmente português). A suíte usa dispositivos
simulados e não precisa de câmera, alto-falantes ou sessão gráfica.

## Instalação

Na raiz do repositório, PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

O modelo `src/models/hand_landmarker.task` deve estar presente. Ele já acompanha o
projeto. Não há etapa de compilação: os arquivos Python são executados diretamente.

## Executar a aplicação

```powershell
.\.venv\Scripts\python.exe main.py
```

Em banco vazio, a conta de demonstração é `maria`, senha `1234`. Também é possível
criar uma conta pelo login. O primeiro acesso de uma conta nova exige cadastrar o
paciente. Em **Gestos e frases**, selecione um gesto, preencha **Frase falada** e
clique em **Salvar**. Na mesma tela, **Novo movimento…** permite cadastrar uma pose
com dez amostras. **Iniciar comunicação** abre os controles da câmera. Para editar
ou excluir poses personalizadas, consulte o [manual de uso](docs/MANUAL_USUARIO.md).

São reconhecidos cinco gestos básicos: mão aberta, punho fechado, um dedo, dois
dedos e três dedos. A hipótese adotada para os dois gestos adicionais está na
[matriz de rastreabilidade](docs/MATRIZ_RASTREABILIDADE.md). Gestos personalizados
são comparados primeiro. Os gestos básicos pressupõem a mão vertical e quatro
dedos visíveis; o polegar não participa da classificação.

## Rodar todos os testes com um comando

Após a instalação:

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q --junitxml=output/testes/junit.xml
```

Esse comando executa testes BDD, integração com SQLite e regressões de interface
por adaptadores. O relatório JUnit pode ser consumido por CI/CD. O workflow
`.github/workflows/testes.yml` executa o mesmo comando no Windows.

Para executar somente BDD: `.\.venv\Scripts\python.exe -B -m pytest tests/test_bdd.py -q`.
O runner `unittest` isoladamente não executa os testes pytest nem os cenários BDD.

## Documentação e limites

- [Histórias e critérios de aceite](docs/HISTORIAS_USUARIOS.md)
- [Diagnóstico e matriz de rastreabilidade](docs/MATRIZ_RASTREABILIDADE.md)
- [Requisitos e implementação](docs/REQUISITOS.md)
- [Relatório da implementação](docs/RELATORIO_IMPLEMENTACAO.md)
- [Plano de testes e validação manual](docs/TESTES.md)
- [Manual](docs/MANUAL_USUARIO.md) e [arquitetura](docs/ARQUITETURA.md)
- [Banco de dados](docs/BANCO_DADOS.md) e [privacidade](docs/ETHICS_BY_DESIGN.md)

A suíte não comprova precisão em pessoas com limitações motoras, qualidade audível
da voz, usabilidade de 80% das tarefas nem o prazo de dois segundos em hardware
real. Esses critérios têm roteiro manual. O cadastro personalizado representa
poses estáticas, não movimentos ao longo do tempo. Há um paciente por cuidador.

O SQLite `projeto.db` e o backup pré-migração ficam na raiz e são ignorados pelo Git.
Use dados fictícios em demonstrações. O banco local não é criptografado.
