# pessoa.py
# pessoa e a superclasse da heranca: os dados comuns (nome, cpf, email,
# telefone) ficam aqui, e paciente/medico so guardam o que e especifico deles.

from conexao import consultar, executar, atualizar
from utils import mostrar_tabela, ler_texto, ler_inteiro, confirmar, pausar

# o CASE mostra o papel de cada pessoa olhando nas subclasses (heranca)
SELECT_PESSOA = """
    SELECT p.idPessoa, p.nome, p.cpf, p.email, p.telefone,
           CASE WHEN pa.Pessoa_idPessoa IS NOT NULL THEN 'Paciente'
                WHEN m.Pessoa_idPessoa  IS NOT NULL THEN 'Medico'
                ELSE 'Sem papel'
           END AS papel
      FROM Pessoa p
      LEFT JOIN Paciente pa ON pa.Pessoa_idPessoa = p.idPessoa
      LEFT JOIN Medico   m  ON m.Pessoa_idPessoa  = p.idPessoa
"""


def listar_todos():
    colunas, linhas = consultar(SELECT_PESSOA + " ORDER BY p.idPessoa")
    mostrar_tabela(colunas, linhas)


def buscar_com_filtro():
    print("\nBuscar pessoa por:")
    print("1 - ID")
    print("2 - Nome")
    print("3 - CPF")
    print("4 - Email")
    opcao = input("Escolha: ").strip()

    if opcao == "1":
        valor = ler_inteiro("ID: ")
        sql = SELECT_PESSOA + " WHERE p.idPessoa = %s"
    elif opcao == "2":
        # o LIKE com % deixa achar pedaco do nome (ex: "ana" acha "Ana Beatriz")
        valor = "%" + ler_texto("Nome (ou parte dele): ") + "%"
        sql = SELECT_PESSOA + " WHERE p.nome LIKE %s"
    elif opcao == "3":
        valor = ler_texto("CPF: ")
        sql = SELECT_PESSOA + " WHERE p.cpf = %s"
    elif opcao == "4":
        valor = "%" + ler_texto("Email (ou parte dele): ") + "%"
        sql = SELECT_PESSOA + " WHERE p.email LIKE %s"
    else:
        print("Opcao invalida.")
        return

    colunas, linhas = consultar(sql, (valor,))
    mostrar_tabela(colunas, linhas)


def cadastrar():
    # cadastra so a pessoa, sem papel. pra paciente ou medico e melhor
    # usar o menu deles, que ja cria a pessoa junto
    print("\nCadastro de pessoa (sem papel definido)")
    print("Dica: para paciente ou medico use o menu proprio de cada um.")
    nome = ler_texto("Nome: ")
    cpf = ler_texto("CPF (000.000.000-00): ")
    email = ler_texto("Email: ")
    telefone = ler_texto("Telefone (opcional): ", obrigatorio=False)

    resultado = executar(
        "INSERT INTO Pessoa (nome, cpf, email, telefone) VALUES (%s, %s, %s, %s)",
        (nome, cpf, email, telefone)
    )
    if resultado > 0:
        print("\nPessoa cadastrada com sucesso!")


def atualizar_por_id():
    id_pessoa = ler_inteiro("\nID da pessoa que vai ser alterada: ")
    colunas, linhas = consultar(SELECT_PESSOA + " WHERE p.idPessoa = %s", (id_pessoa,))
    if not linhas:
        print("Pessoa nao encontrada.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nDigite os novos valores (deixe em branco para manter o atual)")
    novos = {}
    nome = ler_texto("Nome: ", obrigatorio=False)
    cpf = ler_texto("CPF: ", obrigatorio=False)
    email = ler_texto("Email: ", obrigatorio=False)
    telefone = ler_texto("Telefone: ", obrigatorio=False)

    # so entra no update o que foi preenchido
    if nome: novos["nome"] = nome
    if cpf: novos["cpf"] = cpf
    if email: novos["email"] = email
    if telefone: novos["telefone"] = telefone

    if atualizar("Pessoa", novos, "idPessoa = %s", (id_pessoa,)) > 0:
        print("\nPessoa atualizada!")


def excluir():
    # delete sempre com filtro pelo id, nunca apaga tudo de uma vez
    id_pessoa = ler_inteiro("\nID da pessoa que vai ser excluida: ")
    colunas, linhas = consultar(SELECT_PESSOA + " WHERE p.idPessoa = %s", (id_pessoa,))
    if not linhas:
        print("Pessoa nao encontrada.")
        return
    mostrar_tabela(colunas, linhas)

    print("\nAtencao: se for paciente, o prontuario, as consultas e as adesoes")
    print("dele tambem somem (ON DELETE CASCADE).")
    if confirmar("Confirma a exclusao?"):
        if executar("DELETE FROM Pessoa WHERE idPessoa = %s", (id_pessoa,)) > 0:
            print("\nPessoa excluida.")
    else:
        print("Exclusao cancelada.")


def menu():
    while True:
        print("\n========== PESSOAS ==========")
        print("1 - Listar todas")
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
