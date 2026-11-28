# Plano de testes e guia de execução

## Execução reproduzível

Pré-requisito: Python 3.15 de 64 bits, dependências instaladas conforme README.
Na raiz, execute toda a suíte com um comando:

```powershell
.\.venv\Scripts\python.exe -B -m pytest -q --junitxml=output/testes/junit.xml
```

Em ambiente virtual ativado ou CI: `python -B -m pytest -q --junitxml=output/testes/junit.xml`.
Para somente BDD: `python -B -m pytest tests/test_bdd.py -q`.
Para uma história: `python -B -m pytest -m HU01 -q` (seleciona cenários marcados).
O runner unittest sozinho não cobre toda a suíte. A instalação é feita previamente
com `python -m pip install -r requirements.txt`. Não existe build compilado.

## Mapeamento e cenários

| Escopo | Cenários e resultados esperados | Evidência executável |
|---|---|---|
| HU01 | Login válido, vazio, senha incorreta, conta sem perfil e sessão sem segredo | test_bdd.py, test_autenticacao.py, test_telas.py |
| HU02 | Criar e atualizar paciente, isolamento, nome vazio, idade negativa, texto e booleano | test_autenticacao.py, test_excecoes.py, test_bdd.py |
| HU03 | Vínculo livre preserva dados; ocupado, inexistente ou cuidador com paciente rejeitados | test_bdd.py, test_excecoes.py |
| HU04 / RF03 | Associação, consulta, frase vazia, gesto inválido e isolamento entre pacientes | test_bdd.py, test_excecoes.py |
| HU05 / RF01, RF02, RF04 | Cinco poses em quadros sintéticos, texto correspondente, ausência de configuração e gesto desconhecido | test_bdd.py, test_excecoes.py, test_telas.py |
| RF05 | Áudio correto, mudança, repetição evitada, falha síncrona e assíncrona, texto preservado, processo encerrado | test_bdd.py, test_excecoes.py |
| RF07 | Alteração durante captura e cancelamento preservando banco | test_bdd.py |
| RF08 | Ausência de mão, escuridão, excesso de luz, câmera indisponível, falha de leitura e recuperação | test_bdd.py, test_excecoes.py, test_telas.py |
| HU06 | Parada idempotente, reinício, timestamps crescentes, retorno na mesma janela e liberação de recursos | test_bdd.py, test_excecoes.py, test_telas.py |
| HU07 | Backup, migração, IDs, vínculos, mensagens, credenciais removidas e amostras preservadas | test_autenticacao.py, test_bdd.py, test_excecoes.py |
| Cadastro personalizado | Criar, duplicata, editar, excluir, cascata, prioridade e rejeição de amostras não finitas | test_cadastro_gestos.py, test_excecoes.py |
| RNF01, RNF02, RNF04 | Quadros em memória, política de fonte e contraste, indicador ativo e desligado | test_bdd.py, test_telas.py; inspeção de código |

Gherkin integral: [assistcom.feature](../tests/features/assistcom.feature).
Os cenários usam `#language: pt`, `Funcionalidade`, `Cenário`, `Dado`, `Quando`,
`Então`, `E`, esquemas e exemplos. `test_bdd.py` vincula cada passo à implementação.
A matriz inicial está em [MATRIZ_RASTREABILIDADE.md](MATRIZ_RASTREABILIDADE.md).

## Abstração e independência

`conftest.py` centraliza banco temporário, cuidadores, paciente, poses sintéticas,
câmera e áudio simulados. O banco real nunca é usado nos testes. Repositórios e
controladores usam SQLite real nos testes de integração. Câmera e detector são
simulados no limite de hardware, sem substituir a lógica de processamento.
`TelaReconhecimento` em `test_telas.py` encapsula os atributos estáveis da view,
sem coordenadas ou seletores. Widgets são simulados: esses testes verificam fluxo,
configuração e callbacks, não renderização real. A verificação de alterações descartadas usa o método de recarga da tela
**Gestos e frases** com widgets simulados. A fala usa motor simulado; nenhum teste emite som.

## CI e relatórios

`.github/workflows/testes.yml` instala as versões diretas fixadas no Windows com
Python 3.15, executa pytest e publica o JUnit mesmo quando há falha. O workflow é acionado por push ou pull request.
`output/testes/` é ignorado pelo Git. O JUnit inclui casos parametrizados.
Os pins diretos não constituem lock completo das dependências transitivas.

## Critérios que exigem avaliação real

| Critério | Procedimento e evidência necessária |
|---|---|
| RNF01 100% dos quadros locais | Inspecionar chamadas e tráfego de rede durante captura; verificar ausência de arquivos de imagens contínuos. Amostras numéricas salvas por ação explícita são esperadas |
| RNF02 Texto >=16 px e contraste >=4,5:1 | Inspecionar cada janela, texto longo, foco, diálogos, estado desabilitado e escala do sistema; medir tamanho e contraste renderizados |
| RNF03 >=80% das tarefas sem ajuda | Após orientação inicial, testar com as duas personas: iniciar comunicação, realizar cinco gestos; cadastrar mensagem, associar, alterar, cancelar e encerrar. Registrar tarefas concluídas sem ajuda / tarefas tentadas, exigindo >=0,8 por persona |
| RNF03 Até 3 interações | Contar ações de navegação a partir da tela correspondente: configuração -> seleção -> salvar; comunicação -> iniciar; dados -> salvar. Registrar método de contagem incluindo decisões sobre digitação |
| RNF04 Indicador 100% do tempo | Gravar sessão real desde ativação até liberação e conferir indicador em reconhecimento e cadastro |
| RNF04 Aviso em até 2 segundos | Cronometrar falha detectada até aviso visual, nas condições de hardware registradas; after(30) não garante prazo |
| RF02 Reconhecimento útil | Executar poses com diferentes mãos, distâncias, rotações e limitações motoras; registrar acertos e erros por pose, sem inferir validação clínica |
| RF05 Voz audível | Ouvir mensagens em português, trocar gesto, interromper captura e testar dispositivo indisponível; confirmar texto preservado |

Em 27/11/2026, Guilherme Barea e Guilherme Molon realizaram verificações em ambiente
real, conforme o [relatório final](Relatorio_Final_AssistCom.docx). A verificação
foi registrada sem resultados por cenário, medições ou comprovação de execução
integral do roteiro acima. A suíte automatizada complementa essa verificação com
cobertura de regras, persistência e fluxos simulados.
