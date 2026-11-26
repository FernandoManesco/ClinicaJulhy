"""Controle de pagamento: PIX, cartão (à vista ou parcelado) ou dinheiro."""

from estruturas import ListaEncadeada
from clinica.util import ErroClinica, texto_obrigatorio

PIX = "PIX"
CARTAO = "Cartão"
DINHEIRO = "Dinheiro"
FORMAS = (PIX, CARTAO, DINHEIRO)
MAXIMO_PARCELAS = 12


class Pagamento:
    def __init__(self, numero, pagador, numero_prontuario, cpf_tutor, animal,
                 forma, parcelas, valor_medicamentos, valor_procedimentos,
                 valor_total, data_hora):
        self.numero = numero
        self.pagador = pagador
        self.numero_prontuario = numero_prontuario
        self.cpf_tutor = cpf_tutor
        self.animal = animal
        self.forma = forma
        self.parcelas = parcelas
        self.valor_medicamentos = valor_medicamentos
        self.valor_procedimentos = valor_procedimentos
        self.valor_total = valor_total
        self.data_hora = data_hora

    def valor_da_parcela(self):
        return self.valor_total / self.parcelas

    def descricao_forma(self):
        if self.forma == CARTAO:
            if self.parcelas == 1:
                return "Cartão à vista"
            return "Cartão em %dx" % self.parcelas
        return self.forma


class Pagamentos:
    def __init__(self):
        self.registros = ListaEncadeada()
        self.proximo_numero = 1

    def validar(self, pagador, forma, parcelas):
        """Confere os dados antes de qualquer efeito no sistema."""
        pagador = texto_obrigatorio(pagador, "o nome de quem pagou")
        if forma not in FORMAS:
            raise ErroClinica("Forma de pagamento inválida.")
        try:
            parcelas = int(parcelas)
        except (TypeError, ValueError):
            raise ErroClinica("Número de parcelas inválido.")
        if forma != CARTAO:
            parcelas = 1  # só o cartão parcela
        elif parcelas < 1 or parcelas > MAXIMO_PARCELAS:
            raise ErroClinica("Cartão: de 1 a %d parcelas." % MAXIMO_PARCELAS)
        return pagador, parcelas

    def registrar(self, pagador, prontuario, forma, parcelas, data_hora):
        """Guarda o pagamento de um prontuário. O(1) (insere no fim)."""
        pagador, parcelas = self.validar(pagador, forma, parcelas)
        pagamento = Pagamento(
            self.proximo_numero, pagador, prontuario.numero,
            prontuario.cpf_tutor, prontuario.animal, forma, parcelas,
            prontuario.valor_medicamentos(), prontuario.valor_procedimentos(),
            prontuario.valor_total(), data_hora,
        )
        self.proximo_numero += 1
        self.registros.inserir_fim(pagamento)
        return pagamento

    def do_prontuario(self, numero_prontuario):
        return self.registros.buscar(
            lambda p: p.numero_prontuario == numero_prontuario
        )

    def total_recebido(self):
        total = 0.0
        for pagamento in self.registros:
            total += pagamento.valor_total
        return total

    def total_por_forma(self, forma):
        total = 0.0
        for pagamento in self.registros:
            if pagamento.forma == forma:
                total += pagamento.valor_total
        return total
