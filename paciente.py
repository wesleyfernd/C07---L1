# paciente.py
# paciente e subclasse de pessoa: o id dele e o mesmo idPessoa.
# por isso todo select aqui faz JOIN com pessoa pra pegar o nome, cpf etc.

from conexao import consultar, executar, atualizar, chamar_procedure
from utils import (mostrar_tabela, ler_texto, ler_inteiro, ler_data,
                   confirmar, pausar)

# fn_idade e a function que criamos no banco, ela calcula a idade na hora
SELECT_PACIENTE = """
    SELECT p.idPessoa AS id, p.nome, p.cpf, p.email, p.telefone,
           pa.data_nascimento, fn_idade(pa.data_nascimento) AS idade,
           pa.numero_sus
      FROM Paciente pa
      JOIN Pessoa p ON p.idPessoa = pa.Pessoa_idPessoa
"""


def listar_todos():
    colunas, linhas = consultar(SELECT_PACIENTE + " ORDER BY p.nome")
    mostrar_tabela(colunas, linhas)


def listar_simples():
    # lista curtinha, usada em outros menus pra pessoa ver os ids
    colunas, linhas = consultar(
        "SELECT p.idPessoa AS id, p.nome FROM Paciente pa "
        "JOIN Pessoa p ON p.idPessoa = pa.Pessoa_idPessoa ORDER BY p.nome"
    )
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar paciente por:")
    print("1 - ID")
    print("2 - Nome")
    print("3 - CPF")
    print("4 - Numero do SUS")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = ler_inteiro("ID: ")
        sql = SELECT_PACIENTE + " WHERE p.idPessoa = %s"
    elif opcao == "2":
        valor = "%" + ler_texto("Nome (ou parte dele): ") + "%"
        sql = SELECT_PACIENTE + " WHERE p.nome LIKE %s"
    elif opcao == "3":
        valor = ler_texto("CPF: ")
        sql = SELECT_PACIENTE + " WHERE p.cpf = %s"
    elif opcao == "4":
        valor = ler_texto("Numero do SUS: ")
        sql = SELECT_PACIENTE + " WHERE pa.numero_sus = %s"
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql, (valor,))
    mostrar_tabela(colunas, linhas)


def cadastrar():
    # aqui a gente usa a procedure sp_cadastrar_paciente, que faz os 3 inserts
    # (pessoa -> paciente -> prontuario) dentro de uma transacao.
    # ou grava tudo ou nao grava nada
    print("\nCadastro de paciente")
    nome = ler_texto("Nome: ")
    cpf = ler_texto("CPF (000.000.000-00): ")
    email = ler_texto("Email: ")
    telefone = ler_texto("Telefone (opcional): ", obrigatorio=False)
    data_nascimento = ler_data("Data de nascimento (dd/mm/aaaa): ")
    numero_sus = ler_texto("Numero do SUS (opcional): ", obrigatorio=False)

    resultado = chamar_procedure(
        "sp_cadastrar_paciente",
        (nome, cpf, email, telefone, data_nascimento, numero_sus)
    )
    if resultado:
        print("\nPaciente cadastrado com id", resultado[0][0])
        print("O prontuario dele ja foi aberto automaticamente pela procedure.")


def atualizar_por_id():
    id_paciente = ler_inteiro("\nID do paciente que vai ser alterado: ")
    colunas, linhas = consultar(SELECT_PACIENTE + " WHERE p.idPessoa = %s", (id_paciente,))
    if not linhas:
        print("Paciente nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")

    # campos que ficam na tabela pessoa
    dados_pessoa = {}
    nome = ler_texto("Nome: ", obrigatorio=False)
    email = ler_texto("Email: ", obrigatorio=False)
    telefone = ler_texto("Telefone: ", obrigatorio=False)
    if nome: dados_pessoa["nome"] = nome
    if email: dados_pessoa["email"] = email
    if telefone: dados_pessoa["telefone"] = telefone

    # campos que ficam na tabela paciente
    dados_paciente = {}
    data_nascimento = ler_data("Data de nascimento (dd/mm/aaaa): ", obrigatorio=False)
    numero_sus = ler_texto("Numero do SUS: ", obrigatorio=False)
    if data_nascimento: dados_paciente["data_nascimento"] = data_nascimento
    if numero_sus: dados_paciente["numero_sus"] = numero_sus

    if not dados_pessoa and not dados_paciente:
        print("\nNenhum campo foi alterado.")
        return

    # como os dados estao em duas tabelas (heranca), sao dois updates
    deu_certo = True
    if dados_pessoa:
        if atualizar("Pessoa", dados_pessoa, "idPessoa = %s", (id_paciente,)) < 0:
            deu_certo = False
    if dados_paciente:
        if atualizar("Paciente", dados_paciente, "Pessoa_idPessoa = %s", (id_paciente,)) < 0:
            deu_certo = False

    if deu_certo:
        print("\nPaciente atualizado!")


def excluir():
    id_paciente = ler_inteiro("\nID do paciente que vai ser excluido: ")
    colunas, linhas = consultar(SELECT_PACIENTE + " WHERE p.idPessoa = %s", (id_paciente,))
    if not linhas:
        print("Paciente nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    # apagamos a pessoa, e o cascade leva junto paciente, prontuario,
    # consultas e adesoes. assim nao sobra uma "pessoa" solta no banco
    print("\nAtencao: o prontuario, as consultas e os convenios desse paciente")
    print("tambem serao apagados (ON DELETE CASCADE).")
    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM Pessoa WHERE idPessoa = %s", (id_paciente,)) > 0:
            print("\nPaciente excluido.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== PACIENTES ==========")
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
