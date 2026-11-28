# Ética privacidade e acessibilidade

O AssistCom permite ao paciente comunicar necessidades sem login. O cuidador
combina os significados dos gestos com a pessoa assistida. Não há certificação
clínica, garantia de interpretação da intenção ou entrega de alertas de emergência.

## Dados e processamento

O banco armazena conta do cuidador, contato opcional, dados assistenciais do
paciente, frases associadas a gestos e amostras numéricas de poses. Bancos
anteriores também podem conter textos do catálogo legado.
A captura de amostras exige ação explícita na tela de cadastro. Imagens são
processadas em memória local; não há gravação contínua de quadros nem envio a
servidor. A síntese de voz usa pyttsx3 e vozes instaladas no sistema, em processo
local. Não há histórico persistente de comunicações nem gravação automática na
tabela legada de erros. A mensagem falada pode ser ouvida por pessoas próximas.

## Proteções e limitações

Senhas usam PBKDF2-SHA256 com salt individual e 600.000 iterações; comparação em
tempo constante e sessão sem hash. SQL usa parâmetros. Dados e mensagens são
consultados pelo vínculo do cuidador. Pacientes não possuem credenciais.
A conta maria / 1234 é exclusivamente demonstrativa. Novas contas podem ser
criadas pelo login. Não há recuperação de senha, bloqueio por tentativas,
expiração de sessão nem auditoria completa.

O SQLite e o backup não são criptografados. O ID de cuidador recebido pelo
controlador pressupõe execução local confiável; não é um limite de autorização
contra código malicioso no computador. A listagem de pacientes sem cuidador expõe
nomes e pressupõe responsabilidade legítima do operador. O backup da migração pode
conter credenciais legadas; migrar o banco ativo não elimina a cópia anterior.
Não existe política automática de retenção ou eliminação de backups.

## Acessibilidade e reconhecimento

O tema usa fonte padrão de 16 px, mensagem principal de 22 px e texto #062C4D
sobre superfícies claras. O contraste precisa ser verificado por estado e escala
para comprovar a meta de 4,5:1. A câmera tem indicador textual e
avisos para ausência da mão, pose desconhecida e iluminação extrema.

Cinco poses básicas dependem da mão vertical e ignoram o polegar. Gestos
personalizados utilizam amostras normalizadas de poses estáticas e distância
heurística, sem confirmação temporal. Não representam movimentos sequenciais.
Rotação, oclusão, tremor e limitação motora podem gerar erros. Limiares de luz não
substituem avaliação completa das condições de captura.

A suíte verifica regras, persistência e tratamento de falhas com dispositivos
simulados. Ela não comprova acurácia com pessoas assistidas, compreensão da voz,
80% das tarefas sem ajuda ou aviso em dois segundos em hardware real.
Os procedimentos de avaliação estão em `TESTES.md`.

Use dados fictícios em apresentações, preencha somente informações necessárias e
proteja o computador, o banco e as cópias. Confirme se as poses e mensagens são
adequadas à pessoa assistida antes de utilizá-las.
