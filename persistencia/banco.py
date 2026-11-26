"""Banco de dados local (SQLite) da Clínica Julhy.

O banco só GUARDA e DEVOLVE os dados. Toda a lógica (ordem da espera,
lote mais antigo, buscas...) roda nas estruturas próprias em memória.
Por isso:

  - ``salvar`` percorre as estruturas na ordem delas e regrava tudo;
  - ``carregar`` lê as linhas na ordem em que foram gravadas (coluna
    ``ordem``, numeração automática) e reinsere nas estruturas.

Nenhuma consulta filtra, soma ou decide nada pelo sistema.
"""

import os
import sqlite3
from datetime import date, datetime

from estruturas import ListaEncadeada
from clinica.atendimento import FichaEspera
from clinica.cadastro import Animal, Tutor
from clinica.consumo import RegistroConsumo
from clinica.diagnostico import ALTERADO
from clinica.estoque import Baixa, Lote, Movimento, Produto
from clinica.pagamento import Pagamento
from clinica.prontuario import ItemMedicamento, ItemProcedimento, Prontuario

ESQUEMA = """
CREATE TABLE IF NOT EXISTS contadores (nome TEXT PRIMARY KEY, valor INTEGER);
CREATE TABLE IF NOT EXISTS tutores (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, nome TEXT, cpf TEXT, telefone TEXT);
CREATE TABLE IF NOT EXISTS animais (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, cpf_tutor TEXT, nome TEXT,
    especie TEXT, raca TEXT, idade INTEGER);
CREATE TABLE IF NOT EXISTS espera (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, emergencia INTEGER, animal TEXT,
    tutor TEXT, cpf_tutor TEXT, chegada TEXT, queixa TEXT);
CREATE TABLE IF NOT EXISTS consultorios (numero INTEGER PRIMARY KEY, prontuario INTEGER);
CREATE TABLE IF NOT EXISTS produtos (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT, nome TEXT, tipo TEXT,
    minimo INTEGER);
CREATE TABLE IF NOT EXISTS lotes (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, codigo TEXT, numero INTEGER,
    fornecedor TEXT, preco_compra REAL, preco_venda REAL, data_compra TEXT,
    validade TEXT, quantidade INTEGER);
CREATE TABLE IF NOT EXISTS movimentos (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, data_hora TEXT, tipo TEXT,
    codigo TEXT, produto TEXT, numero_lote INTEGER, quantidade INTEGER,
    valor REAL, observacao TEXT);
CREATE TABLE IF NOT EXISTS prontuarios (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, numero INTEGER, animal TEXT,
    tutor TEXT, cpf_tutor TEXT, veterinario TEXT, consultorio INTEGER,
    abertura TEXT, queixa TEXT, emergencia INTEGER, data_alta TEXT,
    data_fechamento TEXT, proxima_sequencia INTEGER);
CREATE TABLE IF NOT EXISTS prontuario_itens (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, numero INTEGER, sequencia INTEGER,
    tipo TEXT, codigo TEXT, nome TEXT, quantidade INTEGER, valor REAL);
CREATE TABLE IF NOT EXISTS prontuario_baixas (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, numero INTEGER, sequencia INTEGER,
    codigo TEXT, produto TEXT, numero_lote INTEGER, fornecedor TEXT,
    preco_compra REAL, preco_venda REAL, data_compra TEXT, validade TEXT,
    quantidade INTEGER);
CREATE TABLE IF NOT EXISTS prontuario_alterados (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, numero INTEGER, nome TEXT);
CREATE TABLE IF NOT EXISTS pagamentos (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, numero INTEGER, pagador TEXT,
    numero_prontuario INTEGER, cpf_tutor TEXT, animal TEXT, forma TEXT,
    parcelas INTEGER, valor_medicamentos REAL, valor_procedimentos REAL,
    valor_total REAL, data_hora TEXT);
CREATE TABLE IF NOT EXISTS consumos (
    ordem INTEGER PRIMARY KEY AUTOINCREMENT, data_hora TEXT,
    numero_prontuario INTEGER, cpf_tutor TEXT, tutor TEXT, animal TEXT,
    codigo TEXT, produto TEXT, numero_lote INTEGER, quantidade INTEGER,
    preco_compra REAL, preco_venda REAL);
"""

TABELAS = (
    "contadores", "tutores", "animais", "espera", "consultorios", "produtos",
    "lotes", "movimentos", "prontuarios", "prontuario_itens",
    "prontuario_baixas", "prontuario_alterados", "pagamentos", "consumos",
)


def _texto(valor):
    """date/datetime -> texto ISO (ou None)."""
    return None if valor is None else valor.isoformat()


def _data(texto):
    return None if texto is None else date.fromisoformat(texto)


