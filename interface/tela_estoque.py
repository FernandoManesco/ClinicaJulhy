"""Tela de estoque: produtos, fila de lotes, entradas, ajustes e perdas."""

from tkinter import messagebox, ttk

from clinica.estoque import PERDA, TIPOS
from clinica.util import ErroClinica, data_br, data_hora_br, moeda
from interface import componentes as ui


class TelaEstoque(ttk.Frame):
    def __init__(self, pai, app):
        super().__init__(pai)
        self.app = app
        self.codigo_selecionado = None
        self.columnconfigure(0, weight=1, uniform="metades")
        self.columnconfigure(1, weight=1, uniform="metades")
        self.rowconfigure(0, weight=1)
        self.rowconfigure(1, weight=1)

        # ---- produtos (lista)
        produtos = ui.cartao(self, "Produtos")
        produtos.grid(row=0, column=0, sticky="nsew", padx=(0, 6), pady=(0, 12))
        quadro, self.tabela_produtos = ui.tabela(produtos, (
            ("codigo", "Código", 70, "w"), ("nome", "Produto", 200, "w"),
            ("tipo", "Tipo", 95, "w"), ("total", "Estoque", 62, "center"),
            ("minimo", "Mínimo", 62, "center"), ("situacao", "Situação", 72, "w"),
        ), altura=8)
        quadro.pack(fill="both", expand=True)
        self.tabela_produtos.bind("<<TreeviewSelect>>", self._ao_selecionar)
        self.rotulo_alerta = ttk.Label(produtos, text="", style="Destaque.TLabel")
        self.rotulo_alerta.pack(anchor="w", pady=(6, 0))

        # ---- lotes do produto (fila)
        lotes = ui.cartao(self, "Lotes do produto (fila: o mais antigo sai primeiro)")
        lotes.grid(row=0, column=1, sticky="nsew", padx=(6, 0), pady=(0, 12))
        self.rotulo_produto = ttk.Label(lotes, text="", style="Suave.TLabel")
        self.rotulo_produto.pack(anchor="w", pady=(0, 4))
        quadro, self.tabela_lotes = ui.tabela(lotes, (
            ("ordem", "Saída", 42, "center"), ("lote", "Lote", 38, "center"),
            ("fornecedor", "Fornecedor", 115, "w"), ("compra", "Compra", 88, "center"),
            ("validade", "Validade", 98, "center"), ("pc", "Custo", 72, "e"),
            ("pv", "Venda", 72, "e"), ("qtd", "Qtd.", 42, "center")), altura=6)
        quadro.pack(fill="both", expand=True)
        ttk.Button(lotes, text="Descartar lotes vencidos (registrar perda)",
                   command=self._descartar).pack(anchor="w", pady=(8, 0))

        # ---- operações
        abas = ttk.Notebook(self)
        abas.grid(row=1, column=0, columnspan=2, sticky="nsew")

        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Entrada de lote (compra)")
        self.l_fornecedor = ui.campo(aba, "Fornecedor", 0, 0, 26)
        self.l_compra = ui.campo(aba, "Preço de compra", 0, 1, 12)
        self.l_venda = ui.campo(aba, "Preço de venda", 0, 2, 12)
        self.l_data = ui.campo(aba, "Data da compra", 0, 3, 12)
        self.l_validade = ui.campo(aba, "Validade (vazio = sem)", 0, 4, 14)
        self.l_quantidade = ui.campo(aba, "Quantidade", 0, 5, 8)
        ttk.Button(aba, text="Registrar entrada no produto selecionado",
                   style="Primario.TButton", command=self._entrada).grid(
            row=2, column=0, columnspan=3, sticky="w", pady=(6, 0))

        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Ajuste de inventário")
        ttk.Label(aba, style="Suave.TLabel",
                  text="Selecione o lote na tabela acima e informe a quantidade "
                       "contada.").grid(row=0, column=0, columnspan=3, sticky="w",
                                        pady=(0, 6))
        self.j_quantidade = ui.campo(aba, "Nova quantidade", 1, 0, 12)
        self.j_motivo = ui.campo(aba, "Motivo", 1, 1, 40)
        ttk.Button(aba, text="Ajustar quantidade do lote",
                   style="Primario.TButton", command=self._ajustar).grid(
            row=2, column=2, sticky="w", pady=(0, 6))

        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Novo produto")
        self.p_codigo = ui.campo(aba, "Código", 0, 0, 12)
        self.p_nome = ui.campo(aba, "Nome", 0, 1, 34)
        self.p_tipo = ui.combo(aba, "Tipo", 0, 2, 14, TIPOS)
        self.p_tipo.set(TIPOS[0])
        self.p_minimo = ui.campo(aba, "Estoque mínimo", 0, 3, 12)
        ttk.Button(aba, text="Cadastrar produto", style="Primario.TButton",
                   command=self._novo_produto).grid(row=2, column=0, columnspan=2,
                                                    sticky="w", pady=(6, 0))

        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Movimentos e perdas")
        self.rotulo_perdas = ttk.Label(aba, text="", style="Destaque.TLabel")
        self.rotulo_perdas.pack(anchor="w", pady=(0, 6))
        quadro, self.tabela_movimentos = ui.tabela(aba, (
            ("data", "Data e hora", 120, "w"), ("tipo", "Tipo", 75, "w"),
            ("produto", "Produto", 230, "w"), ("lote", "Lote", 45, "center"),
            ("qtd", "Qtd.", 50, "center"), ("valor", "Valor", 90, "e"),
            ("obs", "Observação", 300, "w")), altura=6)
        quadro.pack(fill="both", expand=True)

    # ---------------------------------------------------------- atualização
    def atualizar(self):
        estoque = self.app.clinica.estoque
        ui.limpar_tabela(self.tabela_produtos)
        for produto in estoque.produtos:
            baixo = produto.abaixo_do_minimo()
            self.tabela_produtos.insert("", "end", values=(
                produto.codigo, produto.nome, produto.tipo,
                produto.quantidade_total(), produto.minimo,
                "REPOR" if baixo else "OK"),
                tags=("alerta" if baixo else "",))
        alertas = estoque.alertas().tamanho()
        self.rotulo_alerta.configure(
            text="" if alertas == 0 else
            "Alerta: %d produto(s) abaixo do estoque mínimo." % alertas)

        if self.codigo_selecionado is None and not estoque.produtos.esta_vazia():
            self.codigo_selecionado = estoque.produtos.primeiro().codigo
        if self.codigo_selecionado is not None:
            ui.selecionar_por_valor(self.tabela_produtos, "codigo",
                                    self.codigo_selecionado)
        self._mostrar_lotes()

        ui.limpar_tabela(self.tabela_movimentos)
        for m in estoque.movimentos:
            # insere no topo: o movimento mais recente aparece primeiro
            self.tabela_movimentos.insert("", 0, values=(
                data_hora_br(m.data_hora), m.tipo, m.produto, m.numero_lote,
                m.quantidade, moeda(m.valor), m.observacao),
                tags=("alerta" if m.tipo == PERDA else "",))
        self.rotulo_perdas.configure(
            text="Perdas por validade: %d lote(s), %s (a preço de custo)." % (
                estoque.perdas().tamanho(), moeda(estoque.valor_das_perdas())))
        if not self.l_data.get():
            self.l_data.set(data_br(self.app.clinica.agora().date()))

    def _mostrar_lotes(self):
        ui.limpar_tabela(self.tabela_lotes)
        produto = None
        if self.codigo_selecionado is not None:
            produto = self.app.clinica.estoque.buscar_produto(self.codigo_selecionado)
        if produto is None:
            self.rotulo_produto.configure(text="Selecione um produto.")
            return
        self.rotulo_produto.configure(text="%s - %s   |   total em estoque: %d" % (
            produto.codigo, produto.nome, produto.quantidade_total()))
        hoje = self.app.clinica.agora().date()
        posicao = 1
        for lote in produto.lotes:  # da frente (mais antigo) para o fim
            self.tabela_lotes.insert("", "end", values=(
                "%dº" % posicao, lote.numero, lote.fornecedor,
                data_br(lote.data_compra),
                data_br(lote.validade) if lote.validade else "sem validade",
                moeda(lote.preco_compra), moeda(lote.preco_venda),
                lote.quantidade),
                tags=("alerta" if lote.esta_vencido(hoje) else "",
                      "forte" if posicao == 1 else ""))
            posicao += 1

    def _ao_selecionar(self, _evento=None):
        linha = ui.linha_selecionada(self.tabela_produtos)
        if linha is not None and str(linha[0]) != self.codigo_selecionado:
            self.codigo_selecionado = str(linha[0])
            self._mostrar_lotes()

    # --------------------------------------------------------------- ações
    def _codigo(self):
        if self.codigo_selecionado is None:
            raise ErroClinica("Selecione um produto.")
        return self.codigo_selecionado

    def _entrada(self):
        def acao():
            agora = self.app.clinica.agora()
            return self.app.clinica.estoque.entrada_lote(
                self._codigo(), self.l_fornecedor.get(), self.l_compra.get(),
                self.l_venda.get(),
                ui.ler_data(self.l_data.get(), "a data da compra"),
                ui.ler_data(self.l_validade.get(), "a validade", False),
                self.l_quantidade.get(), agora)

        if self.app.executar(acao) is not None:
            for variavel in (self.l_fornecedor, self.l_compra, self.l_venda,
                             self.l_validade, self.l_quantidade):
                variavel.set("")

    def _ajustar(self):
        linha = ui.linha_selecionada(self.tabela_lotes)
        if linha is None:
            messagebox.showinfo("Clínica Julhy", "Selecione um lote.", parent=self)
            return
        numero_lote = int(linha[1])

        def acao():
            if not self.j_quantidade.get().strip():
                raise ErroClinica("Informe a nova quantidade.")
            return self.app.clinica.estoque.ajustar_quantidade(
                self._codigo(), numero_lote, self.j_quantidade.get(),
                self.app.clinica.agora(), self.j_motivo.get().strip())

        if self.app.executar(acao) is not None:
            self.j_quantidade.set("")
            self.j_motivo.set("")

    def _novo_produto(self):
        def acao():
            produto = self.app.clinica.estoque.cadastrar_produto(
                self.p_codigo.get(), self.p_nome.get(), self.p_tipo.get(),
                self.p_minimo.get())
            self.codigo_selecionado = produto.codigo
            return produto

        if self.app.executar(acao) is not None:
            for variavel in (self.p_codigo, self.p_nome, self.p_minimo):
                variavel.set("")

    def _descartar(self):
        def mensagem(perdas):
            if perdas.esta_vazia():
                return "Nenhum lote vencido no estoque."
            texto = "Lotes descartados e registrados como perda:\n"
            for perda in perdas:
                texto += "\n%s, lote %d: %d un. (%s)" % (
                    perda.produto, perda.numero_lote, perda.quantidade,
                    moeda(perda.valor))
            return texto

        self.app.executar(self.app.clinica.descartar_vencidos, mensagem)
