# Requisitos e estado da implementação

Referência de aceite: `entrega 21-08.docx`. RF01 a RF08 nesta revisão usam os
números do Word; a numeração anterior do Markdown é documentada pela matriz.

| Requisito | Implementação atual | Limites de validação |
|---|---|---|
| RF01 Captura | OpenCV, câmera padrão, início explícito, parada e aviso de erro | Hardware e permissões reais precisam de avaliação |
| RF02 Cinco gestos | Mão aberta, punho fechado, um, dois e três dedos; personalizadas prioritárias | Poses estáticas, posição vertical, sem avaliação clínica |
| RF03 Associação | Seleção de gesto e mensagem cadastrada; consulta e validação | Um texto por gesto e paciente |
| RF04 Exibição | Texto conforme gesto; aviso de configuração ausente | Precisão depende do reconhecimento |
| RF05 Áudio | pyttsx3 local em processo separado, cancelamento e aviso de falha | Voz depende do sistema operacional; áudio real não homologado |
| RF06 Catálogo | Cadastro e listagem por paciente, rejeição de vazio e duplicata idempotente | Não há edição ou exclusão do catálogo independente |
| RF07 Alteração | Substituição e consulta durante captura; cancelar descarta edição não salva | Amostras de poses recarregadas a cada 0,5 s; banco consultado a cada comunicação |
| RF08 Falhas | Mão ausente, gesto desconhecido, iluminação média extrema e falhas da câmera | Limiares heurísticos; não mede desfoque nem oclusão com certeza |

## Regras de negócio

1. Somente cuidador autentica. Paciente não possui senha.
2. Cada cuidador tem no máximo um paciente; cada paciente, no máximo um cuidador.
3. Nome e idade inteira não negativa são obrigatórios; booleano não é idade.
4. Dados, catálogo, gestos e amostras são resolvidos pelo vínculo do cuidador.
5. Cadastro de pose exige nome, mensagem e amostra de 63 números finitos; a tela
   solicita dez amostras. Nome duplicado para o mesmo paciente é rejeitado.
6. As cinco poses básicas dispensam treinamento; poses personalizadas são
   comparadas antes das regras básicas, com limiar de distância 0,12.
7. Mensagem vazia, seleção incompleta e mensagem de outro paciente são rejeitadas.
8. Áudio toca ao mudar gesto ou texto, sem repetição por quadro. Sem gesto válido,
   a comunicação anterior é removida e o áudio é interrompido.
9. Inicialização preserva dados e preenche catálogo com textos antigos. Migração
   de pacientes com conta cria backup e remove suas credenciais do banco ativo.

## Requisitos não funcionais

RNF01: quadros processados localmente, sem gravação contínua nem envio externo.
Amostras numéricas são persistidas somente no cadastro explícito de poses.
RNF02: fontes padrão de 16 px e texto #111111 sobre branco; mensagem principal
em 22 px. Estados desabilitados, diálogos e diferentes escalas exigem inspeção.
RNF03: 80% das tarefas sem ajuda após orientação e ações em até três interações.
RNF04: indicador visível de câmera ativa e falhas em até dois segundos.
Os dois últimos exigem avaliação real; a suíte não os certifica.

## Evoluções fora dos critérios definidos

Múltiplos pacientes, histórico de comunicação, recuperação e alteração de senha,
exportação, troca de vínculo e auditoria persistente não têm histórias com aceite
fechado nesta entrega. Permanecem como evolução, sem promessa de implementação.
