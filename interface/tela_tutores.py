"""Tela de tutores e animais: cadastrar, buscar e remover."""

from tkinter import messagebox, ttk

from clinica.util import formatar_cpf, limpar_cpf
from interface import componentes as ui


class TelaTutores(ttk.Frame):
    def __init__(self, pai, app):
        super().__init__(pai)
        self.app = app
        self.cpf_selecionado = None
        self.columnconfigure(0, weight=1, uniform="metades")
        self.columnconfigure(1, weight=1, uniform="metades")
        self.rowconfigure(1, weight=1)

        # ---- busca (por CPF, ou CPF + nome do animal)
        busca = ui.cartao(self, "Buscar")
        busca.grid(row=0, column=0, columnspan=2, sticky="we", pady=(0, 12))
        linha = ttk.Frame(busca, style="Cartao.TFrame")
        linha.pack(fill="x")
        self.busca_cpf = ui.campo(linha, "CPF do tutor", 0, 0, 20)
        self.busca_animal = ui.campo(linha, "Nome do animal (opcional)", 0, 1, 24)
        ttk.Button(linha, text="Buscar", style="Primario.TButton",
                   command=self._buscar).grid(row=1, column=2, padx=(0, 12),
                                              pady=(0, 6))
        self.resultado = ttk.Label(linha, text="", style="Destaque.TLabel")
        self.resultado.grid(row=1, column=3, sticky="w", pady=(0, 6))

        # ---- tutores
        tutores = ui.cartao(self, "Tutores")
        tutores.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        quadro, self.tabela_tutores = ui.tabela(tutores, (
            ("cpf", "CPF", 120, "w"), ("nome", "Nome", 190, "w"),
            ("telefone", "Telefone", 120, "w"), ("animais", "Animais", 60, "center"),
        ), altura=9)
        quadro.pack(fill="both", expand=True)
        self.tabela_tutores.bind("<<TreeviewSelect>>", self._ao_selecionar_tutor)
        form = ttk.Frame(tutores, style="Cartao.TFrame")
        form.pack(fill="x", pady=(10, 0))
        self.t_nome = ui.campo(form, "Nome", 0, 0, 22)
        self.t_cpf = ui.campo(form, "CPF", 0, 1, 16)
        self.t_telefone = ui.campo(form, "Telefone", 0, 2, 15)
        botoes = ttk.Frame(tutores, style="Cartao.TFrame")
        botoes.pack(fill="x")
        ttk.Button(botoes, text="Cadastrar tutor", style="Primario.TButton",
                   command=self._cadastrar_tutor).pack(side="left")
        ttk.Button(botoes, text="Remover tutor selecionado",
                   command=self._remover_tutor).pack(side="left", padx=8)

        # ---- animais do tutor selecionado
        animais = ui.cartao(self, "Animais do tutor")
        animais.grid(row=1, column=1, sticky="nsew", padx=(6, 0))
        self.rotulo_tutor = ttk.Label(animais, text="Selecione um tutor.",
                                      style="Suave.TLabel")
        self.rotulo_tutor.pack(anchor="w", pady=(0, 6))
        quadro, self.tabela_animais = ui.tabela(animais, (
            ("nome", "Nome", 130, "w"), ("especie", "Espécie", 90, "w"),
            ("raca", "Raça", 150, "w"), ("idade", "Idade (anos)", 80, "center"),
        ), altura=8)
        quadro.pack(fill="both", expand=True)
        form = ttk.Frame(animais, style="Cartao.TFrame")
        form.pack(fill="x", pady=(10, 0))
        self.a_nome = ui.campo(form, "Nome", 0, 0, 16)
        self.a_especie = ui.campo(form, "Espécie", 0, 1, 12)
        self.a_raca = ui.campo(form, "Raça", 0, 2, 16)
        self.a_idade = ui.campo(form, "Idade", 0, 3, 6)
        botoes = ttk.Frame(animais, style="Cartao.TFrame")
        botoes.pack(fill="x")
        ttk.Button(botoes, text="Cadastrar animal", style="Primario.TButton",
                   command=self._cadastrar_animal).pack(side="left")
        ttk.Button(botoes, text="Remover animal selecionado",
                   command=self._remover_animal).pack(side="left", padx=8)

    # ---------------------------------------------------------- atualização
    def atualizar(self):
        cadastro = self.app.clinica.cadastro
        ui.limpar_tabela(self.tabela_tutores)
        for tutor in cadastro.tutores:
            self.tabela_tutores.insert("", "end", values=(
                formatar_cpf(tutor.cpf), tutor.nome, tutor.telefone,
                tutor.animais.tamanho()))
        if self.cpf_selecionado is not None:
            achou = ui.selecionar_por_valor(
                self.tabela_tutores, "cpf", formatar_cpf(self.cpf_selecionado))
            if not achou:
                self.cpf_selecionado = None
        self._mostrar_animais()

    def _mostrar_animais(self):
        ui.limpar_tabela(self.tabela_animais)
        tutor = None
        if self.cpf_selecionado is not None:
            tutor = self.app.clinica.cadastro.buscar_tutor(self.cpf_selecionado)
        if tutor is None:
            self.rotulo_tutor.configure(text="Selecione um tutor.")
            return
        self.rotulo_tutor.configure(text="%s  -  CPF %s" % (
            tutor.nome, formatar_cpf(tutor.cpf)))
        for animal in tutor.animais:
            self.tabela_animais.insert("", "end", values=(
                animal.nome, animal.especie, animal.raca, animal.idade))

    def _ao_selecionar_tutor(self, _evento=None):
        linha = ui.linha_selecionada(self.tabela_tutores)
        if linha is not None:
            self.cpf_selecionado = limpar_cpf(linha[0])
            self._mostrar_animais()

    # --------------------------------------------------------------- ações
    def _buscar(self):
        def acao():
            cadastro = self.app.clinica.cadastro
            cpf = limpar_cpf(self.busca_cpf.get())
            nome_animal = self.busca_animal.get().strip()
            tutor = cadastro.buscar_tutor(cpf)
            if tutor is None:
                return "Nenhum tutor com este CPF."
            self.cpf_selecionado = tutor.cpf
            if not nome_animal:
                return "Tutor: %s (%d animais)" % (tutor.nome,
                                                   tutor.animais.tamanho())
            animal = cadastro.buscar_animal(cpf, nome_animal)
            if animal is None:
                return "%s não tem animal chamado %s." % (tutor.nome, nome_animal)
            return "%s: %s, %s, %d ano(s) - tutor %s" % (
                animal.nome, animal.especie, animal.raca, animal.idade,
                tutor.nome)

        texto = self.app.executar(acao)
        if texto is not None:
            self.resultado.configure(text=texto)
            nome_animal = self.busca_animal.get().strip()
            if nome_animal:
                ui.selecionar_por_valor(self.tabela_animais, "nome",
                                        self._nome_exato(nome_animal))

    def _nome_exato(self, nome_digitado):
        animal = self.app.clinica.cadastro.buscar_animal(
            self.cpf_selecionado, nome_digitado) if self.cpf_selecionado else None
        return nome_digitado if animal is None else animal.nome

    def _cadastrar_tutor(self):
        def acao():
            tutor = self.app.clinica.cadastro.cadastrar_tutor(
                self.t_nome.get(), self.t_cpf.get(), self.t_telefone.get())
            self.cpf_selecionado = tutor.cpf
            return tutor

        if self.app.executar(acao) is not None:
            for variavel in (self.t_nome, self.t_cpf, self.t_telefone):
                variavel.set("")

    def _remover_tutor(self):
        if self.cpf_selecionado is None:
            messagebox.showinfo("Clínica Julhy", "Selecione um tutor.", parent=self)
            return
        tutor = self.app.clinica.cadastro.buscar_tutor(self.cpf_selecionado)
        if not messagebox.askyesno(
                "Remover tutor",
                "Remover %s e os %d animais cadastrados?" % (
                    tutor.nome, tutor.animais.tamanho()), parent=self):
            return
        cpf = self.cpf_selecionado
        self.app.executar(lambda: self.app.clinica.remover_tutor(cpf))

    def _cadastrar_animal(self):
        if self.cpf_selecionado is None:
            messagebox.showinfo("Clínica Julhy", "Selecione o tutor do animal.",
                                parent=self)
            return

        def acao():
            return self.app.clinica.cadastro.cadastrar_animal(
                self.cpf_selecionado, self.a_nome.get(), self.a_especie.get(),
                self.a_raca.get(), self.a_idade.get())

        if self.app.executar(acao) is not None:
            for variavel in (self.a_nome, self.a_especie, self.a_raca,
                             self.a_idade):
                variavel.set("")

    def _remover_animal(self):
        linha = ui.linha_selecionada(self.tabela_animais)
        if linha is None or self.cpf_selecionado is None:
            messagebox.showinfo("Clínica Julhy", "Selecione um animal.",
                                parent=self)
            return
        nome = str(linha[0])
        if not messagebox.askyesno("Remover animal", "Remover %s?" % nome,
                                   parent=self):
            return
        self.app.executar(
            lambda: self.app.clinica.remover_animal(self.cpf_selecionado, nome))
