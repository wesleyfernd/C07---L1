# convenio.py
# tabela simples, sem heranca. o lado "convenio" do n:m com paciente.

from conexao import consultar, executar, atualizar
from utils import mostrar_tabela, ler_texto, ler_inteiro, confirmar, pausar

# o LEFT JOIN conta quantos pacientes cada convenio tem (inclusive os com 0)
SELECT_CONVENIO = """
    SELECT cv.idConvenio, cv.nome, cv.telefone,
           COUNT(ac.Paciente_Pessoa_idPessoa) AS qtd_pacientes
      FROM Convenio cv
      LEFT JOIN AdesaoConvenio ac ON ac.Convenio_idConvenio = cv.idConvenio
"""
AGRUPAR = " GROUP BY cv.idConvenio, cv.nome, cv.telefone ORDER BY cv.idConvenio"


def listar_todos():
    colunas, linhas = consultar(SELECT_CONVENIO + AGRUPAR)
    mostrar_tabela(colunas, linhas)


def listar_simples():
    colunas, linhas = consultar("SELECT idConvenio AS id, nome FROM Convenio ORDER BY nome")
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar convenio por:")
    print("1 - ID")
    print("2 - Nome")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = ler_inteiro("ID: ")
        sql = SELECT_CONVENIO + " WHERE cv.idConvenio = %s" + AGRUPAR
    elif opcao == "2":
        valor = "%" + ler_texto("Nome (ou parte dele): ") + "%"
        sql = SELECT_CONVENIO + " WHERE cv.nome LIKE %s" + AGRUPAR
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql, (valor,))
    mostrar_tabela(colunas, linhas)


def cadastrar():
    print("\nCadastro de convenio")
    nome = ler_texto("Nome: ")
    telefone = ler_texto("Telefone (opcional): ", obrigatorio=False)

    if executar("INSERT INTO Convenio (nome, telefone) VALUES (%s, %s)", (nome, telefone)) > 0:
        print("\nConvenio cadastrado!")


def atualizar_por_id():
    # update COM filtro (id)
    id_convenio = ler_inteiro("\nID do convenio que vai ser alterado: ")
    colunas, linhas = consultar("SELECT * FROM Convenio WHERE idConvenio = %s", (id_convenio,))
    if not linhas:
        print("Convenio nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")
    novos = {}
    nome = ler_texto("Nome: ", obrigatorio=False)
    telefone = ler_texto("Telefone: ", obrigatorio=False)
    if nome: novos["nome"] = nome
    if telefone: novos["telefone"] = telefone

    if atualizar("Convenio", novos, "idConvenio = %s", (id_convenio,)) > 0:
        print("\nConvenio atualizado!")


def atualizar_todos_sem_filtro():
    # update SEM filtro: vale pra todos os convenios de uma vez.
    # caso de uso: a clinica passou a usar uma central unica de atendimento
    # pra todos os convenios, entao o telefone de todos muda pro mesmo numero
    print("\nAtualizar o telefone de TODOS os convenios")
    listar_todos()
    telefone = ler_texto("\nNovo telefone para todos: ")

    if confirmar("Isso altera TODOS os convenios. Tem certeza?"):
        afetadas = executar("UPDATE Convenio SET telefone = %s", (telefone,))
        if afetadas >= 0:
            print("\n" + str(afetadas) + " convenio(s) atualizado(s).")
    else:
        print("Operacao cancelada.")


def excluir():
    id_convenio = ler_inteiro("\nID do convenio que vai ser excluido: ")
    colunas, linhas = consultar(SELECT_CONVENIO + " WHERE cv.idConvenio = %s" + AGRUPAR, (id_convenio,))
    if not linhas:
        print("Convenio nao encontrado.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nAtencao: as adesoes dos pacientes a esse convenio tambem serao")
    print("apagadas (ON DELETE CASCADE).")
    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM Convenio WHERE idConvenio = %s", (id_convenio,)) > 0:
            print("\nConvenio excluido.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== CONVENIOS ==========")
        print("1 - Listar todos")
        print("2 - Buscar com filtro")
        print("3 - Cadastrar")
        print("4 - Atualizar um convenio (por ID)")
        print("5 - Atualizar telefone de todos (sem filtro)")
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
            atualizar_todos_sem_filtro()
        elif opcao == "6":
            excluir()
        elif opcao == "0":
            break
        else:
            print("Opcao invalida!")
        pausar()
