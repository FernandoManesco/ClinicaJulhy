"""Controle de atendimento: sala de espera e consultórios.

COMBINAÇÃO: Fila + Fila. Uma fila para emergências e outra para os
casos normais; a chamada olha primeiro a de emergência.
"""

from estruturas import Fila, ListaEncadeada
from clinica.util import ErroClinica


class FichaEspera:
    def __init__(self, animal, tutor, cpf_tutor, chegada, queixa, emergencia):
        self.animal = animal          # nome do animal
        self.tutor = tutor            # nome do tutor
        self.cpf_tutor = cpf_tutor
        self.chegada = chegada        # data e hora
        self.queixa = queixa
        self.emergencia = emergencia  # True / False


class SalaDeEspera:
    """Duas filas trabalhando juntas na mesma operação de chamada."""

    def __init__(self):
        self.emergencias = Fila()
        self.normais = Fila()

    def registrar_chegada(self, ficha):
        """Entra no fim da fila correspondente. O(1)."""
        if ficha.emergencia:
            self.emergencias.enfileirar(ficha)
        else:
            self.normais.enfileirar(ficha)

    def proximo(self):
        """Indica quem será o próximo, sem retirar da espera. O(1)."""
        if not self.emergencias.esta_vazia():
            return self.emergencias.frente()
        return self.normais.frente()

    def chamar_proximo(self):
        """Retira o próximo: emergência primeiro; se vazia, a normal. O(1).

        Dentro de cada fila vale a ordem de chegada (FIFO).
        """
        if not self.emergencias.esta_vazia():
            return self.emergencias.desenfileirar()
        if not self.normais.esta_vazia():
            return self.normais.desenfileirar()
        raise ErroClinica("Não há animais na espera.")

    def esta_vazia(self):
        return self.emergencias.esta_vazia() and self.normais.esta_vazia()

    def tamanho(self):
        return self.emergencias.tamanho() + self.normais.tamanho()

    def esta_esperando(self, cpf_tutor, animal):
        """O(n): espia as duas filas sem retirar ninguém."""
        alvo = animal.lower()
        for fila in (self.emergencias, self.normais):
            for ficha in fila:
                if ficha.cpf_tutor == cpf_tutor and ficha.animal.lower() == alvo:
                    return True
        return False

    def tutor_esta_esperando(self, cpf_tutor):
        for fila in (self.emergencias, self.normais):
            for ficha in fila:
                if ficha.cpf_tutor == cpf_tutor:
                    return True
        return False


class Consultorio:
    def __init__(self, numero, veterinario):
        self.numero = numero
        self.veterinario = veterinario
        self.prontuario = None  # número do prontuário em atendimento

    def esta_livre(self):
        return self.prontuario is None


class Consultorios:
    """Quantidade limitada de consultórios, em uma lista."""

    def __init__(self):
        self.salas = ListaEncadeada()

    def adicionar(self, numero, veterinario):
        self.salas.inserir_fim(Consultorio(numero, veterinario))

    def primeiro_livre(self):
        """O(c), c = número de consultórios."""
        return self.salas.buscar(lambda sala: sala.esta_livre())

    def do_prontuario(self, numero_prontuario):
        return self.salas.buscar(lambda sala: sala.prontuario == numero_prontuario)

    def liberar(self, numero_prontuario):
        sala = self.do_prontuario(numero_prontuario)
        if sala is not None:
            sala.prontuario = None
        return sala

    def livres(self):
        return self.salas.filtrar(lambda sala: sala.esta_livre()).tamanho()
