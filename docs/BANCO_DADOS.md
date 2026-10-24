# Banco de dados e migração

## Localização e conexão

O arquivo ativo é `projeto.db` na raiz do repositório. `CAMINHO_BANCO` é calculado
com base no caminho de `src/database.py`, independentemente do diretório de onde
o processo foi iniciado. `conectar()` abre SQLite e habilita
`PRAGMA foreign_keys = ON` em cada conexão. Não há criptografia do banco.

## Relacionamentos

```mermaid
erDiagram
    USUARIOS ||--o| CUIDADORES : possui_perfil
    DOENTES o|--o| CUIDADORES : vinculado_a
    DOENTES o|--o{ GESTOS : possui
    GESTOS o|--o| ERROS_CAPTURA : referencia
```

O esquema permite um cuidador sem paciente, um paciente sem cuidador e, por manter
compatibilidade com dados antigos, gestos sem paciente e erros sem gesto. O fluxo
atual de configuração sempre exige paciente para salvar uma mensagem.

## Tabelas

| Tabela | Colunas |
|---|---|
| `usuarios` | `id`, `login`, `senha_hash`, `nome` |
| `cuidadores` | `usuario_id`, `email`, `telefone`, `doente_id` |
| `doentes` | `id`, `nome`, `observacoes`, `diagnostico`, `necessidades`, `idade`, `alergias`, `medicacoes` |
| `gestos` | `id`, `nome`, `mensagem`, `descricao`, `doente_id` |
| `erros_captura` | `id`, `gesto_id`, `tipo` |

### Restrições

- `usuarios.id`, `doentes.id`, `gestos.id` e `erros_captura.id` são chaves primárias
  inteiras com autoincremento no esquema criado atualmente.
- `usuarios.login` é único e obrigatório; `senha_hash` e `nome` também são obrigatórios.
- `cuidadores.usuario_id` é chave primária e referência `usuarios.id`.
- `cuidadores.doente_id` referencia `doentes.id` e é único quando preenchido.
- `doentes.nome` é obrigatório. As demais informações assistenciais aceitam nulo
  no esquema; nome e idade são validados pelo fluxo de cadastro.
- `gestos.nome` e `gestos.mensagem` são obrigatórios.
- O par `gestos.doente_id, gestos.nome` é único; o paciente pode ter várias mensagens,
  uma por nome de gesto. O limite aos três gestos é aplicado pelo controlador.
- `erros_captura.gesto_id` é único quando preenchido e referencia `gestos.id`;
  `tipo` é obrigatório. A captura atual não insere nessa tabela.
- Não há exclusão em cascata, colunas de auditoria ou datas de criação.

`gestos.descricao` é mantida no banco, mas não é editada na tela atual de mensagens.
E-mail e telefone são armazenados no cadastro de cuidador pelo controlador, sem
um formulário funcional no menu.

## Operações principais

| Operação | Comportamento |
|---|---|
| Cadastrar cuidador | Insere usuário com hash e perfil de cuidador na mesma transação |
| Salvar paciente sem vínculo | Insere paciente e atualiza o vínculo do cuidador |
| Salvar paciente já vinculado | Atualiza o registro existente |
| Vincular paciente antigo | Valida disponibilidade e atualiza o vínculo em transação |
| Salvar mensagem | Faz inserção ou atualização por conflito no par paciente/gesto |
| Autenticar | Consulta somente usuários que possuem perfil de cuidador |
| Preparar demonstração | Cria Maria e João somente se não houver usuários nem pacientes |

## Migração do esquema antigo

A migração ocorre em `criar_tabelas()` quando `PRAGMA table_info(doentes)` encontra
a coluna antiga `usuario_id`.

1. Cria uma cópia SQLite do banco em `projeto.db.antes_pacientes.bak`.
2. Desabilita temporariamente a verificação de chaves estrangeiras nessa conexão
   e inicia a transação de alteração do esquema.
3. Renomeia as quatro tabelas dependentes para nomes com sufixo `_legado`.
4. Cria as tabelas atuais. O paciente passa a ter `id` e `nome` próprios.
5. Copia os pacientes, preservando o antigo `usuario_id` como novo `id` e obtendo
   o nome da tabela de usuários.
6. Copia cuidadores, gestos e erros com seus IDs e referências.
7. Remove de `usuarios` os antigos pacientes que não possuem também perfil de cuidador.
8. Remove as tabelas temporárias e executa `PRAGMA foreign_key_check`.
9. Confirma a transação se não houver falhas. Novas conexões usam a verificação
   de chaves estrangeiras normalmente habilitada.

A estrutura esperada é a versão antiga deste repositório; não há mecanismo geral
para migrar bancos modificados manualmente ou versões arbitrárias. Uma falha na
transação desfaz suas alterações, e o backup anterior permite recuperação.
A criação do backup precede a transação; a aplicação não faz restauração automática.

Pacientes sem cuidador permanecem cadastrados. O sistema não escolhe um responsável
automaticamente; a associação é feita pela tela **Dados do paciente**. Contas
legadas sem perfil de cuidador podem continuar em `usuarios`, mas não autenticam.

Depois da migração estrutural, `migrar_senhas_legadas()` converte senhas sem o
prefixo `pbkdf2_sha256$`. Essa operação não troca a senha conhecida pelo cuidador.
A inicialização repetida não recria a migração quando a coluna antiga já não existe.

## Backup e cuidados operacionais

O banco ativo e o backup podem conter dados pessoais, informações assistenciais e
credenciais. O backup pré-migração também pode conter credenciais antigas de
pacientes e senhas em texto, conforme o estado original do banco. A migração do
banco ativo não altera esse arquivo de cópia.

Para uma cópia manual simples, feche o aplicativo antes de copiar o banco. Guarde
a cópia em local protegido. O aplicativo não implementa agendamento, retenção,
exportação ou restauração pela interface. Ao restaurar uma versão antiga, a próxima
abertura pode repetir a migração e sobrescrever o arquivo de backup com esse nome;
preserve separadamente cópias que precisem ser mantidas.

As regras do `.gitignore` excluem o banco SQLite e o backup da migração do
versionamento normal. Não apague o banco para resolver problemas de login:
isso também remove os cadastros e mensagens locais.
