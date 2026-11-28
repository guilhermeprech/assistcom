# Requisitos e estado da implementação

Referência de aceite: `entrega 21-08.docx`. RF01 a RF08 nesta revisão usam os
números do Word; a numeração anterior do Markdown é documentada pela matriz.

| Requisito | Implementação atual | Limites de validação |
|---|---|---|
| RF01 Captura | OpenCV, câmera padrão, início explícito, parada e aviso de erro | Resultados por cenário de permissão e hardware não documentados |
| RF02 Cinco gestos | Mão aberta, punho fechado, um, dois e três dedos; personalizadas prioritárias | Poses estáticas, posição vertical, sem avaliação clínica |
| RF03 Associação | Seleção do gesto, edição direta da frase e persistência por paciente | Um texto por gesto. A seleção por catálogo foi retirada porque a tela já edita a frase diretamente |
| RF04 Exibição | Texto conforme gesto; aviso de configuração ausente | Precisão depende do reconhecimento |
| RF05 Áudio | pyttsx3 local em processo separado, cancelamento e aviso de falha | Voz depende do sistema operacional. Qualidade audível não documentada por cenário |
| RF06 Catálogo | Frases personalizadas são salvas diretamente por gesto, com rejeição de texto vazio | O critério de catálogo independente com lista para seleção não é atendido |
| RF07 Alteração | Substituição e consulta durante captura; sair da tela sem salvar descarta a edição | Amostras de poses recarregadas a cada 0,5 s; banco consultado a cada comunicação |
| RF08 Falhas | Mão ausente, gesto desconhecido, iluminação média extrema e falhas da câmera | Limiares heurísticos; não mede desfoque nem oclusão com certeza |

## Regras de negócio

1. Somente cuidador autentica. Paciente não possui senha.
2. Cada cuidador tem no máximo um paciente; cada paciente, no máximo um cuidador.
3. Nome e idade inteira não negativa são obrigatórios; booleano não é idade.
4. Dados, frases, gestos e amostras são resolvidos pelo vínculo do cuidador.
5. Cadastro de pose exige nome, mensagem e amostra de 63 números finitos; a tela
   solicita dez amostras. Nome duplicado para o mesmo paciente é rejeitado.
6. As cinco poses básicas dispensam treinamento; poses personalizadas são
   comparadas antes das regras básicas, com limiar de distância 0,12.
7. Frase vazia e gesto inválido são rejeitados. As associações são isoladas por paciente.
8. Áudio toca ao mudar gesto ou texto, sem repetição por quadro. Sem gesto válido,
   a comunicação anterior é removida e o áudio é interrompido.
9. Inicialização preserva os dados. A migração
   de pacientes com conta cria backup e remove suas credenciais do banco ativo.

## Requisitos não funcionais

RNF01: quadros processados localmente, sem gravação contínua nem envio externo.
Amostras numéricas são persistidas somente no cadastro explícito de poses.
RNF02: fonte padrão de 16 px, texto do tema #062C4D sobre superfícies claras e
mensagem principal em 22 px. Estados desabilitados, diálogos e diferentes escalas exigem inspeção.
RNF03: 80% das tarefas sem ajuda após orientação e ações em até três interações.
RNF04: indicador visível de câmera ativa e falhas em até dois segundos.
As verificações em ambiente real de 27/11/2026 foram registradas no relatório final.
A comprovação dos percentuais, do prazo e do contraste em todos os estados exige
medições específicas.

## Evoluções fora dos critérios definidos

Múltiplos pacientes, histórico de comunicação, recuperação e alteração de senha,
exportação, troca de vínculo e auditoria persistente não têm histórias com aceite
fechado nesta entrega. Permanecem como evolução, sem promessa de implementação.
