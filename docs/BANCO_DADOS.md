# Banco de dados e migração

SQLite local em `projeto.db`, resolvido a partir do arquivo `database.py`.
Cada conexão habilita chaves estrangeiras. Operações de escrita usam transações
e parâmetros SQL. O banco não é criptografado.

| Tabela | Campos e restrições relevantes |
|---|---|
| usuarios | ID, login único, nome e hash PBKDF2-SHA256 |
| cuidadores | usuario_id, email, telefone, doente_id único e opcional |
| doentes | ID, nome, idade e informações assistenciais; sem credenciais |
| gestos | ID, nome, mensagem, descrição, doente_id; par paciente/nome único |
| amostras_gestos | gesto_id com exclusão em cascata; vetor JSON de 63 números |
| mensagens | ID, doente_id, texto não vazio; par paciente/texto único |
| erros_captura | gesto_id e tipo; tabela legada, sem alimentação automática |

O catálogo é separado dos gestos. Associar uma mensagem copia o texto para o
registro do gesto por compatibilidade com o esquema existente. Não há edição do
texto do catálogo: novas versões são novos textos. Alterar associação não apaga
textos anteriores. Cadastro/edição de pose também disponibiliza o texto no catálogo.

## Migração

`criar_tabelas()` identifica o esquema antigo por `doentes.usuario_id`. Antes da
migração cria `projeto.db.antes_pacientes.bak`. Copia os dados para pacientes sem
credenciais preservando IDs e referências; mantém cuidadores e remove usuários
exclusivos de pacientes. A verificação de chaves estrangeiras aborta dados inválidos.
Senhas antigas são convertidas em hashes por `migrar_senhas_legadas()`.

Na inicialização, mensagens existentes em gestos são inseridas no catálogo com
`INSERT OR IGNORE`; não há duplicação por texto/paciente. Amostras existentes
permanecem. A demonstração Maria/João é criada somente quando não há usuários nem
pacientes. Os testes executam migração com bancos temporários e verificam backup,
vínculos, mensagens, integridade e repetição da inicialização.

Banco e backup são ignorados pelo Git e podem conter informações pessoais.
O backup legado pode manter credenciais anteriores à migração; a aplicação não
implementa retenção, criptografia, exportação ou remoção automática de backups.
