# Relatório de requisitos e implementação

A auditoria partiu do commit f02f06b, após o pull solicitado. Foram comparadas
as sete histórias do repositório e as oito histórias funcionais da entrega de
21/08. A matriz inicial foi registrada antes da codificação. Os IDs RF usados
neste relatório são os do Word, preservado sem alteração.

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

## Detalhes de implementação

A tabela mensagens mantém um catálogo por paciente; o texto selecionado é copiado
para gestos.mensagem por compatibilidade. A inicialização importa textos antigos
sem duplicá-los. A edição de pose também disponibiliza sua mensagem no catálogo.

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
O resultado final da execução local está em `../output/testes/junit.xml` (gerado,
ignorado pelo Git). `pip check` não encontrou dependências incompatíveis.
A configuração CI está preparada, mas não foi executada no GitHub nesta tarefa.

A suíte simula câmera, detector, widgets e motor de voz, enquanto usa banco SQLite
real e temporário para integração. Não substitui testes com hardware e pessoas.
RNF03 e os prazos/indicadores em hardware, renderização completa, precisão motora
e qualidade audível permanecem sem comprovação. O roteiro está em `TESTES.md`.

Recuperação de senha, múltiplos pacientes, histórico, exportação e troca de vínculo
são evoluções sem critérios fechados nas histórias analisadas. Não foram inventados
fluxos nem considerados requisitos entregues. Nenhum commit ou push foi realizado.

## Referências técnicas consultadas

- pytest-bdd: https://pytest-bdd.readthedocs.io/en/stable/
- Motor de síntese pyttsx3: https://pyttsx3.readthedocs.io/en/latest/engine.html
