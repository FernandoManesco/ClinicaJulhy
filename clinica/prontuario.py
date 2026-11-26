"""Prontuário de atendimento.

Cada prontuário tem uma Lista de medicamentos, uma Lista de
procedimentos, a sua Árvore de diagnóstico e uma Pilha com as
inclusões feitas (para desfazer a última).
"""

from estruturas import ListaEncadeada, Pilha
from clinica.diagnostico import ArvoreDiagnostico
from clinica.util import ErroClinica


class Procedimento:
    """Item da tabela de procedimentos da clínica."""

    def __init__(self, codigo, nome, preco):
        self.codigo = codigo
        self.nome = nome
        self.preco = preco


class ItemMedicamento:
    def __init__(self, sequencia, codigo, nome, quantidade, baixas):
        self.sequencia = sequencia    # ordem de inclusão no prontuário
        self.codigo = codigo
        self.nome = nome
        self.quantidade = quantidade
        self.baixas = baixas          # lista de Baixa (de quais lotes saiu)

    def valor(self):
        total = 0.0
        for baixa in self.baixas:
            total += baixa.valor()
        return total


class ItemProcedimento:
    def __init__(self, sequencia, codigo, nome, valor):
        self.sequencia = sequencia
        self.codigo = codigo
        self.nome = nome
        self._valor = valor

    def valor(self):
        return self._valor


class Prontuario:
    def __init__(self, numero, animal, tutor, cpf_tutor, veterinario,
                 consultorio, abertura, queixa, emergencia):
        self.numero = numero
        self.animal = animal
        self.tutor = tutor
        self.cpf_tutor = cpf_tutor
        self.veterinario = veterinario
        self.consultorio = consultorio
        self.abertura = abertura
        self.queixa = queixa
        self.emergencia = emergencia
        self.medicamentos = ListaEncadeada()
        self.procedimentos = ListaEncadeada()
        self.diagnostico = ArvoreDiagnostico()
        self.inclusoes = Pilha()      # última inclusão no topo
        self.proxima_sequencia = 1
        self.data_alta = None
        self.data_fechamento = None

    def teve_alta(self):
        return self.data_alta is not None

    def esta_fechado(self):
        return self.data_fechamento is not None

    def situacao(self):
        if self.esta_fechado():
            return "Fechado"
        if self.teve_alta():
            return "Alta - aguardando pagamento"
        return "Em atendimento"

    # ------------------------------------------------------------ valores
    def valor_medicamentos(self):
        total = 0.0
        for item in self.medicamentos:
            total += item.valor()
        return total

    def valor_procedimentos(self):
        total = 0.0
        for item in self.procedimentos:
            total += item.valor()
        return total

    def valor_total(self):
        return self.valor_medicamentos() + self.valor_procedimentos()

    # -------------------------------------------------------------- itens
    def _exigir_aberto(self):
        if self.esta_fechado():
            raise ErroClinica("Prontuário já fechado: não pode ser alterado.")

    def _nova_sequencia(self):
        sequencia = self.proxima_sequencia
        self.proxima_sequencia += 1
        return sequencia

    def incluir_medicamento(self, codigo, nome, quantidade, baixas):
        """O(1): insere no fim da lista e empilha a inclusão."""
        self._exigir_aberto()
        item = ItemMedicamento(self._nova_sequencia(), codigo, nome,
                               quantidade, baixas)
        self.medicamentos.inserir_fim(item)
        self.inclusoes.empilhar(item)
        return item

    def incluir_procedimento(self, procedimento):
        self._exigir_aberto()
        item = ItemProcedimento(self._nova_sequencia(), procedimento.codigo,
                                procedimento.nome, procedimento.preco)
        self.procedimentos.inserir_fim(item)
        self.inclusoes.empilhar(item)
        return item

    def retirar_item(self, sequencia):
        """Remove o item (medicamento ou procedimento) pela sequência. O(n)."""
        self._exigir_aberto()
        item = self.medicamentos.remover(lambda i: i.sequencia == sequencia)
        if item is None:
            item = self.procedimentos.remover(lambda i: i.sequencia == sequencia)
        if item is None:
            raise ErroClinica("Item não encontrado no prontuário.")
        return item

    def reconstruir_pilha(self):
        """Refaz a pilha de inclusões depois de recarregar do banco.

        As duas listas já estão em ordem de sequência; intercala as duas
        (como no "merge" de listas ordenadas) empilhando da menor para
        a maior sequência. O(m + p).
        """
        self.inclusoes.limpar()
        percurso_med = iter(self.medicamentos)
        percurso_proc = iter(self.procedimentos)
        medicamento = next(percurso_med, None)
        procedimento = next(percurso_proc, None)
        while medicamento is not None or procedimento is not None:
            if procedimento is None or (
                medicamento is not None
                and medicamento.sequencia < procedimento.sequencia
            ):
                self.inclusoes.empilhar(medicamento)
                medicamento = next(percurso_med, None)
            else:
                self.inclusoes.empilhar(procedimento)
                procedimento = next(percurso_proc, None)

    def desempilhar_ultima_inclusao(self):
        """Tira da pilha a inclusão mais recente que ainda está no prontuário.

        Itens removidos à mão continuam na pilha; eles são pulados aqui.
        """
        self._exigir_aberto()
        while not self.inclusoes.esta_vazia():
            item = self.inclusoes.desempilhar()
            ainda_existe = (
                self.medicamentos.contem(lambda i: i is item)
                or self.procedimentos.contem(lambda i: i is item)
            )
            if ainda_existe:
                return item
        raise ErroClinica("Não há inclusão para desfazer.")


class Prontuarios:
    """Prontuários abertos e fechados da clínica, em duas listas."""

    def __init__(self):
        self.abertos = ListaEncadeada()
        self.fechados = ListaEncadeada()
        self.proximo_numero = 1

    def abrir(self, animal, tutor, cpf_tutor, veterinario, consultorio,
              abertura, queixa, emergencia):
        prontuario = Prontuario(self.proximo_numero, animal, tutor, cpf_tutor,
                                veterinario, consultorio, abertura, queixa,
                                emergencia)
        self.proximo_numero += 1
        self.abertos.inserir_fim(prontuario)
        return prontuario

    def buscar_aberto(self, numero):
        return self.abertos.buscar(lambda p: p.numero == numero)

    def buscar(self, numero):
        prontuario = self.buscar_aberto(numero)
        if prontuario is None:
            prontuario = self.fechados.buscar(lambda p: p.numero == numero)
        return prontuario

    def exigir_aberto(self, numero):
        prontuario = self.buscar_aberto(numero)
        if prontuario is None:
            raise ErroClinica("Prontuário aberto nº %s não encontrado." % numero)
        return prontuario

    def arquivar(self, prontuario):
        """Passa o prontuário da lista de abertos para a de fechados."""
        self.abertos.remover_valor(prontuario)
        self.fechados.inserir_fim(prontuario)

    def animal_em_atendimento(self, cpf_tutor, animal):
        alvo = animal.lower()
        return self.abertos.contem(
            lambda p: p.cpf_tutor == cpf_tutor and p.animal.lower() == alvo
        )

    def tutor_em_atendimento(self, cpf_tutor):
        return self.abertos.contem(lambda p: p.cpf_tutor == cpf_tutor)
