"""Tela de pagamentos, consumo por tutor/animal e conferência."""

from tkinter import ttk

from clinica.pagamento import CARTAO, DINHEIRO, PIX
from clinica.util import data_hora_br, formatar_cpf, limpar_cpf, moeda
from interface import componentes as ui

TODOS = "(todos)"


class TelaFinanceiro(ttk.Frame):
    def __init__(self, pai, app):
        super().__init__(pai)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(0, weight=1)
        abas = ttk.Notebook(self)
        abas.grid(row=0, column=0, sticky="nsew")

        # ---- pagamentos
        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Pagamentos recebidos")
        self.resumo_pagamentos = ttk.Label(aba, text="", style="Subtitulo.TLabel")
        self.resumo_pagamentos.pack(anchor="w", pady=(0, 8))
        quadro, self.tabela_pagamentos = ui.tabela(aba, (
            ("numero", "Nº", 40, "center"), ("data", "Data e hora", 125, "w"),
            ("prontuario", "Prontuário", 75, "center"),
            ("pagador", "Quem pagou", 180, "w"), ("animal", "Animal", 90, "w"),
            ("forma", "Forma", 110, "w"), ("parcelas", "Parcelas", 110, "w"),
            ("med", "Medicamentos", 100, "e"), ("proc", "Procedimentos", 100, "e"),
            ("total", "Total pago", 100, "e")), altura=18)
        quadro.pack(fill="both", expand=True)

        # ---- consumo
        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Consumo por tutor e animal")
        filtro = ttk.Frame(aba, style="Cartao.TFrame")
        filtro.pack(fill="x")
        self.f_tutor = ui.combo(filtro, "Tutor", 0, 0, 36)
        self.f_tutor.bind("<<ComboboxSelected>>", self._ao_escolher_tutor)
        self.f_animal = ui.combo(filtro, "Animal", 0, 1, 18)
        self.f_animal.bind("<<ComboboxSelected>>",
                           lambda e: self._mostrar_consumo())
        self.resumo_consumo = ttk.Label(aba, text="", style="Subtitulo.TLabel")
        self.resumo_consumo.pack(anchor="w", pady=(4, 8))
        quadro, self.tabela_consumo = ui.tabela(aba, (
            ("data", "Data e hora", 125, "w"),
            ("prontuario", "Prontuário", 75, "center"),
            ("tutor", "Tutor", 160, "w"), ("animal", "Animal", 90, "w"),
            ("produto", "Medicamento / vacina / material", 250, "w"),
            ("lote", "Lote", 45, "center"), ("qtd", "Qtd.", 45, "center"),
            ("unit", "Unitário", 85, "e"), ("valor", "Valor", 90, "e")),
            altura=15)
        quadro.pack(fill="both", expand=True)

        # ---- conferência
        aba = ttk.Frame(abas, style="Cartao.TFrame", padding=12)
        abas.add(aba, text="Conferência")
        ttk.Label(
            aba, style="Suave.TLabel", justify="left",
            text="Para cada prontuário fechado: o valor de medicamentos que foi "
                 "pago precisa ser igual ao valor das baixas de estoque "
                 "registradas no consumo.",
        ).pack(anchor="w", pady=(0, 8))
        quadro, self.tabela_conferencia = ui.tabela(aba, (
            ("prontuario", "Prontuário", 80, "center"),
            ("animal", "Animal", 110, "w"), ("pagador", "Quem pagou", 200, "w"),
            ("pago", "Pago em medicamentos", 160, "e"),
            ("consumido", "Baixado do estoque", 160, "e"),
            ("resultado", "Resultado", 120, "center")), altura=14)
        quadro.pack(fill="both", expand=True)
        self.resumo_conferencia = ttk.Label(aba, text="", style="Subtitulo.TLabel")
        self.resumo_conferencia.pack(anchor="w", pady=(8, 0))

    # ---------------------------------------------------------- atualização
    def atualizar(self):
        clinica = self.app.clinica
        pagamentos = clinica.pagamentos

        ui.limpar_tabela(self.tabela_pagamentos)
        for g in pagamentos.registros:
            parcelas = ""
            if g.forma == CARTAO:
                parcelas = "%d x %s" % (g.parcelas, moeda(g.valor_da_parcela()))
            self.tabela_pagamentos.insert("", "end", values=(
                g.numero, data_hora_br(g.data_hora), g.numero_prontuario,
                g.pagador, g.animal, g.forma, parcelas,
                moeda(g.valor_medicamentos), moeda(g.valor_procedimentos),
                moeda(g.valor_total)))
        self.resumo_pagamentos.configure(
            text="Total recebido: %s      PIX %s   |   Cartão %s   |   Dinheiro %s"
            % (moeda(pagamentos.total_recebido()),
               moeda(pagamentos.total_por_forma(PIX)),
               moeda(pagamentos.total_por_forma(CARTAO)),
               moeda(pagamentos.total_por_forma(DINHEIRO))))

        tutores = [TODOS]  # o Combobox exige uma sequência nativa
        for tutor in clinica.cadastro.tutores:
            tutores.append("%s - %s" % (formatar_cpf(tutor.cpf), tutor.nome))
        self.f_tutor.configure(values=tutores)
        if self.f_tutor.get() not in tutores:
            self.f_tutor.set(TODOS)
        self._ao_escolher_tutor()

        ui.limpar_tabela(self.tabela_conferencia)
        divergentes = 0
        for linha in clinica.consumo.conferir(pagamentos):
            confere = linha.confere()
            if not confere:
                divergentes += 1
            g = linha.pagamento
            self.tabela_conferencia.insert("", "end", values=(
                g.numero_prontuario, g.animal, g.pagador,
                moeda(g.valor_medicamentos), moeda(linha.valor_consumido),
                "CONFERE" if confere else "DIVERGENTE"),
                tags=("ok" if confere else "alerta",))
        self.resumo_conferencia.configure(
            text="Consumo total: %s (custo %s)      Divergências: %d" % (
                moeda(clinica.consumo.valor_total()),
                moeda(clinica.consumo.custo_total()), divergentes))

    def _cpf_filtrado(self):
        texto = self.f_tutor.get()
        if not texto or texto == TODOS:
            return None
        return limpar_cpf(texto.split(" - ")[0])

    def _ao_escolher_tutor(self, _evento=None):
        animais = [TODOS]
        cpf = self._cpf_filtrado()
        if cpf is not None:
            tutor = self.app.clinica.cadastro.buscar_tutor(cpf)
            if tutor is not None:
                for animal in tutor.animais:
                    animais.append(animal.nome)
        self.f_animal.configure(values=animais)
        if self.f_animal.get() not in animais:
            self.f_animal.set(TODOS)
        self._mostrar_consumo()

    def _mostrar_consumo(self):
        consumo = self.app.clinica.consumo
        cpf = self._cpf_filtrado()
        animal = self.f_animal.get()
        if cpf is None:
            registros = consumo.registros
        elif animal == TODOS:
            registros = consumo.do_tutor(cpf)
        else:
            registros = consumo.do_animal(cpf, animal)

        ui.limpar_tabela(self.tabela_consumo)
        total = 0.0
        for r in registros:
            total += r.valor()
            self.tabela_consumo.insert("", "end", values=(
                data_hora_br(r.data_hora), r.numero_prontuario, r.tutor,
                r.animal, r.produto, r.numero_lote, r.quantidade,
                moeda(r.preco_venda), moeda(r.valor())))
        self.resumo_consumo.configure(text="%d registro(s) - consumo de %s" % (
            registros.tamanho(), moeda(total)))
