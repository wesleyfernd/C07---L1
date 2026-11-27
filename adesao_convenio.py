# adesao_convenio.py
# tabela intermediaria do n:m entre paciente e convenio.
# a chave primaria e composta (id do paciente + id do convenio), entao pra
# achar uma adesao especifica sempre precisamos dos dois ids.

from conexao import consultar, executar, atualizar
from utils import (mostrar_tabela, ler_texto, ler_inteiro, ler_data,
                   confirmar, pausar)
import paciente
import convenio

SELECT_ADESAO = """
    SELECT ac.Paciente_Pessoa_idPessoa AS id_paciente, p.nome AS paciente,
           ac.Convenio_idConvenio AS id_convenio, cv.nome AS convenio,
           ac.numero_carteirinha, ac.data_adesao
      FROM AdesaoConvenio ac
      JOIN Pessoa   p  ON p.idPessoa    = ac.Paciente_Pessoa_idPessoa
      JOIN Convenio cv ON cv.idConvenio = ac.Convenio_idConvenio
"""

# filtro usado no update e no delete (os dois campos da pk composta)
FILTRO_PK = "Paciente_Pessoa_idPessoa = %s AND Convenio_idConvenio = %s"


def listar_todos():
    colunas, linhas = consultar(SELECT_ADESAO + " ORDER BY p.nome, cv.nome")
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar adesao por:")
    print("1 - Nome do paciente")
    print("2 - Nome do convenio")
    print("3 - Numero da carteirinha")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = "%" + ler_texto("Nome do paciente: ") + "%"
        sql = SELECT_ADESAO + " WHERE p.nome LIKE %s"
    elif opcao == "2":
        valor = "%" + ler_texto("Nome do convenio: ") + "%"
        sql = SELECT_ADESAO + " WHERE cv.nome LIKE %s"
    elif opcao == "3":
        valor = ler_texto("Numero da carteirinha: ")
        sql = SELECT_ADESAO + " WHERE ac.numero_carteirinha = %s"
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql, (valor,))
    mostrar_tabela(colunas, linhas)


def buscar_uma(id_paciente, id_convenio):
    return consultar(
        SELECT_ADESAO + " WHERE ac.Paciente_Pessoa_idPessoa = %s AND ac.Convenio_idConvenio = %s",
        (id_paciente, id_convenio)
    )


def cadastrar():
    print("\nNova adesao de paciente a convenio")
    print("\nPacientes:")
    paciente.listar_simples()
    id_paciente = ler_inteiro("ID do paciente: ")

    print("\nConvenios:")
    convenio.listar_simples()
    id_convenio = ler_inteiro("ID do convenio: ")

    carteirinha = ler_texto("Numero da carteirinha: ")
    data_adesao = ler_data("Data de adesao (dd/mm/aaaa): ")

    # se o paciente ja tiver esse convenio, a pk composta barra (erro 1062)
    resultado = executar(
        "INSERT INTO AdesaoConvenio (Paciente_Pessoa_idPessoa, Convenio_idConvenio, "
        "numero_carteirinha, data_adesao) VALUES (%s, %s, %s, %s)",
        (id_paciente, id_convenio, carteirinha, data_adesao)
    )
    if resultado > 0:
        print("\nAdesao cadastrada!")


def atualizar_adesao():
    print("\nInforme a adesao que vai ser alterada")
    id_paciente = ler_inteiro("ID do paciente: ")
    id_convenio = ler_inteiro("ID do convenio: ")

    colunas, linhas = buscar_uma(id_paciente, id_convenio)
    if not linhas:
        print("Adesao nao encontrada.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")
    novos = {}
    carteirinha = ler_texto("Numero da carteirinha: ", obrigatorio=False)
    data_adesao = ler_data("Data de adesao (dd/mm/aaaa): ", obrigatorio=False)
    if carteirinha: novos["numero_carteirinha"] = carteirinha
    if data_adesao: novos["data_adesao"] = data_adesao

    if atualizar("AdesaoConvenio", novos, FILTRO_PK, (id_paciente, id_convenio)) > 0:
        print("\nAdesao atualizada!")


def excluir():
    print("\nInforme a adesao que vai ser excluida")
    id_paciente = ler_inteiro("ID do paciente: ")
    id_convenio = ler_inteiro("ID do convenio: ")

    colunas, linhas = buscar_uma(id_paciente, id_convenio)
    if not linhas:
        print("Adesao nao encontrada.")
        return
    mostrar_tabela(colunas, linhas)

    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM AdesaoConvenio WHERE " + FILTRO_PK, (id_paciente, id_convenio)) > 0:
            print("\nAdesao excluida.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== ADESOES A CONVENIOS ==========")
        print("1 - Listar todas")
        print("2 - Buscar com filtro")
        print("3 - Cadastrar")
        print("4 - Atualizar (por paciente + convenio)")
        print("5 - Excluir (por paciente + convenio)")
        print("0 - Voltar")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            listar_todos()
        elif opcao == "2":
            buscar_com_filtro()
        elif opcao == "3":
            cadastrar()
        elif opcao == "4":
            atualizar_adesao()
        elif opcao == "5":
            excluir()
        elif opcao == "0":
            break
        else:
            print("Opcao invalida!")
        pausar()
