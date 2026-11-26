"""Fila (FIFO): o primeiro que entra é o primeiro que sai."""

from estruturas.no import No


class Fila:
    """Fila encadeada genérica.

    Entra pelo fim, sai pela frente. Com os dois ponteiros,
    ``enfileirar`` e ``desenfileirar`` custam O(1).
    """

    def __init__(self):
        self._frente = None
        self._fim = None
        self._tamanho = 0

    def esta_vazia(self):
        return self._frente is None

    def tamanho(self):
        return self._tamanho

    def __len__(self):
        return self._tamanho

    def __iter__(self):
        """Percorre da frente para o fim sem retirar ninguém. O(n)."""
        atual = self._frente
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def enfileirar(self, valor):
        """Coloca no fim da fila. O(1)."""
        novo = No(valor)
        if self._frente is None:
            self._frente = novo
        else:
            self._fim.proximo = novo
        self._fim = novo
        self._tamanho += 1

    def desenfileirar(self):
        """Retira e devolve quem está na frente. O(1)."""
        if self._frente is None:
            raise IndexError("Fila vazia")
        no = self._frente
        self._frente = no.proximo
        if self._frente is None:
            self._fim = None
        self._tamanho -= 1
        return no.valor

    def frente(self):
        """Espia quem está na frente, sem retirar. O(1)."""
        return None if self._frente is None else self._frente.valor

    def girar(self):
        """Tira da frente e recoloca no fim (uma "volta" de um elemento). O(1).

        Girar a fila ``tamanho()`` vezes devolve todos à posição original;
        é assim que a fila é inspecionada ou filtrada sem virar outra
        estrutura.
        """
        if self._tamanho > 1:
            self.enfileirar(self.desenfileirar())

    def recolocar_na_frente(self, valor):
        """Devolve um elemento para a frente usando só operações de fila. O(n).

        Enfileira no fim e gira os demais ``n - 1`` elementos.
        """
        self.enfileirar(valor)
        for _ in range(self._tamanho - 1):
            self.girar()

    def limpar(self):
        self._frente = None
        self._fim = None
        self._tamanho = 0
