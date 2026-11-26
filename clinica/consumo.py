"""Controle do que foi consumido: quem (tutor e animal) usou o quê.

Os registros nascem no fechamento do prontuário, a partir das baixas
de estoque guardadas em cada medicamento do prontuário.
"""

from estruturas import ListaEncadeada


class RegistroConsumo:
    def __init__(self, data_hora, numero_prontuario, cpf_tutor, tutor, animal,
                 codigo, produto, numero_lote, quantidade, preco_compra,
                 preco_venda):
        self.data_hora = data_hora
        self.numero_prontuario = numero_prontuario
        self.cpf_tutor = cpf_tutor
        self.tutor = tutor
        self.animal = animal
        self.codigo = codigo
        self.produto = produto
        self.numero_lote = numero_lote
        self.quantidade = quantidade
        self.preco_compra = preco_compra
        self.preco_venda = preco_venda

    def valor(self):
        return self.quantidade * self.preco_venda

    def custo(self):
        return self.quantidade * self.preco_compra


class LinhaConferencia:
    """Compara, por prontuário, o valor pago em medicamentos com o consumo."""

    def __init__(self, pagamento, valor_consumido):
        self.pagamento = pagamento
        self.valor_consumido = valor_consumido

    def confere(self):
        return abs(self.pagamento.valor_medicamentos - self.valor_consumido) < 0.005


class ControleConsumo:
    def __init__(self):
        self.registros = ListaEncadeada()

    def registrar_prontuario(self, prontuario, data_hora):
        """Um registro por baixa de lote. O(m * b)."""
        for item in prontuario.medicamentos:
            for baixa in item.baixas:
                self.registros.inserir_fim(RegistroConsumo(
                    data_hora, prontuario.numero, prontuario.cpf_tutor,
                    prontuario.tutor, prontuario.animal, baixa.codigo,
                    baixa.produto, baixa.numero_lote, baixa.quantidade,
                    baixa.preco_compra, baixa.preco_venda,
                ))

    def do_tutor(self, cpf_tutor):
        return self.registros.filtrar(lambda r: r.cpf_tutor == cpf_tutor)

    def do_animal(self, cpf_tutor, animal):
        alvo = animal.lower()
        return self.registros.filtrar(
            lambda r: r.cpf_tutor == cpf_tutor and r.animal.lower() == alvo
        )

    def valor_do_prontuario(self, numero_prontuario):
        total = 0.0
        for registro in self.registros:
            if registro.numero_prontuario == numero_prontuario:
                total += registro.valor()
        return total

    def valor_total(self):
        total = 0.0
        for registro in self.registros:
            total += registro.valor()
        return total

    def custo_total(self):
        total = 0.0
        for registro in self.registros:
            total += registro.custo()
        return total

    def conferir(self, pagamentos):
        """Uma linha de conferência por pagamento registrado."""
        linhas = ListaEncadeada()
        for pagamento in pagamentos.registros:
            consumido = self.valor_do_prontuario(pagamento.numero_prontuario)
            linhas.inserir_fim(LinhaConferencia(pagamento, consumido))
        return linhas
