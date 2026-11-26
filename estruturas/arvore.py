"""Árvore N-ária (cada nó tem de zero a N filhos).

Não é binária nem de busca: os filhos de cada nó ficam em uma
``ListaEncadeada`` própria, na ordem em que foram adicionados.
"""

from estruturas.lista import ListaEncadeada


class NoArvore:
    """Nó da árvore: um valor, o pai e a lista de filhos."""

    def __init__(self, valor):
        self.valor = valor
        self.pai = None
        self.filhos = ListaEncadeada()

    def adicionar_filho(self, valor):
        """Cria um nó filho com ``valor`` e o devolve. O(1)."""
        filho = NoArvore(valor)
        filho.pai = self
        self.filhos.inserir_fim(filho)
        return filho

    def eh_folha(self):
        return self.filhos.esta_vazia()


class Arvore:
    """Árvore N-ária genérica, com percurso em profundidade (pré-ordem)."""

    def __init__(self, valor_raiz):
        self.raiz = NoArvore(valor_raiz)

    def pre_ordem(self):
        """Lista de pares (nível, nó) em pré-ordem. O(n).

        Pré-ordem: visita o nó e, em seguida, cada subárvore filha,
        da esquerda para a direita. O nível (0 = raiz) serve para a
        exibição indentada.
        """
        visitados = ListaEncadeada()
        self._visitar(self.raiz, 0, visitados)
        return visitados

    def _visitar(self, no, nivel, visitados):
        visitados.inserir_fim((nivel, no))
        for filho in no.filhos:
            self._visitar(filho, nivel + 1, visitados)

    def buscar(self, criterio):
        """Primeiro nó (em pré-ordem) cujo valor atende ao critério. O(n)."""
        return self._buscar(self.raiz, criterio)

    def _buscar(self, no, criterio):
        if criterio(no.valor):
            return no
        for filho in no.filhos:
            achado = self._buscar(filho, criterio)
            if achado is not None:
                return achado
        return None

    def tamanho(self):
        """Quantidade de nós. O(n)."""
        return self.pre_ordem().tamanho()

    def altura(self):
        """Quantidade de níveis abaixo da raiz. O(n)."""
        return self._altura(self.raiz)

    def _altura(self, no):
        maior = -1
        for filho in no.filhos:
            altura_filho = self._altura(filho)
            if altura_filho > maior:
                maior = altura_filho
        return maior + 1