def _data_hora(texto):
    return None if texto is None else datetime.fromisoformat(texto)


class Banco:
    def __init__(self, caminho):
        self.caminho = caminho
        pasta = os.path.dirname(caminho)
        if pasta and not os.path.isdir(pasta):
            os.makedirs(pasta)
        self.conexao = sqlite3.connect(caminho)
        self.conexao.executescript(ESQUEMA)
        self.conexao.commit()

    def fechar(self):
        self.conexao.close()

    def esta_vazio(self):
        linha = self.conexao.execute("SELECT COUNT(*) FROM contadores").fetchone()
        return linha[0] == 0

    # ============================================================== salvar
    def salvar(self, clinica):
        """Regrava o estado inteiro em uma única transação."""
        with self.conexao:  # commit no fim; rollback se der erro
            for tabela in TABELAS:
                self.conexao.execute("DELETE FROM " + tabela)
            # a numeração automática recomeça: mantém "ordem" pequena
            self.conexao.execute("DELETE FROM sqlite_sequence")
            self._salvar_contadores(clinica)
            self._salvar_cadastro(clinica)
            self._salvar_atendimento(clinica)
            self._salvar_estoque(clinica)
            for prontuario in clinica.prontuarios.abertos:
                self._salvar_prontuario(prontuario)
            for prontuario in clinica.prontuarios.fechados:
                self._salvar_prontuario(prontuario)
            self._salvar_pagamentos(clinica)
            self._salvar_consumos(clinica)

    def _inserir(self, tabela, colunas, valores):
        marcas = ",".join("?" for _ in valores)
        self.conexao.execute(
            "INSERT INTO %s (%s) VALUES (%s)" % (tabela, colunas, marcas), valores
        )

    def _salvar_contadores(self, clinica):
        for nome, valor in (
            ("proximo_lote", clinica.estoque.proximo_lote),
            ("proximo_prontuario", clinica.prontuarios.proximo_numero),
            ("proximo_pagamento", clinica.pagamentos.proximo_numero),
        ):
            self._inserir("contadores", "nome, valor", (nome, valor))

    def _salvar_cadastro(self, clinica):
        for tutor in clinica.cadastro.tutores:
            self._inserir("tutores", "nome, cpf, telefone",
                          (tutor.nome, tutor.cpf, tutor.telefone))
            for animal in tutor.animais:
                self._inserir(
                    "animais", "cpf_tutor, nome, especie, raca, idade",
                    (tutor.cpf, animal.nome, animal.especie, animal.raca,
                     animal.idade))

    def _salvar_atendimento(self, clinica):
        for fila in (clinica.espera.emergencias, clinica.espera.normais):
            for ficha in fila:  # da frente para o fim
                self._inserir(
                    "espera",
                    "emergencia, animal, tutor, cpf_tutor, chegada, queixa",
                    (1 if ficha.emergencia else 0, ficha.animal, ficha.tutor,
                     ficha.cpf_tutor, _texto(ficha.chegada), ficha.queixa))
        for sala in clinica.consultorios.salas:
            self._inserir("consultorios", "numero, prontuario",
                          (sala.numero, sala.prontuario))

    def _salvar_estoque(self, clinica):
        for produto in clinica.estoque.produtos:
            self._inserir("produtos", "codigo, nome, tipo, minimo",
                          (produto.codigo, produto.nome, produto.tipo,
                           produto.minimo))
            for lote in produto.lotes:  # do mais antigo para o mais novo
                self._inserir(
                    "lotes",
                    "codigo, numero, fornecedor, preco_compra, preco_venda, "
                    "data_compra, validade, quantidade",
                    (produto.codigo, lote.numero, lote.fornecedor,
                     lote.preco_compra, lote.preco_venda,
                     _texto(lote.data_compra), _texto(lote.validade),
                     lote.quantidade))
        for m in clinica.estoque.movimentos:
            self._inserir(
                "movimentos",
                "data_hora, tipo, codigo, produto, numero_lote, quantidade, "
                "valor, observacao",
                (_texto(m.data_hora), m.tipo, m.codigo, m.produto,
                 m.numero_lote, m.quantidade, m.valor, m.observacao))

    def _salvar_prontuario(self, p):
        self._inserir(
            "prontuarios",
            "numero, animal, tutor, cpf_tutor, veterinario, consultorio, "
            "abertura, queixa, emergencia, data_alta, data_fechamento, "
            "proxima_sequencia",
            (p.numero, p.animal, p.tutor, p.cpf_tutor, p.veterinario,
             p.consultorio, _texto(p.abertura), p.queixa,
             1 if p.emergencia else 0, _texto(p.data_alta),
             _texto(p.data_fechamento), p.proxima_sequencia))
        colunas_item = "numero, sequencia, tipo, codigo, nome, quantidade, valor"
        for item in p.medicamentos:
            self._inserir("prontuario_itens", colunas_item,
                          (p.numero, item.sequencia, "M", item.codigo,
                           item.nome, item.quantidade, item.valor()))
            for b in item.baixas:
                self._inserir(
                    "prontuario_baixas",
                    "numero, sequencia, codigo, produto, numero_lote, "
                    "fornecedor, preco_compra, preco_venda, data_compra, "
                    "validade, quantidade",
                    (p.numero, item.sequencia, b.codigo, b.produto,
                     b.numero_lote, b.fornecedor, b.preco_compra,
                     b.preco_venda, _texto(b.data_compra), _texto(b.validade),
                     b.quantidade))
        for item in p.procedimentos:
            self._inserir("prontuario_itens", colunas_item,
                          (p.numero, item.sequencia, "P", item.codigo,
                           item.nome, 1, item.valor()))
        for item in p.diagnostico.todos_alterados():
            self._inserir("prontuario_alterados", "numero, nome",
                          (p.numero, item.nome))

    def _salvar_pagamentos(self, clinica):
        for g in clinica.pagamentos.registros:
            self._inserir(
                "pagamentos",
                "numero, pagador, numero_prontuario, cpf_tutor, animal, forma, "
                "parcelas, valor_medicamentos, valor_procedimentos, "
                "valor_total, data_hora",
                (g.numero, g.pagador, g.numero_prontuario, g.cpf_tutor,
                 g.animal, g.forma, g.parcelas, g.valor_medicamentos,
                 g.valor_procedimentos, g.valor_total, _texto(g.data_hora)))

    def _salvar_consumos(self, clinica):
        for r in clinica.consumo.registros:
            self._inserir(
                "consumos",
                "data_hora, numero_prontuario, cpf_tutor, tutor, animal, "
                "codigo, produto, numero_lote, quantidade, preco_compra, "
                "preco_venda",
                (_texto(r.data_hora), r.numero_prontuario, r.cpf_tutor,
                 r.tutor, r.animal, r.codigo, r.produto, r.numero_lote,
                 r.quantidade, r.preco_compra, r.preco_venda))

    # ============================================================ carregar
    def carregar(self, clinica):
        """Preenche uma clínica recém-criada com o que está gravado."""
        self._carregar_contadores(clinica)
        self._carregar_cadastro(clinica)
        self._carregar_atendimento(clinica)
        self._carregar_estoque(clinica)
        self._carregar_prontuarios(clinica)
        self._carregar_pagamentos(clinica)
        self._carregar_consumos(clinica)

    def _ler(self, tabela, colunas):
        """Linhas da tabela, na ordem em que foram gravadas."""
        return self.conexao.execute(
            "SELECT %s FROM %s ORDER BY ordem" % (colunas, tabela)
        )

    def _carregar_contadores(self, clinica):
        for nome, valor in self.conexao.execute("SELECT nome, valor FROM contadores"):
            if nome == "proximo_lote":
                clinica.estoque.proximo_lote = valor
            elif nome == "proximo_prontuario":
                clinica.prontuarios.proximo_numero = valor
            elif nome == "proximo_pagamento":
                clinica.pagamentos.proximo_numero = valor

    def _carregar_cadastro(self, clinica):
        cadastro = clinica.cadastro
        for nome, cpf, telefone in self._ler("tutores", "nome, cpf, telefone"):
            cadastro.tutores.inserir_fim(Tutor(nome, cpf, telefone))
        for cpf, nome, especie, raca, idade in self._ler(
                "animais", "cpf_tutor, nome, especie, raca, idade"):
            tutor = cadastro.buscar_tutor(cpf)
            if tutor is not None:
                tutor.animais.inserir_fim(Animal(nome, especie, raca, idade))

    def _carregar_atendimento(self, clinica):
        for emergencia, animal, tutor, cpf, chegada, queixa in self._ler(
                "espera", "emergencia, animal, tutor, cpf_tutor, chegada, queixa"):
            clinica.espera.registrar_chegada(FichaEspera(
                animal, tutor, cpf, _data_hora(chegada), queixa, emergencia == 1))
        for numero, prontuario in self.conexao.execute(
                "SELECT numero, prontuario FROM consultorios"):
            sala = clinica.consultorios.salas.buscar(lambda s: s.numero == numero)
            if sala is not None:
                sala.prontuario = prontuario

    def _carregar_estoque(self, clinica):
        estoque = clinica.estoque
        for codigo, nome, tipo, minimo in self._ler(
                "produtos", "codigo, nome, tipo, minimo"):
            estoque.produtos.inserir_fim(Produto(codigo, nome, tipo, minimo))
        for (codigo, numero, fornecedor, preco_compra, preco_venda,
             data_compra, validade, quantidade) in self._ler(
                "lotes",
                "codigo, numero, fornecedor, preco_compra, preco_venda, "
                "data_compra, validade, quantidade"):
            produto = estoque.buscar_produto(codigo)
            if produto is not None:
                produto.lotes.enfileirar(Lote(
                    numero, fornecedor, preco_compra, preco_venda,
                    _data(data_compra), _data(validade), quantidade))
        for (data_hora, tipo, codigo, produto, numero_lote, quantidade, valor,
             observacao) in self._ler(
                "movimentos",
                "data_hora, tipo, codigo, produto, numero_lote, quantidade, "
                "valor, observacao"):
            estoque.movimentos.inserir_fim(Movimento(
                _data_hora(data_hora), tipo, codigo, produto, numero_lote,
                quantidade, valor, observacao))

    def _carregar_prontuarios(self, clinica):
        prontuarios = clinica.prontuarios
        for (numero, animal, tutor, cpf, veterinario, consultorio, abertura,
             queixa, emergencia, data_alta, data_fechamento,
             proxima_sequencia) in self._ler(
                "prontuarios",
                "numero, animal, tutor, cpf_tutor, veterinario, consultorio, "
                "abertura, queixa, emergencia, data_alta, data_fechamento, "
                "proxima_sequencia"):
            p = Prontuario(numero, animal, tutor, cpf, veterinario, consultorio,
                           _data_hora(abertura), queixa, emergencia == 1)
            p.data_alta = _data_hora(data_alta)
            p.data_fechamento = _data_hora(data_fechamento)
            p.proxima_sequencia = proxima_sequencia
            if p.esta_fechado():
                prontuarios.fechados.inserir_fim(p)
            else:
                prontuarios.abertos.inserir_fim(p)

        for numero, sequencia, tipo, codigo, nome, quantidade, valor in self._ler(
                "prontuario_itens",
                "numero, sequencia, tipo, codigo, nome, quantidade, valor"):
            p = prontuarios.buscar(numero)
            if p is None:
                continue
            if tipo == "M":
                p.medicamentos.inserir_fim(ItemMedicamento(
                    sequencia, codigo, nome, quantidade, ListaEncadeada()))
            else:
                p.procedimentos.inserir_fim(ItemProcedimento(
                    sequencia, codigo, nome, valor))

        for (numero, sequencia, codigo, produto, numero_lote, fornecedor,
             preco_compra, preco_venda, data_compra, validade,
             quantidade) in self._ler(
                "prontuario_baixas",
                "numero, sequencia, codigo, produto, numero_lote, fornecedor, "
                "preco_compra, preco_venda, data_compra, validade, quantidade"):
            p = prontuarios.buscar(numero)
            if p is None:
                continue
            item = p.medicamentos.buscar(lambda i: i.sequencia == sequencia)
            if item is not None:
                item.baixas.inserir_fim(Baixa(
                    codigo, produto, numero_lote, fornecedor, preco_compra,
                    preco_venda, _data(data_compra), _data(validade),
                    quantidade))

        for numero, nome in self._ler("prontuario_alterados", "numero, nome"):
            p = prontuarios.buscar(numero)
            if p is not None:
                p.diagnostico.restaurar_estado(nome, ALTERADO)

        for p in prontuarios.abertos:
            p.reconstruir_pilha()

    def _carregar_pagamentos(self, clinica):
        for (numero, pagador, numero_prontuario, cpf, animal, forma, parcelas,
             valor_med, valor_proc, valor_total, data_hora) in self._ler(
                "pagamentos",
                "numero, pagador, numero_prontuario, cpf_tutor, animal, forma, "
                "parcelas, valor_medicamentos, valor_procedimentos, "
                "valor_total, data_hora"):
            clinica.pagamentos.registros.inserir_fim(Pagamento(
                numero, pagador, numero_prontuario, cpf, animal, forma,
                parcelas, valor_med, valor_proc, valor_total,
                _data_hora(data_hora)))

    def _carregar_consumos(self, clinica):
        for (data_hora, numero_prontuario, cpf, tutor, animal, codigo, produto,
             numero_lote, quantidade, preco_compra, preco_venda) in self._ler(
                "consumos",
                "data_hora, numero_prontuario, cpf_tutor, tutor, animal, "
                "codigo, produto, numero_lote, quantidade, preco_compra, "
                "preco_venda"):
            clinica.consumo.registros.inserir_fim(RegistroConsumo(
                _data_hora(data_hora), numero_prontuario, cpf, tutor, animal,
                codigo, produto, numero_lote, quantidade, preco_compra,
                preco_venda))
