# main.py
# arquivo principal: conecta no banco e mostra o menu.
# pra rodar: python main.py

import mysql.connector

import conexao
import pessoa
import paciente
import medico
import prontuario
import consulta
import convenio
import adesao_convenio
import relatorios


def menu_principal():
    while True:
        print("\n======================================")
        print("        SISTEMA CLINICA MEDICA")
        print("======================================")
        print("1 - Pessoas")
        print("2 - Pacientes")
        print("3 - Medicos")
        print("4 - Prontuarios")
        print("5 - Consultas")
        print("6 - Convenios")
        print("7 - Adesoes a convenios")
        print("8 - Relatorios (joins)")
        print("0 - Sair")
        opcao = input("Escolha uma opcao: ").strip()

        if opcao == "1":
            pessoa.menu()
        elif opcao == "2":
            paciente.menu()
        elif opcao == "3":
            medico.menu()
        elif opcao == "4":
            prontuario.menu()
        elif opcao == "5":
            consulta.menu()
        elif opcao == "6":
            convenio.menu()
        elif opcao == "7":
            adesao_convenio.menu()
        elif opcao == "8":
            relatorios.menu()
        elif opcao == "0":
            print("\nSaindo... ate mais!")
            break
        else:
            print("Opcao invalida!")


if __name__ == "__main__":
    try:
        con = conexao.conectar()
        print("Conectado ao banco", conexao.BANCO, "com sucesso!")
    except mysql.connector.Error as erro:
        print("Nao foi possivel conectar no MySQL:", erro.msg)
        print("Confira usuario/senha no arquivo conexao.py e se o script SQL ja foi executado.")
        exit()

    try:
        menu_principal()
    except KeyboardInterrupt:
        # se apertar ctrl+c nao aparece aquele erro feio
        print("\n\nPrograma encerrado.")
    finally:
        con.close()
