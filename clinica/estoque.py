"""Controle de estoque de medicamentos, vacinas e materiais.

COMBINAÇÃO: Lista de produtos, cada produto contendo uma Fila de lotes.
A saída consome sempre o lote mais antigo (a frente da fila).
"""

from estruturas import Fila, ListaEncadeada
from clinica.util import ErroClinica, texto_obrigatorio

TIPOS = ("Medicamento", "Vacina", "Material")

ENTRADA = "ENTRADA"
BAIXA = "BAIXA"
ESTORNO = "ESTORNO"
AJUSTE = "AJUSTE"
PERDA = "PERDA"


class Lote:
    def __init__(self, numero, fornecedor, preco_compra, preco_venda,
                 data_compra, validade, quantidade):
        self.numero = numero
        self.fornecedor = fornecedor
        self.preco_compra = preco_compra
        self.preco_venda = preco_venda
        self.data_compra = data_compra
        self.validade = validade      # None = produto sem validade
        self.quantidade = quantidade

    def esta_vencido(self, hoje):
        return self.validade is not None and self.validade < hoje


class Produto:
    def __init__(self, codigo, nome, tipo, minimo):
        self.codigo = codigo
        self.nome = nome
        self.tipo = tipo
        self.minimo = minimo
        self.lotes = Fila()  # fila dentro da lista: o mais antigo na frente

    def quantidade_total(self):
        """Soma das quantidades de todos os lotes. O(l), l = lotes."""
        total = 0
        for lote in self.lotes:
            total += lote.quantidade
        return total

    def abaixo_do_minimo(self):
        return self.quantidade_total() < self.minimo

    def preco_venda_atual(self):
        """Preço do lote que será consumido primeiro."""
        lote = self.lotes.frente()
        return 0.0 if lote is None else lote.preco_venda


class Baixa:
    """Quanto saiu de qual lote (guarda os dados do lote para o estorno)."""

    def __init__(self, codigo, produto, numero_lote, fornecedor, preco_compra,
                 preco_venda, data_compra, validade, quantidade):
        self.codigo = codigo
        self.produto = produto
        self.numero_lote = numero_lote
        self.fornecedor = fornecedor
        self.preco_compra = preco_compra
        self.preco_venda = preco_venda
        self.data_compra = data_compra
        self.validade = validade
        self.quantidade = quantidade

    def valor(self):
        return self.quantidade * self.preco_venda


class Movimento:
    """Linha do histórico do estoque (entrada, baixa, ajuste, perda...)."""

    def __init__(self, data_hora, tipo, codigo, produto, numero_lote,
                 quantidade, valor, observacao):
        self.data_hora = data_hora
        self.tipo = tipo
        self.codigo = codigo
        self.produto = produto
        self.numero_lote = numero_lote
        self.quantidade = quantidade
        self.valor = valor
        self.observacao = observacao


