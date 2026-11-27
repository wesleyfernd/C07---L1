# Parte 3 - Integracao com Python

Nessa ultima etapa ligamos o banco `clinica_medica` (feito nas partes 1 e 2) a uma aplicacao em Python que roda no terminal. Por um menu da pra cadastrar, buscar, atualizar e excluir dados de todas as entidades, e ver os relatorios com JOIN.

## Como rodar

1. Rode o script SQL da parte 2 (`Projeto_C07_pt2.sql`) no MySQL Workbench pra criar o banco com os dados.
2. Instale a biblioteca de conexao:
   ```
   pip install -r requirements.txt
   ```
3. Abra o `conexao.py` e troque `SENHA` (e `USUARIO`, se precisar) pelos dados do seu MySQL.
4. Rode:
   ```
   python main.py
   ```

> Usamos o usuario `root`, porque os usuarios da role `role_recepcao` nao podem dar DELETE nem acessar o prontuario (de proposito, foi assim que definimos a role na parte 2).

## Organizacao dos arquivos

| Arquivo | O que faz |
|---|---|
| `main.py` | Menu principal, abre e fecha a conexao |
| `conexao.py` | Conexao com o MySQL e funcoes que executam os comandos (consultar, executar, atualizar, chamar procedure) |
| `utils.py` | Leitura do teclado com validacao (datas, horas, numeros) e exibicao em tabela |
| `pessoa.py` | CRUD de Pessoa (superclasse da heranca) |
| `paciente.py` | CRUD de Paciente (subclasse) |
| `medico.py` | CRUD de Medico (subclasse, com supervisor recursivo) |
| `prontuario.py` | CRUD de Prontuario (1:1 com paciente) |
| `consulta.py` | CRUD de Consulta (1:N com paciente e medico) |
| `convenio.py` | CRUD de Convenio |
| `adesao_convenio.py` | CRUD da tabela intermediaria do N:M |
| `relatorios.py` | Consultas com JOIN |

Cada entidade tem o proprio arquivo com uma funcao `menu()`. Todas seguem o mesmo padrao: listar todos, buscar com filtro, cadastrar, atualizar e excluir.

## Como atendemos cada requisito

**CRUD das entidades:** as 7 tabelas (Pessoa, Paciente, Medico, Prontuario, Consulta, Convenio e AdesaoConvenio) tem menu proprio.

**Buscas:** toda entidade tem "Listar todos" (busca geral) e "Buscar com filtro", onde o usuario escolhe o campo (id, nome, cpf, status, data...). Nos campos de texto usamos `LIKE` pra achar so com parte do nome.

**Joins (menu Relatorios):**
- 1:1: Paciente x Prontuario
- 1:N: Medico x Consultas (total, realizadas, agendadas e canceladas por medico)
- N:M: Paciente x Convenio, passando pela AdesaoConvenio

**Update com e sem filtro:**
- Com filtro por ID: em todas as entidades (o usuario deixa em branco o que nao quer mudar)
- Com filtro mais amplo: em Consultas, muda o status de todas as consultas de uma data de uma vez
- Sem filtro: em Convenios, muda o telefone de todos (ex: a clinica passou a usar uma central unica), com confirmacao antes

**Delete:** sempre com filtro pela chave primaria (na AdesaoConvenio sao os dois ids da chave composta). Antes de apagar o sistema mostra o registro e pede confirmacao, e avisa quando o `ON DELETE CASCADE` vai levar outros registros junto.

## Objetos do banco usados pela aplicacao

- **Procedure `sp_cadastrar_paciente`**: usada no cadastro de paciente (cria pessoa, paciente e prontuario numa transacao so)
- **Procedure `sp_agendar_consulta`**: usada pra agendar consulta
- **Function `fn_idade`**: mostra a idade na listagem de pacientes e nos relatorios
- **Function `fn_total_consultas_realizadas`**: coluna "realizadas" na listagem de medicos
- **View `vw_agenda_consultas`**: listagem e buscas de consultas
- **View `vw_pacientes_convenios`**: relatorio extra
- **Triggers de conflito de horario**: se tentar agendar ou remarcar pra um horario ocupado, a mensagem do trigger aparece na tela
- **Triggers da heranca disjunta**: impedem que a mesma pessoa seja paciente e medico

## Extras

- Transacao feita no Python no cadastro de medico (se o insert do medico falhar, o da pessoa e desfeito com rollback)
- Mensagens de erro do MySQL traduzidas (cpf/email repetido, id que nao existe, registro com dependencias)
- Datas digitadas no formato brasileiro (dd/mm/aaaa) e convertidas pro formato do MySQL
- Relatorios extras: ficha completa do paciente (os 3 relacionamentos juntos), medicos e supervisores (recursivo), pacientes sem convenio
