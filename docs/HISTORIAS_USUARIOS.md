# Histórias de usuários

As histórias abaixo correspondem ao fluxo implementado. Os critérios descrevem
resultados esperados, sem afirmar que todos já receberam teste de interface.

## HU01 — Acessar como cuidador

Como cuidador, quero entrar na minha conta para configurar a comunicação do paciente.

Critérios de aceitação:

- Login e senha válidos de um cuidador abrem o menu com seu nome.
- Campos vazios ou credenciais inválidas não abrem uma sessão.
- Contas sem registro de cuidador não autenticam.
- A sessão não contém senha nem hash.

## HU02 — Cadastrar e atualizar o paciente

Como cuidador, quero manter os dados do paciente sem criar credenciais para ele.

Critérios de aceitação:

- A tela contém nome, idade, diagnóstico, necessidades, alergias, medicações e observações.
- Nome vazio e idade negativa ou não inteira são rejeitados na tela.
- O primeiro salvamento cria o paciente e o associa ao cuidador.
- Reabrir a tela carrega os dados salvos; novo salvamento atualiza o mesmo cadastro.
- Outro cuidador consulta os dados de seu próprio vínculo.

## HU03 — Reaproveitar um cadastro antigo

Como cuidador sem paciente vinculado, quero associar um paciente existente sem
cuidador para preservar seu cadastro e suas mensagens.

Critérios de aceitação:

- Cadastros sem cuidador aparecem na seleção da tela de dados quando disponíveis.
- Selecionar e vincular carrega os dados do paciente.
- Um paciente já vinculado não pode ser associado a outro cuidador.
- Uma conta que já tem paciente não pode vincular outro por essa operação.

A seleção pressupõe que o cuidador está autorizado a assumir o cadastro. Não há
aprovação externa ou verificação documental de responsabilidade.

## HU04 — Definir o significado dos gestos

Como cuidador, quero combinar mensagens com o paciente para os gestos disponíveis.

Critérios de aceitação:

- É necessário ter paciente antes de abrir a configuração pelo menu.
- A seleção oferece `Mao aberta`, `Punho fechado` e `Tres dedos`.
- Mensagem vazia é rejeitada.
- Cada gesto carrega a mensagem salva para o paciente da conta.
- Salvar novamente substitui o texto; não cria outro registro do mesmo par.

## HU05 — Comunicar uma necessidade

Como paciente, quero usar um gesto disponível diante da câmera preparada pelo
cuidador para exibir minha mensagem sem digitar ou realizar login.

Critérios de aceitação:

- A câmera inicia por ação do cuidador na janela de reconhecimento.
- A imagem, os pontos da mão e o gesto identificado são exibidos.
- Um gesto válido mostra a mensagem carregada para aquele paciente.
- Um gesto válido sem texto salvo mostra **Mensagem não configurada**.
- Sem gesto válido, a interface informa a espera pelo reconhecimento.

O resultado depende da capacidade de executar os gestos e da posição da mão.
Não há áudio nem reconhecimento de movimentos personalizados nesta versão.

## HU06 — Parar a captura e sair

Como cuidador, quero encerrar a captura e a sessão após o uso.

Critérios de aceitação:

- **Parar Câmera** libera a câmera e o detector e permite nova inicialização.
- Fechar a janela de reconhecimento encerra seus recursos.
- **Sair** no menu fecha as janelas da sessão e retorna ao login.
- Dados e mensagens já salvos permanecem no banco.

## HU07 — Atualizar sem perder cadastros

Como responsável pela instalação, quero migrar o banco antigo preservando as
informações cadastradas, sem exigir conta do paciente.

Critérios de aceitação:

- A migração cria uma cópia do banco anterior.
- Pacientes mantêm IDs, informações e referências de gestos.
- Vínculos existentes com cuidadores são preservados.
- Credenciais exclusivas de pacientes são removidas do banco ativo.
- Repetir a inicialização não duplica a migração nem os dados de demonstração.

## Necessidades ainda não atendidas

Cadastro de cuidador pelo menu, áudio, novos gestos, troca de vínculo, vários
pacientes e histórico são pendências descritas em [REQUISITOS.md](REQUISITOS.md).
