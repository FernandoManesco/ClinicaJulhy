"""Tela de prontuários: diagnóstico, itens, alta, fechamento e pagamento."""

import tkinter as tk
from tkinter import messagebox, ttk

from clinica.diagnostico import ALTERADO
from clinica.pagamento import CARTAO, FORMAS, MAXIMO_PARCELAS
from clinica.util import ErroClinica, data_hora_br, formatar_cpf, moeda
from interface import componentes as ui


class TelaProntuarios(ttk.Frame):
    def __init__(self, pai, app):
        super().__init__(pai)
        self.app = app
        self.numero_selecionado = None
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        # ---- coluna esquerda: listas de prontuários
        listas = ui.cartao(self, "Prontuários abertos")
        listas.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        quadro, self.tabela_abertos = ui.tabela(listas, (
            ("numero", "Nº", 36, "center"), ("animal", "Animal", 90, "w"),
            ("situacao", "Situação", 170, "w")), altura=8)
        quadro.pack(fill="both", expand=True)
        self.tabela_abertos.bind(
            "<<TreeviewSelect>>", lambda e: self._ao_selecionar(self.tabela_abertos))
        ttk.Label(listas, text="Prontuários fechados",
                  style="Subtitulo.TLabel").pack(anchor="w", pady=(12, 8))
        quadro, self.tabela_fechados = ui.tabela(listas, (
            ("numero", "Nº", 36, "center"), ("animal", "Animal", 90, "w"),
            ("total", "Total pago", 170, "e")), altura=7)
        quadro.pack(fill="both", expand=True)
        self.tabela_fechados.bind(
            "<<TreeviewSelect>>", lambda e: self._ao_selecionar(self.tabela_fechados))

        # ---- coluna direita: o prontuário selecionado
        detalhe = ui.cartao(self)
        detalhe.grid(row=0, column=1, sticky="nsew")
        self.cabecalho = ttk.Label(detalhe, text="", style="Subtitulo.TLabel")
        self.cabecalho.pack(anchor="w")
        self.dados = ttk.Label(detalhe, text="", style="Suave.TLabel",
                               justify="left")
        self.dados.pack(anchor="w", pady=(2, 8))

        abas = ttk.Notebook(detalhe)
        abas.pack(fill="both", expand=True)

        # aba de diagnóstico: a árvore em pré-ordem, indentada
        aba_diag = ttk.Frame(abas, style="Cartao.TFrame", padding=10)
        abas.add(aba_diag, text="3. Diagnóstico (árvore de sistemas)")
        quadro, self.tabela_arvore = ui.tabela(aba_diag, (
            ("estrutura", "Sistema / órgão / estrutura (pré-ordem)", 360, "w"),
            ("codigo", "Código", 80, "center"),
            ("estado", "Estado", 100, "center")), altura=13)
        quadro.pack(fill="both", expand=True)
        botoes = ttk.Frame(aba_diag, style="Cartao.TFrame")
        botoes.pack(fill="x", pady=(8, 0))
        ttk.Button(botoes, text="Marcar como Alterado", style="Coral.TButton",
                   command=lambda: self._marcar(True)).pack(side="left")
        ttk.Button(botoes, text="Voltar para Saudável",
                   command=lambda: self._marcar(False)).pack(side="left", padx=8)

        # aba de itens: medicamentos e procedimentos
        aba_itens = ttk.Frame(abas, style="Cartao.TFrame", padding=10)
        abas.add(aba_itens, text="4. Medicamentos e procedimentos")
        quadro, self.tabela_itens = ui.tabela(aba_itens, (
            ("seq", "Seq.", 40, "center"), ("tipo", "Tipo", 100, "w"),
            ("descricao", "Descrição", 250, "w"), ("qtd", "Qtd.", 45, "center"),
            ("lotes", "Baixa no estoque (lote: qtd)", 180, "w"),
            ("valor", "Valor", 90, "e")), altura=8)
        quadro.pack(fill="both", expand=True)
        inclusao = ttk.Frame(aba_itens, style="Cartao.TFrame")
        inclusao.pack(fill="x", pady=(8, 0))
        self.i_produto = ui.combo(inclusao, "Medicamento / vacina / material",
                                  0, 0, 44)
        self.i_quantidade = ui.campo(inclusao, "Qtd.", 0, 1, 5, "1")
        ttk.Button(inclusao, text="Incluir medicamento", style="Primario.TButton",
                   command=self._incluir_medicamento).grid(
            row=1, column=2, sticky="w", pady=(0, 6))
        self.i_procedimento = ui.combo(inclusao, "Procedimento", 2, 0, 44)
        ttk.Button(inclusao, text="Incluir procedimento",
                   style="Primario.TButton",
                   command=self._incluir_procedimento).grid(
            row=3, column=2, sticky="w", pady=(0, 6))
        botoes = ttk.Frame(aba_itens, style="Cartao.TFrame")
        botoes.pack(fill="x")
        ttk.Button(botoes, text="Remover item selecionado",
                   command=self._remover_item).pack(side="left")
        ttk.Button(botoes, text="Desfazer última inclusão (pilha)",
                   command=self._desfazer).pack(side="left", padx=8)

        # rodapé: totais, alta e fechamento
        self.totais = ttk.Label(detalhe, text="", style="Subtitulo.TLabel")
        self.totais.pack(anchor="e", pady=(10, 0))
        rodape = ttk.Frame(detalhe, style="Cartao.TFrame")
        rodape.pack(fill="x", pady=(8, 0))
        self.botao_fechar = ttk.Button(
            rodape, text="5. Fechar prontuário e receber pagamento",
            style="Coral.TButton", command=self._fechar)
        self.botao_fechar.pack(side="right")
        self.botao_alta = ttk.Button(rodape, text="Dar alta ao animal",
                                     style="Primario.TButton", command=self._alta)
        self.botao_alta.pack(side="right", padx=8)

    # ---------------------------------------------------------- atualização
    def _prontuario(self):
        if self.numero_selecionado is None:
            return None
        return self.app.clinica.prontuarios.buscar(self.numero_selecionado)

    def atualizar(self):
        clinica = self.app.clinica
        ui.limpar_tabela(self.tabela_abertos)
        for p in clinica.prontuarios.abertos:
            self.tabela_abertos.insert("", "end", values=(
                p.numero, p.animal, p.situacao()),
                tags=("alerta" if p.emergencia else "",))
        ui.limpar_tabela(self.tabela_fechados)
        for p in clinica.prontuarios.fechados:
            self.tabela_fechados.insert("", "end", values=(
                p.numero, p.animal, moeda(p.valor_total())))

        if self._prontuario() is None:  # nenhum escolhido: pega o 1º aberto
            primeiro = clinica.prontuarios.abertos.primeiro()
            self.numero_selecionado = None if primeiro is None else primeiro.numero

        produtos = []  # o Combobox exige uma sequência nativa
        for produto in clinica.estoque.produtos:
            produtos.append("%s - %s (estoque: %d, %s)" % (
                produto.codigo, produto.nome, produto.quantidade_total(),
                moeda(produto.preco_venda_atual())))
        self.i_produto.configure(values=produtos)
        procedimentos = []
        for procedimento in clinica.procedimentos:
            procedimentos.append("%s - %s (%s)" % (
                procedimento.codigo, procedimento.nome, moeda(procedimento.preco)))
        self.i_procedimento.configure(values=procedimentos)
        self.i_produto.set("")

        self._mostrar_detalhe()

    def _ao_selecionar(self, tabela):
        linha = ui.linha_selecionada(tabela)
        if linha is None:
            return
        numero = int(linha[0])
        if numero != self.numero_selecionado:
            self.numero_selecionado = numero
            self._mostrar_detalhe()

    def _mostrar_detalhe(self):
        p = self._prontuario()
        ui.limpar_tabela(self.tabela_arvore)
        ui.limpar_tabela(self.tabela_itens)
        if p is None:
            self.cabecalho.configure(text="Nenhum prontuário selecionado")
            self.dados.configure(
                text="Chame o próximo animal na tela Atendimento para abrir "
                     "um prontuário.")
            self.totais.configure(text="")
            self.botao_alta.state(["disabled"])
            self.botao_fechar.state(["disabled"])
            return

        outra = self.tabela_fechados if not p.esta_fechado() else self.tabela_abertos
        outra.selection_remove(outra.selection())
        ui.selecionar_por_valor(
            self.tabela_fechados if p.esta_fechado() else self.tabela_abertos,
            "numero", p.numero)

        self.cabecalho.configure(text="Prontuário nº %d  -  %s%s  -  %s" % (
            p.numero, p.animal, "  [EMERGÊNCIA]" if p.emergencia else "",
            p.situacao()))
        linhas = "Tutor: %s (CPF %s)     Veterinário(a): %s     Consultório %d\n" % (
            p.tutor, formatar_cpf(p.cpf_tutor), p.veterinario, p.consultorio)
        linhas += "Abertura: %s     Queixa: %s" % (data_hora_br(p.abertura), p.queixa)
        if p.teve_alta():
            linhas += "     Alta: %s" % data_hora_br(p.data_alta)
        if p.esta_fechado():
            pagamento = self.app.clinica.pagamentos.do_prontuario(p.numero)
            linhas += "\nFechado em %s - pago por %s (%s)" % (
                data_hora_br(p.data_fechamento), pagamento.pagador,
                pagamento.descricao_forma())
        self.dados.configure(text=linhas)

        # árvore: percurso em profundidade (pré-ordem), 4 espaços por nível
        for nivel, no in p.diagnostico.percurso():
            item = no.valor
            alterado = item.estado == ALTERADO
            self.tabela_arvore.insert("", "end", values=(
                "    " * nivel + item.nome, item.codigo or "", item.estado),
                tags=("alerta" if alterado else "",
                      "forte" if alterado or nivel <= 1 else ""))

        for item in p.medicamentos:
            lotes = ""
            for baixa in item.baixas:
                lotes += "lote %d: %d;  " % (baixa.numero_lote, baixa.quantidade)
            self.tabela_itens.insert("", "end", values=(
                item.sequencia, "Medicamento", item.nome, item.quantidade,
                lotes, moeda(item.valor())))
        for item in p.procedimentos:
            self.tabela_itens.insert("", "end", values=(
                item.sequencia, "Procedimento", item.nome, 1, "",
                moeda(item.valor())))

        self.totais.configure(
            text="Medicamentos %s   +   Procedimentos %s   =   Total %s" % (
                moeda(p.valor_medicamentos()), moeda(p.valor_procedimentos()),
                moeda(p.valor_total())))
        self.botao_alta.state(["disabled" if p.teve_alta() else "!disabled"])
        self.botao_fechar.state(["disabled" if p.esta_fechado() else "!disabled"])

    # --------------------------------------------------------------- ações
    def _numero_aberto(self):
        """Número do prontuário selecionado, exigindo que haja um."""
        if self.numero_selecionado is None:
            raise ErroClinica("Selecione um prontuário.")
        return self.numero_selecionado

    def _marcar(self, alterado):
        linha = ui.linha_selecionada(self.tabela_arvore)
        if linha is None:
            messagebox.showinfo("Clínica Julhy",
                                "Selecione um item da árvore.", parent=self)
            return
        nome = str(linha[0]).strip()
        self.app.executar(lambda: self.app.clinica.marcar_diagnostico(
            self._numero_aberto(), nome, alterado))
        ui.selecionar_por_valor(self.tabela_arvore, "estrutura", linha[0])

    def _incluir_medicamento(self):
        def acao():
            escolha = self.i_produto.get()
            if not escolha:
                raise ErroClinica("Escolha o medicamento.")
            return self.app.clinica.adicionar_medicamento(
                self._numero_aberto(), escolha.split(" - ")[0],
                self.i_quantidade.get())

        if self.app.executar(acao) is not None:
            self.i_quantidade.set("1")

    def _incluir_procedimento(self):
        def acao():
            escolha = self.i_procedimento.get()
            if not escolha:
                raise ErroClinica("Escolha o procedimento.")
            return self.app.clinica.adicionar_procedimento(
                self._numero_aberto(), escolha.split(" - ")[0])

        self.app.executar(acao)

    def _remover_item(self):
        linha = ui.linha_selecionada(self.tabela_itens)
        if linha is None:
            messagebox.showinfo("Clínica Julhy", "Selecione um item.", parent=self)
            return
        sequencia = int(linha[0])
        self.app.executar(lambda: self.app.clinica.remover_item(
            self._numero_aberto(), sequencia))

    def _desfazer(self):
        self.app.executar(
            lambda: self.app.clinica.desfazer_ultima_inclusao(self._numero_aberto()),
            lambda item: "Inclusão desfeita: %s." % item.nome)

    def _alta(self):
        def mensagem(proximo):
            texto = "Alta registrada. O consultório ficou livre."
            if proximo is not None:
                texto += "\n\nPróximo a ser atendido: %s (%s)%s" % (
                    proximo.animal, proximo.tutor,
                    " - EMERGÊNCIA" if proximo.emergencia else "")
            return texto

        try:
            numero = self._numero_aberto()
        except ErroClinica as erro:
            messagebox.showwarning("Clínica Julhy", str(erro), parent=self)
            return
        # dar_alta devolve None quando a espera está vazia: por isso a
        # mensagem é montada aqui, e não pelo retorno de executar()
        try:
            proximo = self.app.clinica.dar_alta(numero)
        except ErroClinica as erro:
            messagebox.showwarning("Clínica Julhy", str(erro), parent=self)
            return
        self.app.banco.salvar(self.app.clinica)
        self.app.atualizar_tela()
        messagebox.showinfo("Clínica Julhy", mensagem(proximo), parent=self)

    def _fechar(self):
        p = self._prontuario()
        if p is None:
            return
        if not p.teve_alta():
            messagebox.showwarning(
                "Clínica Julhy",
                "O prontuário só pode ser fechado depois que o animal "
                "receber alta.", parent=self)
            return
        JanelaPagamento(self, self.app, p)


