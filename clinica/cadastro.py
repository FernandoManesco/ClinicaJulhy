"""Controle de tutores e animais.

COMBINAÇÃO: Lista de tutores, cada tutor contendo uma Lista de animais.
"""

from estruturas import ListaEncadeada
from clinica.util import ErroClinica, limpar_cpf, texto_obrigatorio


class Animal:
    def __init__(self, nome, especie, raca, idade):
        self.nome = nome
        self.especie = especie
        self.raca = raca
        self.idade = idade


class Tutor:
    def __init__(self, nome, cpf, telefone):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.animais = ListaEncadeada()  # lista dentro da lista, sem limite


class CadastroTutores:
    """Lista de tutores; os animais ficam na lista de cada tutor."""

    def __init__(self):
        self.tutores = ListaEncadeada()

    # ------------------------------------------------------------ tutores
    def cadastrar_tutor(self, nome, cpf, telefone):
        """O(n): percorre a lista para garantir CPF único."""
        nome = texto_obrigatorio(nome, "o nome do tutor")
        cpf = limpar_cpf(cpf)
        if self.buscar_tutor(cpf) is not None:
            raise ErroClinica("Já existe tutor com este CPF.")
        tutor = Tutor(nome, cpf, str(telefone).strip())
        self.tutores.inserir_fim(tutor)
        return tutor

    def buscar_tutor(self, cpf):
        """Busca pelo CPF. O(n) na lista de tutores."""
        cpf = limpar_cpf(cpf)
        return self.tutores.buscar(lambda tutor: tutor.cpf == cpf)

    def exigir_tutor(self, cpf):
        tutor = self.buscar_tutor(cpf)
        if tutor is None:
            raise ErroClinica("Tutor não encontrado para este CPF.")
        return tutor

    def remover_tutor(self, cpf):
        """Remove o tutor e, junto, a lista de animais dele. O(n)."""
        cpf = limpar_cpf(cpf)
        tutor = self.tutores.remover(lambda t: t.cpf == cpf)
        if tutor is None:
            raise ErroClinica("Tutor não encontrado para este CPF.")
        return tutor

    # ------------------------------------------------------------ animais
    def cadastrar_animal(self, cpf, nome, especie, raca, idade):
        """O(n + m): acha o tutor (n) e confere o nome na lista dele (m)."""
        tutor = self.exigir_tutor(cpf)
        nome = texto_obrigatorio(nome, "o nome do animal")
        especie = texto_obrigatorio(especie, "a espécie")
        try:
            idade = int(idade)
        except (TypeError, ValueError):
            raise ErroClinica("Idade deve ser um número inteiro (anos).")
        if idade < 0:
            raise ErroClinica("Idade não pode ser negativa.")
        if self._animal_do_tutor(tutor, nome) is not None:
            raise ErroClinica("Este tutor já tem um animal com esse nome.")
        animal = Animal(nome, especie, str(raca).strip(), idade)
        tutor.animais.inserir_fim(animal)
        return animal

    def buscar_animal(self, cpf, nome_animal):
        """Busca pelo CPF do tutor + nome do animal. O(n + m).

        Primeiro percorre a lista de tutores; depois, a lista de animais
        do tutor encontrado.
        """
        tutor = self.buscar_tutor(cpf)
        if tutor is None:
            return None
        return self._animal_do_tutor(tutor, nome_animal)

    def remover_animal(self, cpf, nome_animal):
        tutor = self.exigir_tutor(cpf)
        alvo = str(nome_animal).strip().lower()
        animal = tutor.animais.remover(lambda a: a.nome.lower() == alvo)
        if animal is None:
            raise ErroClinica("Animal não encontrado para este tutor.")
        return animal

    def _animal_do_tutor(self, tutor, nome_animal):
        alvo = str(nome_animal).strip().lower()
        return tutor.animais.buscar(lambda a: a.nome.lower() == alvo)

    def total_animais(self):
        total = 0
        for tutor in self.tutores:
            total += tutor.animais.tamanho()
        return total
