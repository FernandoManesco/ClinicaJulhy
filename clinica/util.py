"""Erro de regra de negócio e pequenas funções de formatação."""


class ErroClinica(Exception):
    """Uma regra da clínica foi violada (a interface mostra a mensagem)."""


def limpar_cpf(cpf):
    """Deixa só os dígitos do CPF e confere se são 11."""
    digitos = ""
    for caractere in str(cpf):
        if caractere.isdigit():
            digitos += caractere
    if len(digitos) != 11:
        raise ErroClinica("CPF deve ter 11 dígitos.")
    return digitos


def formatar_cpf(cpf):
    return "%s.%s.%s-%s" % (cpf[0:3], cpf[3:6], cpf[6:9], cpf[9:11])


def moeda(valor):
    """1234.5 -> 'R$ 1.234,50'"""
    texto = "%.2f" % valor
    inteiro, centavos = texto.split(".")
    negativo = inteiro.startswith("-")
    if negativo:
        inteiro = inteiro[1:]
    agrupado = ""
    while len(inteiro) > 3:
        agrupado = "." + inteiro[-3:] + agrupado
        inteiro = inteiro[:-3]
    return "%sR$ %s%s,%s" % ("-" if negativo else "", inteiro, agrupado, centavos)


def data_br(data):
    return "" if data is None else data.strftime("%d/%m/%Y")


def data_hora_br(data_hora):
    return "" if data_hora is None else data_hora.strftime("%d/%m/%Y %H:%M")


def texto_obrigatorio(valor, nome_do_campo):
    texto = str(valor).strip()
    if not texto:
        raise ErroClinica("Informe %s." % nome_do_campo)
    return texto
