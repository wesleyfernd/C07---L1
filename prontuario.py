# prontuario.py
# prontuario tem relacionamento 1:1 com paciente: o UNIQUE na fk do banco
# garante que cada paciente tem no maximo um prontuario.

from conexao import consultar, executar, atualizar
from utils import (mostrar_tabela, ler_texto, ler_inteiro, ler_data,
                   confirmar, pausar)

SELECT_PRONTUARIO = """
    SELECT pr.idProntuario, pr.Paciente_Pessoa_idPessoa AS id_paciente,
           p.nome AS paciente, pr.data_abertura, pr.observacoes
      FROM Prontuario pr
      JOIN Pessoa p ON p.idPessoa = pr.Paciente_Pessoa_idPessoa
"""


def listar_todos():
    colunas, linhas = consultar(SELECT_PRONTUARIO + " ORDER BY pr.idProntuario")
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar prontuario por:")
    print("1 - ID do prontuario")
    print("2 - ID do paciente")
    print("3 - Nome do paciente")
    print("4 - Palavra nas observacoes")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = ler_inteiro("ID do prontuario: ")
        sql = SELECT_PRONTUARIO + " WHERE pr.idProntuario = %s"
    elif opcao == "2":
        valor = ler_inteiro("ID do paciente: ")
        sql = SELECT_PRONTUARIO + " WHERE pr.Paciente_Pessoa_idPessoa = %s"
    elif opcao == "3":
        valor = "%" + ler_texto("Nome do paciente: ") + "%"
        sql = SELECT_PRONTUARIO + " WHERE p.nome LIKE %s"
    elif opcao == "4":
        # ex: procurar "alergia" pra achar quem tem alguma alergia anotada
        valor = "%" + ler_texto("Palavra: ") + "%"
        sql = SELECT_PRONTUARIO + " WHERE pr.observacoes LIKE %s"
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql, (valor,))
    mostrar_tabela(colunas, linhas)


def cadastrar():
    # normalmente o prontuario ja nasce junto com o paciente (pela procedure),
    # mas deixamos cadastrar na mao caso algum paciente esteja sem
    print("\nPacientes que ainda NAO tem prontuario:")
    colunas, linhas = consultar("""
        SELECT p.idPessoa AS id, p.nome
          FROM Paciente pa
          JOIN Pessoa p ON p.idPessoa = pa.Pessoa_idPessoa
          LEFT JOIN Prontuario pr ON pr.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
         WHERE pr.idProntuario IS NULL
    """)
    mostrar_tabela(colunas, linhas)
    if not linhas:
        print("Todos os pacientes ja tem prontuario (relacao 1:1).")
        return

    id_paciente = ler_inteiro("ID do paciente: ")
    data_abertura = ler_data("Data de abertura (dd/mm/aaaa): ")
    observacoes = ler_texto("Observacoes (opcional): ", obrigatorio=False)

    resultado = executar(
        "INSERT INTO Prontuario (data_abertura, observacoes, Paciente_Pessoa_idPessoa) "
        "VALUES (%s, %s, %s)",
        (data_abertura, observacoes, id_paciente)
    )
    if resultado > 0:
        print("\nProntuario cadastrado!")


def atualizar_por_id():
    id_prontuario = ler_inteiro("\nID do prontuario que vai ser alterado: ")
    colunas, linhas = consultar(SELECT_PRONTUARIO + " WHERE pr.idProntuario = %s", (id_prontuario,))
    if not linhas:
        print("Prontuario nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")
    novos = {}
    data_abertura = ler_data("Data de abertura (dd/mm/aaaa): ", obrigatorio=False)
    observacoes = ler_texto("Observacoes: ", obrigatorio=False)
    if data_abertura: novos["data_abertura"] = data_abertura
    if observacoes: novos["observacoes"] = observacoes

    if atualizar("Prontuario", novos, "idProntuario = %s", (id_prontuario,)) > 0:
        print("\nProntuario atualizado!")


def excluir():
    id_prontuario = ler_inteiro("\nID do prontuario que vai ser excluido: ")
    colunas, linhas = consultar(SELECT_PRONTUARIO + " WHERE pr.idProntuario = %s", (id_prontuario,))
    if not linhas:
        print("Prontuario nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM Prontuario WHERE idProntuario = %s", (id_prontuario,)) > 0:
            print("\nProntuario excluido.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== PRONTUARIOS ==========")
        print("1 - Listar todos")
        print("2 - Buscar com filtro")
        print("3 - Cadastrar")
        print("4 - Atualizar (por ID)")
        print("5 - Excluir (por ID)")
        print("0 - Voltar")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            listar_todos()
        elif opcao == "2":
            buscar_com_filtro()
        elif opcao == "3":
            cadastrar()
        elif opcao == "4":
            atualizar_por_id()
        elif opcao == "5":
            excluir()
        elif opcao == "0":
            break
        else:
            print("Opcao invalida!")
        pausar()
