"""Nó simples, usado pela lista, pela fila e pela pilha."""


class No:
    """Guarda um valor e a referência para o próximo nó."""

    def __init__(self, valor, proximo=None):
        self.valor = valor
        self.proximo = proximo