class JanelaPagamento(tk.Toplevel):
    """Diálogo de fechamento: quem paga, forma e parcelas."""

    def __init__(self, pai, app, prontuario):
        super().__init__(pai)
        self.app = app
        self.prontuario = prontuario
        self.title("Fechamento do prontuário nº %d" % prontuario.numero)
        self.configure(background=ui.BRANCO, padx=20, pady=16)
        self.resizable(False, False)
        self.transient(pai.winfo_toplevel())

        ttk.Label(self, text="Pagamento - %s" % prontuario.animal,
                  style="Subtitulo.TLabel").grid(row=0, column=0, columnspan=2,
                                                 sticky="w")
        resumo = "Medicamentos:   %s\nProcedimentos:  %s\nTotal a pagar:    %s" % (
            moeda(prontuario.valor_medicamentos()),
            moeda(prontuario.valor_procedimentos()),
            moeda(prontuario.valor_total()))
        ttk.Label(self, text=resumo, style="Cartao.TLabel", justify="left").grid(
            row=1, column=0, columnspan=2, sticky="w", pady=(6, 12))

        quadro = ttk.Frame(self, style="Cartao.TFrame")
        quadro.grid(row=2, column=0, columnspan=2, sticky="we")
        self.pagador = ui.campo(quadro, "Nome de quem pagou", 0, 0, 30,
                                prontuario.tutor)
        self.forma = ui.combo(quadro, "Forma de pagamento", 2, 0, 28, FORMAS)
        self.forma.set(FORMAS[0])
        self.forma.bind("<<ComboboxSelected>>", self._ao_trocar_forma)
        parcelas = []
        for n in range(1, MAXIMO_PARCELAS + 1):
            parcelas.append("%dx" % n)
        self.parcelas = ui.combo(quadro, "Parcelas (somente cartão)", 4, 0, 28,
                                 parcelas)
        self.parcelas.bind("<<ComboboxSelected>>", self._ao_trocar_forma)
        self.valor_parcela = ttk.Label(quadro, text="", style="Suave.TLabel")
        self.valor_parcela.grid(row=6, column=0, sticky="w")
        self._ao_trocar_forma()

        ttk.Button(self, text="Cancelar", command=self.destroy).grid(
            row=3, column=0, sticky="w", pady=(14, 0))
        ttk.Button(self, text="Confirmar pagamento e fechar",
                   style="Coral.TButton", command=self._confirmar).grid(
            row=3, column=1, sticky="e", pady=(14, 0))
        # centraliza sobre a janela principal
        self.update_idletasks()
        janela = pai.winfo_toplevel()
        x = janela.winfo_rootx() + (janela.winfo_width() - self.winfo_width()) // 2
        y = janela.winfo_rooty() + (janela.winfo_height() - self.winfo_height()) // 3
        self.geometry("+%d+%d" % (x, y))
        self.grab_set()

    def _numero_parcelas(self):
        return int(self.parcelas.get().replace("x", "") or 1)

    def _ao_trocar_forma(self, _evento=None):
        if self.forma.get() == CARTAO:
            self.parcelas.configure(state="readonly")
            if not self.parcelas.get():
                self.parcelas.set("1x")
            n = self._numero_parcelas()
            self.valor_parcela.configure(text="%d x %s" % (
                n, moeda(self.prontuario.valor_total() / n)))
        else:
            self.parcelas.set("1x")
            self.parcelas.configure(state="disabled")
            self.valor_parcela.configure(text="Pagamento à vista")

    def _confirmar(self):
        numero = self.prontuario.numero
        pagamento = self.app.executar(
            lambda: self.app.clinica.fechar_prontuario(
                numero, self.pagador.get(), self.forma.get(),
                self._numero_parcelas()))
        if pagamento is not None:
            self.destroy()
            messagebox.showinfo(
                "Clínica Julhy",
                "Prontuário nº %d fechado.\nPagamento nº %d: %s (%s).\n"
                "O consumo de medicamentos foi registrado para o tutor e o "
                "animal." % (numero, pagamento.numero,
                             moeda(pagamento.valor_total),
                             pagamento.descricao_forma()),
                parent=self.app)
