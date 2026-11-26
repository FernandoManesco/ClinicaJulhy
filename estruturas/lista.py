"""Lista simplesmente encadeada, com ponteiro para o início e para o fim."""

from estruturas.no import No


class ListaEncadeada:
    """Lista encadeada genérica.

    Complexidades (n = quantidade de elementos):
      - inserir_fim / inserir_inicio ... O(1)  (há ponteiro para o fim)
      - buscar / remover / obter ........ O(n)  (percurso sequencial)
      - tamanho / esta_vazia ............ O(1)  (contador mantido)
    """

    def __init__(self):
        self._inicio = None
        self._fim = None
        self._tamanho = 0

    # ---------------------------------------------------------- consultas
    def esta_vazia(self):
        return self._inicio is None

    def tamanho(self):
        return self._tamanho

    def __len__(self):
        return self._tamanho

    def __iter__(self):
        """Percorre do início ao fim, entregando os valores. O(n)."""
        atual = self._inicio
        while atual is not None:
            yield atual.valor
            atual = atual.proximo

    def primeiro(self):
        return None if self._inicio is None else self._inicio.valor

    def ultimo(self):
        return None if self._fim is None else self._fim.valor

    def obter(self, indice):
        """Valor na posição ``indice`` (0 = primeiro). O(n)."""
        if indice < 0 or indice >= self._tamanho:
            raise IndexError("Índice fora da lista")
        atual = self._inicio
        for _ in range(indice):
            atual = atual.proximo
        return atual.valor

    def buscar(self, criterio):
        """Primeiro valor para o qual ``criterio(valor)`` é verdadeiro. O(n)."""
        atual = self._inicio
        while atual is not None:
            if criterio(atual.valor):
                return atual.valor
            atual = atual.proximo
        return None

    def contem(self, criterio):
        return self.buscar(criterio) is not None

    def filtrar(self, criterio):
        """Nova lista só com os valores aprovados pelo critério. O(n)."""
        resultado = ListaEncadeada()
        for valor in self:
            if criterio(valor):
                resultado.inserir_fim(valor)
        return resultado

    # ---------------------------------------------------------- alterações
    def inserir_fim(self, valor):
        """Acrescenta no fim. O(1)."""
        novo = No(valor)
        if self._inicio is None:
            self._inicio = novo
        else:
            self._fim.proximo = novo
        self._fim = novo
        self._tamanho += 1

    def inserir_inicio(self, valor):
        """Acrescenta no início. O(1)."""
        novo = No(valor, self._inicio)
        self._inicio = novo
        if self._fim is None:
            self._fim = novo
        self._tamanho += 1

    def remover(self, criterio):
        """Remove e devolve o primeiro valor aprovado pelo critério. O(n).

        Devolve ``None`` quando nada foi encontrado.
        """
        anterior = None
        atual = self._inicio
        while atual is not None:
            if criterio(atual.valor):
                if anterior is None:
                    self._inicio = atual.proximo
                else:
                    anterior.proximo = atual.proximo
                if atual is self._fim:
                    self._fim = anterior
                self._tamanho -= 1
                return atual.valor
            anterior = atual
            atual = atual.proximo
        return None

    def remover_valor(self, valor):
        """Remove o próprio objeto ``valor`` (comparação por identidade)."""
        return self.remover(lambda v: v is valor) is not None

    def limpar(self):
        self._inicio = None
        self._fim = None
        self._tamanho = 0
