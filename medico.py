# medico.py
# medico tambem e subclasse de pessoa. alem disso tem o relacionamento
# recursivo: idSupervisor aponta pra outro medico.

import mysql.connector

from conexao import consultar, executar, atualizar, pegar_conexao, mostrar_erro
from utils import (mostrar_tabela, ler_texto, ler_inteiro, ler_data,
                   confirmar, pausar)

# o LEFT JOIN com a pessoa "ps" e pra trazer o nome do supervisor.
# fn_total_consultas_realizadas e a segunda function que criamos no banco
SELECT_MEDICO = """
    SELECT p.idPessoa AS id, p.nome, p.cpf, p.email, p.telefone,
           m.crm, m.especialidade, m.data_contratacao,
           ps.nome AS supervisor,
           fn_total_consultas_realizadas(m.Pessoa_idPessoa) AS realizadas
      FROM Medico m
      JOIN Pessoa p       ON p.idPessoa  = m.Pessoa_idPessoa
      LEFT JOIN Pessoa ps ON ps.idPessoa = m.idSupervisor
"""


def listar_todos():
    colunas, linhas = consultar(SELECT_MEDICO + " ORDER BY p.nome")
    mostrar_tabela(colunas, linhas)


def listar_simples():
    colunas, linhas = consultar(
        "SELECT p.idPessoa AS id, p.nome, m.especialidade FROM Medico m "
        "JOIN Pessoa p ON p.idPessoa = m.Pessoa_idPessoa ORDER BY p.nome"
    )
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar medico por:")
    print("1 - ID")
    print("2 - Nome")
    print("3 - CRM")
    print("4 - Especialidade")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = ler_inteiro("ID: ")
        sql = SELECT_MEDICO + " WHERE p.idPessoa = %s"
    elif opcao == "2":
        valor = "%" + ler_texto("Nome (ou parte dele): ") + "%"
        sql = SELECT_MEDICO + " WHERE p.nome LIKE %s"
    elif opcao == "3":
        valor = ler_texto("CRM (ex: CRM-MG 10001): ")
        sql = SELECT_MEDICO + " WHERE m.crm = %s"
    elif opcao == "4":
        valor = "%" + ler_texto("Especialidade: ") + "%"
        sql = SELECT_MEDICO + " WHERE m.especialidade LIKE %s"
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql, (valor,))
    mostrar_tabela(colunas, linhas)


def cadastrar():
    # pro medico nao temos procedure, entao fazemos a transacao aqui no python:
    # primeiro insere a pessoa, pega o id gerado e usa ele no insert do medico.
    # se o segundo insert falhar (crm repetido, por ex.) o rollback desfaz o primeiro
    print("\nCadastro de medico")
    nome = ler_texto("Nome: ")
    cpf = ler_texto("CPF (000.000.000-00): ")
    email = ler_texto("Email: ")
    telefone = ler_texto("Telefone (opcional): ", obrigatorio=False)
    crm = ler_texto("CRM (ex: CRM-MG 10006): ")
    especialidade = ler_texto("Especialidade: ")
    data_contratacao = ler_data("Data de contratacao (dd/mm/aaaa): ")

    print("\nMedicos que podem ser supervisores:")
    listar_simples()
    id_supervisor = ler_inteiro("ID do supervisor (ENTER se nao tiver): ", obrigatorio=False)

    con = pegar_conexao()
    cursor = con.cursor()
    try:
        cursor.execute(
            "INSERT INTO Pessoa (nome, cpf, email, telefone) VALUES (%s, %s, %s, %s)",
            (nome, cpf, email, telefone)
        )
        novo_id = cursor.lastrowid  # id que o auto_increment gerou

        cursor.execute(
            "INSERT INTO Medico (Pessoa_idPessoa, crm, especialidade, data_contratacao, idSupervisor) "
            "VALUES (%s, %s, %s, %s, %s)",
            (novo_id, crm, especialidade, data_contratacao, id_supervisor)
        )
        con.commit()
        print("\nMedico cadastrado com id", novo_id)
    except mysql.connector.Error as erro:
        con.rollback()
        mostrar_erro(erro)
    finally:
        cursor.close()


def atualizar_por_id():
    id_medico = ler_inteiro("\nID do medico que vai ser alterado: ")
    colunas, linhas = consultar(SELECT_MEDICO + " WHERE p.idPessoa = %s", (id_medico,))
    if not linhas:
        print("Medico nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")

    dados_pessoa = {}
    nome = ler_texto("Nome: ", obrigatorio=False)
    email = ler_texto("Email: ", obrigatorio=False)
    telefone = ler_texto("Telefone: ", obrigatorio=False)
    if nome: dados_pessoa["nome"] = nome
    if email: dados_pessoa["email"] = email
    if telefone: dados_pessoa["telefone"] = telefone

    dados_medico = {}
    especialidade = ler_texto("Especialidade: ", obrigatorio=False)
    id_supervisor = ler_inteiro("ID do novo supervisor: ", obrigatorio=False)
    if especialidade: dados_medico["especialidade"] = especialidade
    if id_supervisor is not None:
        if id_supervisor == id_medico:
            print("Um medico nao pode ser supervisor dele mesmo, campo ignorado.")
        else:
            dados_medico["idSupervisor"] = id_supervisor

    if not dados_pessoa and not dados_medico:
        print("\nNenhum campo foi alterado.")
        return

    deu_certo = True
    if dados_pessoa:
        if atualizar("Pessoa", dados_pessoa, "idPessoa = %s", (id_medico,)) < 0:
            deu_certo = False
    if dados_medico:
        if atualizar("Medico", dados_medico, "Pessoa_idPessoa = %s", (id_medico,)) < 0:
            deu_certo = False

    if deu_certo:
        print("\nMedico atualizado!")


def excluir():
    id_medico = ler_inteiro("\nID do medico que vai ser excluido: ")
    colunas, linhas = consultar(SELECT_MEDICO + " WHERE p.idPessoa = %s", (id_medico,))
    if not linhas:
        print("Medico nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    # no banco a fk de consulta -> medico e ON DELETE RESTRICT, entao se o
    # medico tiver consultas o mysql nao deixa apagar (pra nao perder historico)
    print("\nObs: medico com consultas registradas nao pode ser excluido.")
    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM Pessoa WHERE idPessoa = %s", (id_medico,)) > 0:
            print("\nMedico excluido.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== MEDICOS ==========")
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
