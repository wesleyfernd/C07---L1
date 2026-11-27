# consulta.py
# consulta liga paciente e medico (os dois sao 1:N com consulta).
# aqui aparecem varios objetos do banco: a view da agenda, a procedure de
# agendamento e o trigger que barra conflito de horario.

from conexao import consultar, executar, atualizar, chamar_procedure
from utils import (mostrar_tabela, ler_texto, ler_inteiro, ler_data, ler_hora,
                   ler_opcao, confirmar, pausar)
import paciente
import medico

STATUS = ["agendada", "realizada", "cancelada"]

# a view vw_agenda_consultas ja faz os joins com paciente, medico e pessoa,
# entao aqui e so dar select nela
SELECT_AGENDA = "SELECT * FROM vw_agenda_consultas"


def listar_todos():
    colunas, linhas = consultar(SELECT_AGENDA + " ORDER BY data_consulta, horario")
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar consulta por:")
    print("1 - ID da consulta")
    print("2 - Status")
    print("3 - Data")
    print("4 - Nome do paciente")
    print("5 - Nome do medico")
    print("6 - Especialidade")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = ler_inteiro("ID: ")
        sql = SELECT_AGENDA + " WHERE idConsulta = %s"
    elif opcao == "2":
        valor = ler_opcao("Status", STATUS)
        sql = SELECT_AGENDA + " WHERE status = %s"
    elif opcao == "3":
        valor = ler_data("Data (dd/mm/aaaa): ")
        sql = SELECT_AGENDA + " WHERE data_consulta = %s"
    elif opcao == "4":
        valor = "%" + ler_texto("Nome do paciente: ") + "%"
        sql = SELECT_AGENDA + " WHERE paciente LIKE %s"
    elif opcao == "5":
        valor = "%" + ler_texto("Nome do medico: ") + "%"
        sql = SELECT_AGENDA + " WHERE medico LIKE %s"
    elif opcao == "6":
        valor = "%" + ler_texto("Especialidade: ") + "%"
        sql = SELECT_AGENDA + " WHERE especialidade LIKE %s"
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql + " ORDER BY data_consulta, horario", (valor,))
    mostrar_tabela(colunas, linhas)


def cadastrar():
    # usamos a procedure sp_agendar_consulta: ela confere se paciente e medico
    # existem e se a data nao ja passou. o conflito de horario quem barra e o trigger
    print("\nAgendar consulta")
    print("\nPacientes:")
    paciente.listar_simples()
    id_paciente = ler_inteiro("ID do paciente: ")

    print("\nMedicos:")
    medico.listar_simples()
    id_medico = ler_inteiro("ID do medico: ")

    data = ler_data("Data (dd/mm/aaaa): ")
    horario = ler_hora("Horario (hh:mm): ")

    resultado = chamar_procedure("sp_agendar_consulta", (id_paciente, id_medico, data, horario))
    if resultado:
        print("\nConsulta agendada com id", resultado[0][0])


def atualizar_por_id():
    # update COM filtro: altera so uma consulta, escolhida pelo id
    id_consulta = ler_inteiro("\nID da consulta que vai ser alterada: ")
    colunas, linhas = consultar(SELECT_AGENDA + " WHERE idConsulta = %s", (id_consulta,))
    if not linhas:
        print("Consulta nao encontrada.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")
    novos = {}
    data = ler_data("Nova data (dd/mm/aaaa): ", obrigatorio=False)
    horario = ler_hora("Novo horario (hh:mm): ", obrigatorio=False)
    status = ler_opcao("Novo status", STATUS, obrigatorio=False)
    if data: novos["data_consulta"] = data
    if horario: novos["horario"] = horario
    if status: novos["status"] = status

    # se o novo horario ja estiver ocupado, o trigger trg_consulta_conflito_update
    # cancela o update e a mensagem dele aparece na tela
    if atualizar("Consulta", novos, "idConsulta = %s", (id_consulta,)) > 0:
        print("\nConsulta atualizada!")


def atualizar_status_em_lote():
    # update de varias consultas de uma vez, usando um filtro mais amplo
    # ex: no fim do dia marcar todas as agendadas daquela data como realizadas
    print("\nAtualizar o status de todas as consultas de uma data")
    data = ler_data("Data (dd/mm/aaaa): ")
    status_atual = ler_opcao("Status atual das consultas", STATUS)
    novo_status = ler_opcao("Mudar para", STATUS)

    colunas, linhas = consultar(
        SELECT_AGENDA + " WHERE data_consulta = %s AND status = %s", (data, status_atual)
    )
    mostrar_tabela(colunas, linhas)
    if not linhas:
        return

    if confirmar("Atualizar essas " + str(len(linhas)) + " consulta(s)?"):
        afetadas = executar(
            "UPDATE Consulta SET status = %s WHERE data_consulta = %s AND status = %s",
            (novo_status, data, status_atual)
        )
        if afetadas >= 0:
            print("\n" + str(afetadas) + " consulta(s) atualizada(s).")


def excluir():
    id_consulta = ler_inteiro("\nID da consulta que vai ser excluida: ")
    colunas, linhas = consultar(SELECT_AGENDA + " WHERE idConsulta = %s", (id_consulta,))
    if not linhas:
        print("Consulta nao encontrada.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDica: se a consulta so nao vai acontecer, da pra mudar o status")
    print("pra 'cancelada' em vez de apagar, assim o historico fica guardado.")
    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM Consulta WHERE idConsulta = %s", (id_consulta,)) > 0:
            print("\nConsulta excluida.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== CONSULTAS ==========")
        print("1 - Listar todas (agenda)")
        print("2 - Buscar com filtro")
        print("3 - Agendar")
        print("4 - Atualizar uma consulta (por ID)")
        print("5 - Atualizar status de varias consultas (por data)")
        print("6 - Excluir (por ID)")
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
            atualizar_status_em_lote()
        elif opcao == "6":
            excluir()
        elif opcao == "0":
            break
        else:
            print("Opcao invalida!")
        pausar()
