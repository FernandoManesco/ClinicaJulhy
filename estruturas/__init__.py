"""Estruturas de dados genéricas, implementadas com nós próprios.

Nenhuma classe deste pacote conhece a clínica: elas guardam "valores"
quaisquer. As regras de negócio ficam no pacote ``clinica``.
"""

from estruturas.no import No
from estruturas.lista import ListaEncadeada
from estruturas.fila import Fila
from estruturas.pilha import Pilha
from estruturas.arvore import NoArvore, Arvore

__all__ = ["No", "ListaEncadeada", "Fila", "Pilha", "NoArvore", "Arvore"]
