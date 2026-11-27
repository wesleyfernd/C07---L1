# relatorios.py
# consultas com JOIN pedidas no trabalho: uma de cada tipo de relacionamento
# (1:1, 1:N e N:M), mais algumas extras que ja tinhamos no script sql.

from conexao import consultar
from utils import mostrar_tabela, pausar


def join_1_1():
    # 1:1 -> paciente x prontuario (cada paciente tem um prontuario so)
    # o join com pessoa traz o nome por causa da heranca
    print("\n[1:1] Pacientes e seus prontuarios")
    colunas, linhas = consultar("""
        SELECT p.idPessoa, p.nome,
               fn_idade(pa.data_nascimento) AS idade,
               pr.idProntuario, pr.data_abertura, pr.observacoes
          FROM Paciente pa
          JOIN Pessoa     p  ON p.idPessoa = pa.Pessoa_idPessoa
          JOIN Prontuario pr ON pr.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
         ORDER BY pr.data_abertura
    """)
    mostrar_tabela(colunas, linhas)


def join_1_n():
    # 1:N -> medico x consultas (um medico tem varias consultas)
    # LEFT JOIN pra aparecer ate medico que nao tem nenhuma consulta
    print("\n[1:N] Resumo de consultas por medico")
    colunas, linhas = consultar("""
        SELECT pm.nome AS medico, m.especialidade,
               COUNT(c.idConsulta) AS total,
               COUNT(CASE WHEN c.status = 'realizada' THEN 1 END) AS realizadas,
               COUNT(CASE WHEN c.status = 'agendada'  THEN 1 END) AS agendadas,
               COUNT(CASE WHEN c.status = 'cancelada' THEN 1 END) AS canceladas
          FROM Medico m
          JOIN Pessoa pm       ON pm.idPessoa = m.Pessoa_idPessoa
          LEFT JOIN Consulta c ON c.Medico_Pessoa_idPessoa = m.Pessoa_idPessoa
         GROUP BY m.Pessoa_idPessoa, pm.nome, m.especialidade
         ORDER BY total DESC, pm.nome
    """)
    mostrar_tabela(colunas, linhas)


def join_n_m():
    # N:M -> paciente x convenio, passando pela tabela AdesaoConvenio
    print("\n[N:M] Pacientes por convenio")
    colunas, linhas = consultar("""
        SELECT cv.nome AS convenio,
               COUNT(ac.Paciente_Pessoa_idPessoa) AS qtd_pacientes,
               GROUP_CONCAT(p.nome ORDER BY p.nome SEPARATOR ', ') AS pacientes
          FROM Convenio cv
          LEFT JOIN AdesaoConvenio ac ON ac.Convenio_idConvenio = cv.idConvenio
          LEFT JOIN Pessoa p          ON p.idPessoa = ac.Paciente_Pessoa_idPessoa
         GROUP BY cv.idConvenio, cv.nome
         ORDER BY qtd_pacientes DESC, cv.nome
    """)
    mostrar_tabela(colunas, linhas)


def ficha_completa():
    # extra: os tres relacionamentos numa consulta so.
    # COUNT(DISTINCT) evita contar repetido por causa das linhas que os joins multiplicam
    print("\n[Extra] Ficha completa do paciente (1:1 + 1:N + N:M)")
    colunas, linhas = consultar("""
        SELECT p.nome AS paciente,
               fn_idade(pa.data_nascimento) AS idade,
               pr.data_abertura AS prontuario_desde,
               COUNT(DISTINCT c.idConsulta) AS consultas,
               GROUP_CONCAT(DISTINCT cv.nome ORDER BY cv.nome SEPARATOR ', ') AS convenios
          FROM Paciente pa
          JOIN Pessoa p               ON p.idPessoa = pa.Pessoa_idPessoa
          JOIN Prontuario pr          ON pr.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
          LEFT JOIN Consulta c        ON c.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
          LEFT JOIN AdesaoConvenio ac ON ac.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
          LEFT JOIN Convenio cv       ON cv.idConvenio = ac.Convenio_idConvenio
         GROUP BY pa.Pessoa_idPessoa, p.nome, pa.data_nascimento, pr.data_abertura
         ORDER BY consultas DESC, p.nome
    """)
    mostrar_tabela(colunas, linhas)


def medicos_e_supervisores():
    # extra: relacionamento recursivo (auto-join na tabela medico)
    print("\n[Extra] Medicos e seus supervisores (recursivo)")
    colunas, linhas = consultar("""
        SELECT pm.nome AS medico, m.especialidade, ps.nome AS supervisor
          FROM Medico m
          JOIN Pessoa pm       ON pm.idPessoa = m.Pessoa_idPessoa
          LEFT JOIN Medico sup ON sup.Pessoa_idPessoa = m.idSupervisor
          LEFT JOIN Pessoa ps  ON ps.idPessoa = sup.Pessoa_idPessoa
         ORDER BY ps.nome, pm.nome
    """)
    mostrar_tabela(colunas, linhas)


def pacientes_sem_convenio():
    # extra: LEFT JOIN + IS NULL pra achar quem nao tem nenhum convenio
    print("\n[Extra] Pacientes sem convenio")
    colunas, linhas = consultar("""
        SELECT p.idPessoa, p.nome
          FROM Paciente pa
          JOIN Pessoa p               ON p.idPessoa = pa.Pessoa_idPessoa
          LEFT JOIN AdesaoConvenio ac ON ac.Paciente_Pessoa_idPessoa = pa.Pessoa_idPessoa
         WHERE ac.Convenio_idConvenio IS NULL
    """)
    mostrar_tabela(colunas, linhas)


def view_pacientes_convenios():
    # extra: usando a segunda view que criamos no banco
    print("\n[Extra] View vw_pacientes_convenios")
    colunas, linhas = consultar("SELECT * FROM vw_pacientes_convenios ORDER BY paciente, convenio")
    mostrar_tabela(colunas, linhas)


def menu():
    while True:
        print("\n========== RELATORIOS (JOINS) ==========")
        print("1 - [1:1] Pacientes e prontuarios")
        print("2 - [1:N] Consultas por medico")
        print("3 - [N:M] Pacientes por convenio")
        print("4 - [Extra] Ficha completa do paciente")
        print("5 - [Extra] Medicos e supervisores (recursivo)")
        print("6 - [Extra] Pacientes sem convenio")
        print("7 - [Extra] View de pacientes e convenios")
        print("0 - Voltar")
        opcao = input("Escolha: ").strip()

        if opcao == "1":
            join_1_1()
        elif opcao == "2":
            join_1_n()
        elif opcao == "3":
            join_n_m()
        elif opcao == "4":
            ficha_completa()
        elif opcao == "5":
            medicos_e_supervisores()
        elif opcao == "6":
            pacientes_sem_convenio()
        elif opcao == "7":
            view_pacientes_convenios()
        elif opcao == "0":
            break
        else:
            print("Opcao invalida!")
        pausar()
