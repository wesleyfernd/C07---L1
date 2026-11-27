# conexao.py
# aqui fica tudo que fala direto com o mysql: abrir a conexao e as funcoes
# que executam os comandos. os outros arquivos so chamam essas funcoes,
# assim a gente nao precisa repetir cursor/commit/try em todo lugar.

import mysql.connector

# dados de acesso ao banco
# cada um do grupo troca pela senha do seu mysql antes de rodar
HOST = "localhost"
USUARIO = "root"
SENHA = "rootroot"
BANCO = "clinica_medica"

# a conexao fica guardada aqui depois que o main.py chama conectar()
con = None


def conectar():
    global con
    con = mysql.connector.connect(
        host=HOST,
        user=USUARIO,
        password=SENHA,
        database=BANCO
    )
    return con


def pegar_conexao():
    # usado quando precisamos de mais controle (ex: transacao no cadastro de medico)
    return con


def mostrar_erro(erro):
    # traduz os erros mais comuns do mysql pra uma mensagem que o usuario entenda
    if erro.errno == 1062:
        print("\nErro: ja existe um registro com esse valor (cpf, email, crm ou id repetido).")
    elif erro.errno == 1451:
        print("\nErro: nao da pra apagar/alterar, existem outros registros ligados a esse.")
    elif erro.errno == 1452:
        print("\nErro: o id informado nao existe na tabela relacionada.")
    else:
        # erros dos nossos triggers e procedures (SIGNAL) caem aqui,
        # e a mensagem que a gente escreveu no sql aparece pro usuario
        print("\nErro do banco:", erro.msg)


def consultar(sql, valores=()):
    # roda um SELECT e devolve o nome das colunas e as linhas
    cursor = con.cursor()
    try:
        cursor.execute(sql, valores)
        linhas = cursor.fetchall()
        colunas = [coluna[0] for coluna in cursor.description]
        return colunas, linhas
    except mysql.connector.Error as erro:
        mostrar_erro(erro)
        return [], []
    finally:
        cursor.close()


def executar(sql, valores=()):
    # roda INSERT, UPDATE ou DELETE e confirma com commit
    # devolve quantas linhas foram afetadas, ou -1 se deu erro
    cursor = con.cursor()
    try:
        cursor.execute(sql, valores)
        con.commit()
        return cursor.rowcount
    except mysql.connector.Error as erro:
        con.rollback()  # desfaz se algo deu errado
        mostrar_erro(erro)
        return -1
    finally:
        cursor.close()


def atualizar(tabela, novos_valores, condicao, valores_condicao):
    # monta o UPDATE so com os campos que o usuario preencheu
    # novos_valores e um dicionario tipo {"nome": "Joao", "telefone": "..."}
    if not novos_valores:
        print("\nNenhum campo foi alterado.")
        return 0

    partes = []
    for coluna in novos_valores:
        partes.append(coluna + " = %s")

    sql = "UPDATE " + tabela + " SET " + ", ".join(partes) + " WHERE " + condicao
    valores = list(novos_valores.values()) + list(valores_condicao)
    return executar(sql, valores)


def chamar_procedure(nome, argumentos):
    # chama uma procedure do banco (ex: sp_cadastrar_paciente)
    # e devolve o que ela mostrou no SELECT final
    cursor = con.cursor()
    try:
        cursor.callproc(nome, argumentos)
        resultado = None
        for r in cursor.stored_results():
            resultado = r.fetchall()
        con.commit()
        return resultado
    except mysql.connector.Error as erro:
        con.rollback()
        mostrar_erro(erro)
        return None
    finally:
        cursor.close()
