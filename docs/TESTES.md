# Testes e validação

## Executar a suíte

Na raiz do projeto, usando o ambiente com as dependências instaladas:

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s tests -v
```

No macOS/Linux:

```bash
.venv/bin/python -B -m unittest discover -s tests -v
```

A suíte atual está em `tests/test_autenticacao.py` e usa `unittest`, embora
`pytest` também esteja declarado nas dependências. Cada teste cria um diretório
temporário e substitui `database.CAMINHO_BANCO`; não depende do `projeto.db` de uso.
Não é necessário abrir a câmera ou a interface para esses testes.

## Cobertura automatizada atual

| Teste | O que verifica |
|---|---|
| `test_hash_e_autenticacao_apenas_cuidador` | Salt variável, verificação da senha, login com espaços externos, rejeição de senha diferente e de conta sem perfil, sessão sem hash |
| `test_paciente_sem_conta_e_dados_isolados` | Paciente sem atributo de login, cadastro sem criar conta, leitura e atualização pelo vínculo, rejeição de acesso como paciente e de vínculo já ocupado |
| `test_mensagens_multiplas_atualizacao_e_isolamento` | Exigência de paciente, três mensagens, substituição por gesto, separação entre contas e rejeição de gesto livre |
| `test_setup_idempotente` | Repetição da inicialização sem duplicar a conta e o paciente de demonstração |
| `test_duplicacao_reverte_transacao` | Rejeição de login duplicado sem criar conta adicional |
| `test_migracao_preserva_vinculos_mensagens_e_paciente_sem_cuidador` | Backup, repetição da migração, acesso do cuidador, retirada do login do paciente, dados, mensagens, erros, vínculo de paciente antigo e integridade das referências |

São seis testes. A execução cobre a persistência e as regras citadas, sem medir
acurácia de reconhecimento, desempenho, segurança completa ou acessibilidade.

## Roteiro manual de interface e câmera

Execute com dados fictícios e registre ambiente, data, resultado observado e
qualquer divergência. As etapas são um roteiro de validação; sua presença aqui
não significa que tenham sido executadas automaticamente.

| Etapa | Ação | Resultado esperado |
|---|---|---|
| TM01 | Abrir o aplicativo com banco novo em instalação de teste | Login disponível; Maria e João criados uma vez |
| TM02 | Enviar campos de login vazios e senha incorreta | Aviso e permanência no login |
| TM03 | Entrar com `maria` / `1234` no banco de demonstração | Menu com o nome da cuidadora |
| TM04 | Abrir dados, alterar informações, salvar e reabrir | Valores persistidos no paciente vinculado |
| TM05 | Tentar salvar nome vazio, idade negativa e idade em texto | Rejeição com aviso, sem salvar essas mudanças |
| TM06 | Usar conta de teste sem paciente e abrir mensagens/comunicação | Orientação e abertura do cadastro |
| TM07 | Cadastrar paciente para essa conta | Cadastro e vínculo criados; conta não ganha credenciais de paciente |
| TM08 | Em cópia de banco antigo, selecionar paciente sem cuidador e vincular | Dados carregados e paciente retirado da disponibilidade para outro vínculo |
| TM09 | Salvar mensagem para cada um dos três gestos e reabrir a tela | Textos recuperados corretamente |
| TM10 | Alterar texto de um gesto | Somente a mensagem selecionada substituída |
| TM11 | Tentar salvar mensagem vazia | Rejeição com aviso |
| TM12 | Abrir comunicação e iniciar a câmera | Vídeo espelhado, pontos da mão e botões de controle atualizados |
| TM13 | Mostrar os três gestos com a mão visível e na vertical | Rótulo do gesto e mensagem correspondente |
| TM14 | Reconhecer gesto sem mensagem configurada | Texto Mensagem não configurada |
| TM15 | Retirar a mão e apresentar posição fora das três regras | Estados de ausência de mão ou gesto não reconhecido, sem mensagem associada |
| TM16 | Editar mensagem durante a captura; parar e reiniciar a câmera | Novo texto carregado após reinício |
| TM17 | Parar, reiniciar e fechar a janela de câmera | Captura encerrada e recursos disponíveis para novo uso |
| TM18 | Sair pelo menu com janelas abertas | Janelas fechadas e retorno ao login; câmera liberada |
| TM19 | Em instalação de teste, usar modelo ausente ou câmera indisponível | Mensagem de erro; interface permite encerrar ou tentar novamente |

Não remova ou substitua o banco de uso para simular uma instalação vazia. Use uma
cópia separada do projeto e dos dados necessários ao teste. Os cenários de migração
devem usar cópias, pois modificam o esquema e retiram credenciais de pacientes.

## Lacunas de validação

Não há testes automatizados de widgets Tkinter, captura real, classificação por
postura, falhas de hardware, múltiplas janelas de reconhecimento, usabilidade ou
acessibilidade. Também não há matriz de compatibilidade homologada. Alterações
nessas áreas exigem validação adicional além da suíte de banco e autenticação.