class Estoque:
    def __init__(self):
        self.produtos = ListaEncadeada()
        self.movimentos = ListaEncadeada()
        self.proximo_lote = 1

    # ----------------------------------------------------------- produtos
    def cadastrar_produto(self, codigo, nome, tipo, minimo):
        codigo = texto_obrigatorio(codigo, "o código do produto").upper()
        nome = texto_obrigatorio(nome, "o nome do produto")
        if tipo not in TIPOS:
            raise ErroClinica("Tipo de produto inválido.")
        minimo = self._inteiro(minimo, "Estoque mínimo")
        if self.buscar_produto(codigo) is not None:
            raise ErroClinica("Já existe produto com este código.")
        produto = Produto(codigo, nome, tipo, minimo)
        self.produtos.inserir_fim(produto)
        return produto

    def buscar_produto(self, codigo):
        """O(p), p = quantidade de produtos."""
        alvo = str(codigo).strip().upper()
        return self.produtos.buscar(lambda produto: produto.codigo == alvo)

    def exigir_produto(self, codigo):
        produto = self.buscar_produto(codigo)
        if produto is None:
            raise ErroClinica("Produto não encontrado: %s" % codigo)
        return produto

    # -------------------------------------------------------------- lotes
    def entrada_lote(self, codigo, fornecedor, preco_compra, preco_venda,
                     data_compra, validade, quantidade, agora):
        """Compra de um lote: entra no fim da fila do produto. O(p)."""
        produto = self.exigir_produto(codigo)
        fornecedor = texto_obrigatorio(fornecedor, "o fornecedor")
        preco_compra = self._preco(preco_compra, "Preço de compra")
        preco_venda = self._preco(preco_venda, "Preço de venda")
        quantidade = self._inteiro(quantidade, "Quantidade")
        if quantidade == 0:
            raise ErroClinica("Quantidade do lote deve ser maior que zero.")
        if validade is not None and validade < data_compra:
            raise ErroClinica("Validade anterior à data da compra.")
        ultimo = None
        for lote in produto.lotes:
            ultimo = lote
        if ultimo is not None and data_compra < ultimo.data_compra:
            raise ErroClinica(
                "Data da compra anterior à do último lote: a fila de lotes "
                "segue a ordem das compras."
            )
        lote = Lote(self.proximo_lote, fornecedor, preco_compra, preco_venda,
                    data_compra, validade, quantidade)
        self.proximo_lote += 1
        produto.lotes.enfileirar(lote)
        self._registrar(agora, ENTRADA, produto, lote.numero, quantidade,
                        quantidade * preco_compra, "Compra de " + fornecedor)
        return lote

    def descartar_vencidos(self, agora):
        """Retira os lotes vencidos e registra cada um como PERDA.

        Para cada produto a fila dá uma volta completa: cada lote sai
        da frente e, se ainda vale, volta para o fim. Ao final, os
        lotes bons estão na mesma ordem. O(total de lotes).
        """
        hoje = agora.date()
        perdas = ListaEncadeada()
        for produto in self.produtos:
            for _ in range(produto.lotes.tamanho()):
                lote = produto.lotes.desenfileirar()
                if lote.esta_vencido(hoje):
                    movimento = self._registrar(
                        agora, PERDA, produto, lote.numero, lote.quantidade,
                        lote.quantidade * lote.preco_compra,
                        "Lote vencido em " + lote.validade.strftime("%d/%m/%Y"),
                    )
                    perdas.inserir_fim(movimento)
                else:
                    produto.lotes.enfileirar(lote)
        return perdas

    def baixar(self, codigo, quantidade, agora, observacao=""):
        """Saída de estoque pelo lote mais antigo (FIFO).

        Percorre a LISTA até o produto e consome a FILA de lotes a
        partir da frente. Devolve a lista de baixas (uma por lote
        tocado). O(p + l).
        """
        produto = self.exigir_produto(codigo)
        quantidade = self._inteiro(quantidade, "Quantidade")
        if quantidade == 0:
            raise ErroClinica("Quantidade deve ser maior que zero.")
        self.descartar_vencidos(agora)  # vencido nunca é aplicado
        disponivel = produto.quantidade_total()
        if quantidade > disponivel:
            raise ErroClinica(
                "Estoque insuficiente de %s: pedido %d, disponível %d."
                % (produto.nome, quantidade, disponivel)
            )
        baixas = ListaEncadeada()
        restante = quantidade
        while restante > 0:
            lote = produto.lotes.frente()
            usar = lote.quantidade if lote.quantidade < restante else restante
            lote.quantidade -= usar
            restante -= usar
            baixas.inserir_fim(Baixa(
                produto.codigo, produto.nome, lote.numero, lote.fornecedor,
                lote.preco_compra, lote.preco_venda, lote.data_compra,
                lote.validade, usar,
            ))
            self._registrar(agora, BAIXA, produto, lote.numero, usar,
                            usar * lote.preco_venda, observacao)
            if lote.quantidade == 0:
                produto.lotes.desenfileirar()  # lote esgotado sai da fila
        return baixas

    def estornar(self, baixas, agora, observacao=""):
        """Devolve ao estoque o que tinha sido baixado (item removido).

        Se o lote ainda está na fila, a quantidade volta para ele.
        Se o lote tinha se esgotado, ele é recriado e recolocado na
        FRENTE da fila (era o mais antigo). As baixas são devolvidas da
        mais nova para a mais antiga para manter a ordem dos lotes.
        """
        invertidas = ListaEncadeada()
        for baixa in baixas:
            invertidas.inserir_inicio(baixa)
        for baixa in invertidas:
            produto = self.exigir_produto(baixa.codigo)
            lote = self._buscar_lote(produto, baixa.numero_lote)
            if lote is not None:
                lote.quantidade += baixa.quantidade
            else:
                lote = Lote(baixa.numero_lote, baixa.fornecedor,
                            baixa.preco_compra, baixa.preco_venda,
                            baixa.data_compra, baixa.validade, baixa.quantidade)
                produto.lotes.recolocar_na_frente(lote)
            self._registrar(agora, ESTORNO, produto, baixa.numero_lote,
                            baixa.quantidade, baixa.valor(), observacao)

    def ajustar_quantidade(self, codigo, numero_lote, nova_quantidade,
                           agora, motivo=""):
        """Ajuste de inventário: define a quantidade real de um lote."""
        produto = self.exigir_produto(codigo)
        nova_quantidade = self._inteiro(nova_quantidade, "Quantidade")
        lote = self._buscar_lote(produto, numero_lote)
        if lote is None:
            raise ErroClinica("Lote não encontrado neste produto.")
        diferenca = nova_quantidade - lote.quantidade
        lote.quantidade = nova_quantidade
        if nova_quantidade == 0:
            # retira o lote zerado dando uma volta na fila
            for _ in range(produto.lotes.tamanho()):
                atual = produto.lotes.desenfileirar()
                if atual is not lote:
                    produto.lotes.enfileirar(atual)
        self._registrar(agora, AJUSTE, produto, lote.numero, diferenca,
                        diferenca * lote.preco_compra,
                        motivo or "Ajuste de inventário")
        return lote

    # ---------------------------------------------------------- consultas
    def alertas(self):
        """Produtos com quantidade total abaixo do mínimo. O(p * l)."""
        return self.produtos.filtrar(lambda produto: produto.abaixo_do_minimo())

    def perdas(self):
        return self.movimentos.filtrar(lambda m: m.tipo == PERDA)

    def valor_das_perdas(self):
        total = 0.0
        for movimento in self.perdas():
            total += movimento.valor
        return total

    # ------------------------------------------------------------ internos
    def _buscar_lote(self, produto, numero_lote):
        for lote in produto.lotes:
            if lote.numero == numero_lote:
                return lote
        return None

    def _registrar(self, agora, tipo, produto, numero_lote, quantidade,
                   valor, observacao):
        movimento = Movimento(agora, tipo, produto.codigo, produto.nome,
                              numero_lote, quantidade, valor, observacao)
        self.movimentos.inserir_fim(movimento)
        return movimento

    def _inteiro(self, valor, nome):
        try:
            numero = int(valor)
        except (TypeError, ValueError):
            raise ErroClinica("%s deve ser um número inteiro." % nome)
        if numero < 0:
            raise ErroClinica("%s não pode ser negativo." % nome)
        return numero

    def _preco(self, valor, nome):
        try:
            numero = float(str(valor).replace(",", "."))
        except (TypeError, ValueError):
            raise ErroClinica("%s inválido." % nome)
        if numero < 0:
            raise ErroClinica("%s não pode ser negativo." % nome)
        return numero
