# Ética, privacidade e acessibilidade

## Papel do aplicativo

O projeto busca permitir que o paciente expresse necessidades por gestos, com
configuração realizada pelo cuidador. O significado de cada gesto deve ser
combinado com a pessoa assistida sempre que possível. O paciente não precisa
manter senha ou realizar operações de configuração para comunicar-se.

Esta seção descreve decisões e limites da implementação, sem afirmar certificação,
validação clínica ou conformidade legal já demonstradas pelo projeto.

## Dados tratados

| Grupo | Dados usados ou armazenados |
|---|---|
| Conta | Nome, login e hash de senha do cuidador |
| Contato | E-mail e telefone do cuidador quando cadastrados pelo controlador |
| Paciente | Nome, idade, diagnóstico, necessidades, alergias, medicações e observações |
| Comunicação | Gesto e mensagem configurada, com campo de descrição no esquema |
| Imagem | Quadros da webcam e pontos da mão durante a captura |

A imagem é processada localmente. O código atual não grava vídeo, fotos ou pontos
da mão em arquivos ou no banco, nem implementa envio a serviços externos.
Não há histórico persistente das mensagens reconhecidas. A tabela de erros existe,
mas o processamento atual não a alimenta.

## Proteções implementadas

- Login exclusivo do cuidador; paciente separado das credenciais.
- Hash PBKDF2-SHA256, com salt aleatório individual e 600.000 iterações.
- Comparação de hash com `hmac.compare_digest`.
- Consultas SQL parametrizadas para os valores informados.
- Dados e mensagens consultados pelo vínculo da conta no fluxo normal das telas.
- Senha oculta na entrada e ausente do dicionário de sessão.
- Captura iniciada por clique, com opção de parada e liberação dos recursos.
- Banco e backup de migração ignorados pelo Git.

## Limites de proteção

O SQLite não é criptografado. Pessoas com acesso ao arquivo e ao computador podem
ler ou alterar dados fora do aplicativo. A autorização das funções locais depende
do ID de cuidador recebido; não há servidor que proteja essas chamadas de código
executado no próprio computador.

A listagem de pacientes sem cuidador permite a associação local e expõe seus nomes
a cuidadores sem vínculo. Não há comprovação automática de responsabilidade,
consentimento registrado ou aprovação de outro cuidador. A seleção deve ser feita
por quem está autorizado a configurar aquele cadastro.

A conta `maria` / `1234` é pública para demonstração acadêmica. Ainda não existem
recuperação de senha, alteração de senha pelo menu, bloqueio por tentativas,
expiração por inatividade ou trilha de auditoria.

O backup da migração mantém o estado anterior e pode conter senhas legadas em
texto e credenciais antigas de pacientes. Converter ou remover dados no banco
ativo não remove os dados da cópia. A aplicação não implementa uma política de
retenção ou eliminação de backups.

## Acessibilidade e interpretação

A retirada do login do paciente reduz a necessidade de digitação e navegação.
Ainda assim, o uso pressupõe que ele consiga realizar algum dos três gestos
implementados e posicionar a mão no campo da câmera. A interface continua voltada
à operação pelo cuidador e não foi validada por testes de acessibilidade na suíte.

O algoritmo não considera o polegar na decisão e depende da posição vertical dos
dedos na imagem. Rotação, enquadramento, oclusão e limitações motoras podem gerar
classificações incorretas. Não há confirmação temporal, indicação de confiança da
classe, calibração individual ou gesto personalizado.

As mensagens aparecem em texto; a reprodução de áudio está pendente. A detecção
não deve ser interpretada como confirmação inequívoca da intenção do paciente.
O projeto não implementa alertas de emergência, entrega garantida de mensagens
ou acompanhamento remoto.

## Práticas para demonstração e evolução

Use dados fictícios em apresentações e testes compartilhados. Preencha apenas
as informações necessárias para o cenário demonstrado e proteja a pasta do
aplicativo e suas cópias. Combine mensagens compreensíveis e confirme com o
paciente se os gestos disponíveis são adequados.

Antes de ampliar o uso, permanecem como trabalho: avaliação com os usuários,
acessibilidade, validação do reconhecimento, gestão de permissões e vínculos,
gestão de credenciais, exclusão e exportação de dados e política de backups.
Esses itens são necessidades de evolução, não funcionalidades já disponíveis.
