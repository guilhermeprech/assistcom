# Relatório de requisitos e implementação

A auditoria partiu do commit f02f06b, após o pull solicitado. Foram comparadas
as sete histórias do repositório e as oito histórias funcionais da entrega de
21/08. A matriz inicial foi registrada antes da codificação. Os IDs RF usados
neste relatório são os do documento original de requisitos. A tabela a seguir
registra as correções de `f777d60`. A seção seguinte descreve a interface da entrega.

## Lacunas e alterações

| Lacuna confirmada | Código desenvolvido ou refatorado | Comportamento resultante |
|---|---|---|
| Cinco gestos ausentes após troca pelo treinamento | models/gestos_basicos.py; models/reconhecimento.py | Cinco poses básicas e comparação personalizada prioritária |
| Áudio não implementado | audio.py; controllers/comunicacao_controller.py; views/reconhecimento_view.py | Voz local fora do ciclo Tk, sem repetição por quadro; falha mantém texto |
| Catálogo e seleção ausentes | database.py; controllers/mensagem_controller.py; views/gesto_view.py | Cadastro independente, listagem por paciente e associação validada |
| Configuração fora do menu | views/principal_view.py | Acesso a Configurar mensagens restaurado |
| Cache mantinha associação antiga | controllers/comunicacao_controller.py; views/reconhecimento_view.py | Texto recarregado durante comunicação; amostras atualizadas a cada 0,5 s |
| Feedback genérico ou ausente | models/reconhecimento.py; views/reconhecimento_view.py | Orientação de enquadramento, luz e pose; aviso de mensagem não configurada |
| Captura continuava ao sair ou fechar gerenciador | views/principal_view.py; views/cadastro_movimento_view.py; views/gerenciar_gestos_view.py | Encerramento de capturas descendentes e agendamentos |
| Cadastro de cuidador era somente formulário | views/cuidador_view.py; views/login_view.py; controllers/usuario_controller.py | Conta persistida, validação e rejeição de duplicata |
| Fonte padrão e contraste indefinidos | views/acessibilidade.py; main.py | Política de 16 px e texto escuro sobre branco; mensagem principal de 22 px |
| Idade booleana e amostras não finitas aceitas | controllers/usuario_controller.py; controllers/cadastro_gesto_controller.py | Validações de entrada reforçadas |
| Dependências incompatíveis com Python local | requirements.txt | Versões diretas compatíveis com ambiente Python 3.15.1 e dependências de BDD/voz declaradas |
| Sem BDD executável e sem pipeline | tests/features/assistcom.feature; tests/test_bdd.py; pytest.ini; .github/workflows/testes.yml | Cenários em português, um comando e relatório JUnit |

## Interface e áudio na entrega

O commit `61ad6e4` centralizou a navegação em uma janela, adicionou tema e marca
compartilhados e adaptou o tamanho da prévia de câmera à janela. **Gestos e frases**
passou a reunir edição direta da frase, cadastro com dez amostras, edição e exclusão
de poses personalizadas. Na revisão posterior, o catálogo e a tela antiga foram
retirados do código porque o fluxo de comunicação já salva e consulta as frases
diretamente nos gestos. A seleção de mensagens por catálogo permanece como critério
original de RF03 e RF06, fora do fluxo atual.

O commit `ecbdd3d` ajustou o sintetizador para priorizar vozes femininas em
português. Entre opções com a mesma preferência de gênero, a variante brasileira
tem prioridade. A seleção depende das vozes instaladas no sistema.

## Detalhes de implementação

O fluxo atual salva e consulta a frase em `gestos.mensagem`. A tabela do catálogo
legado, quando presente em bancos existentes, é preservada e fica sem uso.

O serviço de comunicação recebe áudio e consulta como dependências substituíveis
nos testes. A identidade de uma comunicação é o par gesto/texto. Somente uma nova
comunicação solicita síntese. Ao perder o gesto, apaga-se a comunicação anterior.
Falhas de criação do processo e de síntese assíncrona são informadas preservando
o texto visual. O processo filho executa uma lista de argumentos sem shell e usa
o diretório do projeto. Parada e troca de mensagem encerram o processo anterior.

Os cinco gestos escolhidos são uma hipótese explícita: o documento não fornece
seus nomes. Regras por posição vertical não comprovam reconhecimento robusto de
qualquer postura. Poses personalizadas mantêm o limiar original de 0,12.
A avaliação de iluminação usa a média de pixels, com limiares 35 e 245.

## Verificação e limitações

A suíte final contém 25 casos BDD e testes de integração, exceção e fluxo de tela.
Na execução local de 27/11/2026: **69 testes aprovados em 35,30 segundos**,
sem falhas, erros ou casos ignorados. Distribuição: 25 BDD, 23 exceções e
integração, 9 fluxos de tela, 6 autenticação/migração e 6 cadastro de gestos.
O total e o tempo da execução corrente são registrados no JUnit gerado pelo comando
documentado. A automação não requer webcam nem emite áudio.

Os testes originais foram mantidos e adaptados à lista de cinco gestos e às novas
tabelas. O fixture de migração foi corrigido para realmente reproduzir somente o
esquema antigo, sem tabelas remanescentes da inicialização nova.
Na revisão da versão `ecbdd3d`, a execução local registrou **69 testes aprovados
em 22,04 segundos**. O comando do [plano de testes](TESTES.md) gera um novo JUnit.
O workflow no GitHub Actions executa os testes a cada push ou pull request.

A suíte simula câmera, detector, widgets e motor de voz, enquanto usa banco SQLite
real e temporário para integração. Não substitui testes com hardware e pessoas.
Guilherme Barea e Guilherme Molon realizaram verificações em ambiente real em
27/11/2026, registradas no [relatório final](Relatorio_Final_AssistCom.docx).
Resultados por cenário e medições de usabilidade, latência e desempenho com o
público-alvo não estão documentados. O roteiro está em [Testes](TESTES.md).

Recuperação de senha, múltiplos pacientes, histórico, exportação e troca de vínculo
são evoluções sem critérios fechados nas histórias analisadas. Não foram inventados
fluxos nem considerados requisitos entregues.

## Referências técnicas consultadas

- pytest-bdd: https://pytest-bdd.readthedocs.io/en/stable/
- Motor de síntese pyttsx3: https://pyttsx3.readthedocs.io/en/latest/engine.html
