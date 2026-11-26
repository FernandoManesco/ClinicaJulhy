"""Testes das estruturas genéricas. Rodar: python -m unittest discover -s testes"""

import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from estruturas import Arvore, Fila, ListaEncadeada, Pilha


def valores(estrutura):
    """Monta um texto com os valores, só para comparar nos testes."""
    return ",".join(str(v) for v in estrutura)


class TesteLista(unittest.TestCase):
    def test_insercao_e_ordem(self):
        lista = ListaEncadeada()
        self.assertTrue(lista.esta_vazia())
        lista.inserir_fim(2)
        lista.inserir_fim(3)
        lista.inserir_inicio(1)
        self.assertEqual(valores(lista), "1,2,3")
        self.assertEqual(lista.tamanho(), 3)
        self.assertEqual(lista.primeiro(), 1)
        self.assertEqual(lista.ultimo(), 3)
        self.assertEqual(lista.obter(1), 2)

    def test_busca(self):
        lista = ListaEncadeada()
        for n in (10, 20, 30):
            lista.inserir_fim(n)
        self.assertEqual(lista.buscar(lambda v: v > 15), 20)
        self.assertIsNone(lista.buscar(lambda v: v > 99))
        self.assertEqual(valores(lista.filtrar(lambda v: v != 20)), "10,30")

    def test_remocao_inicio_meio_fim(self):
        lista = ListaEncadeada()
        for n in (1, 2, 3, 4):
            lista.inserir_fim(n)
        self.assertEqual(lista.remover(lambda v: v == 1), 1)
        self.assertEqual(lista.remover(lambda v: v == 3), 3)
        self.assertEqual(lista.remover(lambda v: v == 4), 4)
        self.assertIsNone(lista.remover(lambda v: v == 99))
        self.assertEqual(valores(lista), "2")
        lista.inserir_fim(5)  # o ponteiro de fim continua correto
        self.assertEqual(valores(lista), "2,5")
        self.assertEqual(lista.ultimo(), 5)

    def test_indice_invalido(self):
        with self.assertRaises(IndexError):
            ListaEncadeada().obter(0)


class TesteFila(unittest.TestCase):
    def test_fifo(self):
        fila = Fila()
        for letra in "abc":
            fila.enfileirar(letra)
        self.assertEqual(fila.frente(), "a")
        self.assertEqual(fila.desenfileirar(), "a")
        self.assertEqual(fila.desenfileirar(), "b")
        fila.enfileirar("d")
        self.assertEqual(valores(fila), "c,d")
        self.assertEqual(fila.tamanho(), 2)

    def test_fila_vazia(self):
        fila = Fila()
        self.assertIsNone(fila.frente())
        with self.assertRaises(IndexError):
            fila.desenfileirar()

    def test_girar_volta_ao_inicio(self):
        fila = Fila()
        for n in (1, 2, 3):
            fila.enfileirar(n)
        fila.girar()
        self.assertEqual(valores(fila), "2,3,1")
        fila.girar()
        fila.girar()
        self.assertEqual(valores(fila), "1,2,3")

    def test_recolocar_na_frente(self):
        fila = Fila()
        fila.recolocar_na_frente(9)
        self.assertEqual(valores(fila), "9")
        fila.enfileirar(10)
        fila.recolocar_na_frente(8)
        self.assertEqual(valores(fila), "8,9,10")
        fila.enfileirar(11)  # o fim continua correto
        self.assertEqual(valores(fila), "8,9,10,11")


class TestePilha(unittest.TestCase):
    def test_lifo(self):
        pilha = Pilha()
        for n in (1, 2, 3):
            pilha.empilhar(n)
        self.assertEqual(pilha.topo(), 3)
        self.assertEqual(pilha.desempilhar(), 3)
        self.assertEqual(valores(pilha), "2,1")
        self.assertEqual(pilha.tamanho(), 2)

    def test_pilha_vazia(self):
        with self.assertRaises(IndexError):
            Pilha().desempilhar()


class TesteArvore(unittest.TestCase):
    def montar(self):
        arvore = Arvore("Animal")
        digestorio = arvore.raiz.adicionar_filho("Digestório")
        digestorio.adicionar_filho("Estômago")
        digestorio.adicionar_filho("Intestino")
        pele = arvore.raiz.adicionar_filho("Pele")
        pele.adicionar_filho("Pelos")
        arvore.raiz.adicionar_filho("Olhos")  # nó com zero filhos
        return arvore

    def test_pre_ordem_com_niveis(self):
        visita = self.montar().pre_ordem()
        texto = ",".join("%d:%s" % (nivel, no.valor) for nivel, no in visita)
        self.assertEqual(
            texto,
            "0:Animal,1:Digestório,2:Estômago,2:Intestino,1:Pele,2:Pelos,1:Olhos",
        )

    def test_n_filhos_busca_e_altura(self):
        arvore = self.montar()
        self.assertEqual(arvore.raiz.filhos.tamanho(), 3)
        self.assertEqual(arvore.tamanho(), 7)
        self.assertEqual(arvore.altura(), 2)
        no = arvore.buscar(lambda v: v == "Pelos")
        self.assertTrue(no.eh_folha())
        self.assertEqual(no.pai.valor, "Pele")
        self.assertIsNone(arvore.buscar(lambda v: v == "Asas"))


if __name__ == "__main__":
    unittest.main()
