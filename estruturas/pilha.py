"""Pilha (LIFO): o último que entra é o primeiro que sai."""

from estruturas.no import No


class Pilha:
    """Pilha encadeada genérica. ``empilhar`` e ``desempilhar`` são O(1)."""

    def __init__(self):
        self._topo = None
        self._tamanho = 0

    def esta_vazia(self):
        return self._topo is None

    def tamanho(self):
        return self._tamanho

    def __len__(self):
        return self._tamanho

    def __iter__(self):
        """Percorre do topo para a base, sem desempilhar. O(n)."""
        atual = self._topo
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def empilhar(self, valor):
        """Coloca no topo. O(1)."""
        self._topo = No(valor, self._topo)
        self._tamanho += 1

    def desempilhar(self):
        """Retira e devolve o topo. O(1)."""
        if self._topo is None:
            raise IndexError("Pilha vazia")
        no = self._topo
        self._topo = no.proximo
        self._tamanho -= 1
        return no.valor

    def topo(self):
        """Espia o topo, sem retirar. O(1)."""
        return None if self._topo is None else self._topo.valor

    def limpar(self):
        self._topo = None
        self._tamanho = 0
