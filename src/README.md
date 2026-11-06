# Mapa do código-fonte

## Pontos de entrada

Execute `python main.py` na raiz do projeto com as dependências instaladas.
`main()` prepara banco, senhas legadas e demonstração antes de abrir Tkinter.
`Aplicacao` mantém a sessão e alterna login/menu.

## Estrutura

```text
main.py
src/
  database.py
  seguranca.py
  controllers/
    usuario_controller.py
    mensagem_controller.py
    gesto_controller.py
  models/
    usuario.py
    cuidador.py
    doente.py
    reconhecimento.py
    erro_captura.py
    hand_landmarker.task
  views/
    login_view.py
    principal_view.py
    doente_view.py
    gesto_view.py
    reconhecimento_view.py
    cuidador_view.py
tests/
  test_autenticacao.py
```

Os arquivos `__init__.py` marcam os pacotes. O banco `projeto.db` é criado em
execução e não integra o código versionado.

## Controladores

| Módulo | Operações principais |
|---|---|
| `usuario_controller` | `cadastrar_cuidador`, `autenticar_usuario`, `buscar_dados_doente`, `salvar_dados_doente`, `cadastrar_doente`, `listar_pacientes_sem_cuidador`, `vincular_paciente` |
| `usuario_controller` — apoio | `listar_usuarios`, `usuario_existe`, `migrar_senhas_legadas`, `setup_inicial` |
| `mensagem_controller` | `GESTOS`, `listar_mensagens`, `salvar_mensagem` |
| `gesto_controller` | `GestoController.iniciar_reconhecimento`, `processar_frame`, `parar_reconhecimento` |

As funções de dados e mensagens recebem o **ID do cuidador** e resolvem o paciente
pelo vínculo. `cadastrar_doente(doente, cuidador_id)` exige um `Doente` com idade
válida e reutiliza o salvamento. Não cria usuário ou senha.

## Modelos e infraestrutura

- `Usuario`: nome e credenciais usadas no cadastro.
- `Cuidador(Usuario)`: acrescenta e-mail e telefone.
- `Doente`: dados assistenciais; não herda `Usuario`.
- `Gesto`: câmera, detector, regras de contagem de dedos e liberação de recursos.
- `ErroCaptura`: mensagens de falhas; sem gravação no banco.
- `database.py`: conexão, esquema e migração para paciente sem conta.
- `seguranca.py`: PBKDF2-SHA256 e verificação da senha.

## Interfaces

`LoginView` chama o controlador e devolve a sessão por callback.
`PrincipalView` abre telas secundárias e encerra a sessão pelo menu.
`DoenteView` mantém o cadastro do paciente e permite vincular um existente.
`GestoView`, apesar do nome, configura mensagens para gestos já reconhecidos.
`ReconhecimentoView` lê os quadros via controlador e atualiza a imagem pelo ciclo
Tkinter. `CuidadorView` é preliminar: não tem persistência nem ligação com o menu.

## Convenções e pontos de atenção

Use `conectar()` para obter conexões com chaves estrangeiras habilitadas e feche-as
após o uso. Valores de entrada são enviados por parâmetros SQL. Operações de
cadastro e vínculo usam transações para manter registros relacionados consistentes.
O controlador valida mensagens e dados; a interface também trata nome e idade.

Os nomes `Doente`, `doentes` e `doente_id` são mantidos por compatibilidade com o
projeto. Na experiência do usuário e na documentação, utiliza-se paciente.
Os métodos de cadastro/alteração/exclusão de `Gesto` manipulam apenas memória;
a persistência das mensagens está em `mensagem_controller`.

Veja [arquitetura](../docs/ARQUITETURA.md), [banco](../docs/BANCO_DADOS.md) e
[testes](../docs/TESTES.md) antes de modificar contratos ou relacionamentos.
