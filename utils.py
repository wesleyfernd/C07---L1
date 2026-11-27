# utils.py
# funcoes de apoio: ler dados do teclado com validacao e mostrar
# os resultados em formato de tabela no terminal

from datetime import datetime


def mostrar_tabela(colunas, linhas):
    if not linhas:
        print("\nNenhum registro encontrado.")
        return

    # passa tudo pra texto (datas, numeros, None...) pra conseguir medir
    linhas_texto = []
    for linha in linhas:
        nova = []
        for valor in linha:
            if valor is None:
                nova.append("-")
            else:
                texto = str(valor)
                # corta textos grandes (tipo observacoes) pra nao quebrar a tabela
                if len(texto) > 40:
                    texto = texto[:37] + "..."
                nova.append(texto)
        linhas_texto.append(nova)

    # descobre a largura de cada coluna (o maior valor ou o titulo)
    larguras = []
    for i, coluna in enumerate(colunas):
        maior = len(coluna)
        for linha in linhas_texto:
            if len(linha[i]) > maior:
                maior = len(linha[i])
        larguras.append(maior)

    separador = "+" + "+".join("-" * (l + 2) for l in larguras) + "+"

    print()
    print(separador)
    print("| " + " | ".join(colunas[i].ljust(larguras[i]) for i in range(len(colunas))) + " |")
    print(separador)
    for linha in linhas_texto:
        print("| " + " | ".join(linha[i].ljust(larguras[i]) for i in range(len(linha))) + " |")
    print(separador)
    print(len(linhas), "registro(s)")


def ler_texto(mensagem, obrigatorio=True):
    # se nao for obrigatorio e o usuario so apertar enter, devolve None
    while True:
        valor = input(mensagem).strip()
        if valor != "":
            return valor
        if not obrigatorio:
            return None
        print("Esse campo e obrigatorio!")


def ler_inteiro(mensagem, obrigatorio=True):
    while True:
        valor = input(mensagem).strip()
        if valor == "" and not obrigatorio:
            return None
        if valor.isdigit():
            return int(valor)
        print("Digite um numero inteiro valido.")


def ler_data(mensagem, obrigatorio=True):
    # o usuario digita no formato brasileiro (dd/mm/aaaa)
    # e a gente converte pro formato que o mysql entende (aaaa-mm-dd)
    while True:
        valor = input(mensagem).strip()
        if valor == "" and not obrigatorio:
            return None
        try:
            data = datetime.strptime(valor, "%d/%m/%Y")
            return data.strftime("%Y-%m-%d")
        except ValueError:
            print("Data invalida, use o formato dd/mm/aaaa.")


def ler_hora(mensagem, obrigatorio=True):
    # formato hh:mm (ex: 14:30)
    while True:
        valor = input(mensagem).strip()
        if valor == "" and not obrigatorio:
            return None
        try:
            hora = datetime.strptime(valor, "%H:%M")
            return hora.strftime("%H:%M:00")
        except ValueError:
            print("Horario invalido, use o formato hh:mm.")


def ler_opcao(mensagem, opcoes, obrigatorio=True):
    # usado pra campos que so aceitam alguns valores (ex: status da consulta)
    while True:
        valor = input(mensagem + " (" + "/".join(opcoes) + "): ").strip().lower()
        if valor == "" and not obrigatorio:
            return None
        if valor in opcoes:
            return valor
        print("Opcao invalida.")


def confirmar(mensagem):
    resposta = input(mensagem + " (s/n): ").strip().lower()
    return resposta == "s"


def pausar():
    input("\nAperte ENTER para continuar...")
