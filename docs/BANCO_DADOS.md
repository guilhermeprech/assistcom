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
| erros_captura | gesto_id e tipo; tabela legada, sem alimentação automática |

As frases usadas na comunicação são armazenadas em `gestos.mensagem`. Como o fluxo
atual já usa esse campo, o catálogo foi removido do código. Bancos de
versões anteriores podem conter a tabela `mensagens` do catálogo. A aplicação
atual deixa os registros dessa tabela intactos e não a cria em novos bancos.

## Migração

`criar_tabelas()` identifica o esquema antigo por `doentes.usuario_id`. Antes da
migração cria `projeto.db.antes_pacientes.bak`. Copia os dados para pacientes sem
credenciais preservando IDs e referências; mantém cuidadores e remove usuários
exclusivos de pacientes. A verificação de chaves estrangeiras aborta dados inválidos.
Senhas antigas são convertidas em hashes por `migrar_senhas_legadas()`.

As frases salvas em gestos e as amostras existentes são preservadas. A demonstração Maria/João é criada somente quando não há usuários nem
pacientes. Os testes executam migração com bancos temporários e verificam backup,
vínculos, mensagens, integridade e repetição da inicialização.

Banco e backup são ignorados pelo Git e podem conter informações pessoais.
O backup legado pode manter credenciais anteriores à migração; a aplicação não
implementa retenção, criptografia, exportação ou remoção automática de backups.
