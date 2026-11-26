"""Tela de atendimento: chegada, sala de espera e consultórios."""

import tkinter as tk
from tkinter import ttk

from clinica.util import ErroClinica, data_hora_br, formatar_cpf, limpar_cpf
from interface import componentes as ui


class TelaAtendimento(ttk.Frame):
    def __init__(self, pai, app):
        super().__init__(pai)
        self.app = app
        self.columnconfigure(0, weight=3)
        self.columnconfigure(1, weight=2)
        self.rowconfigure(1, weight=1)

        # ---- chegada
        chegada = ui.cartao(self, "1. Chegada do animal")
        chegada.grid(row=0, column=0, columnspan=2, sticky="we", pady=(0, 12))
        linha = ttk.Frame(chegada, style="Cartao.TFrame")
        linha.pack(fill="x")
        self.c_tutor = ui.combo(linha, "Tutor", 0, 0, 34)
        self.c_tutor.bind("<<ComboboxSelected>>", self._ao_escolher_tutor)
        self.c_animal = ui.combo(linha, "Animal", 0, 1, 16)
        self.c_queixa = ui.campo(linha, "Queixa relatada", 0, 2, 34)
        self.c_emergencia = tk.BooleanVar(value=False)
        ttk.Checkbutton(linha, text="Emergência", variable=self.c_emergencia).grid(
            row=1, column=3, padx=(0, 12), pady=(0, 6))
        ttk.Button(linha, text="Registrar chegada", style="Primario.TButton",
                   command=self._registrar).grid(row=1, column=4, pady=(0, 6))

        # ---- sala de espera (duas filas)
        espera = ui.cartao(self, "Sala de espera")
        espera.grid(row=1, column=0, sticky="nsew", padx=(0, 6))
        self.rotulo_proximo = ttk.Label(espera, text="", style="Destaque.TLabel")
        self.rotulo_proximo.pack(anchor="w", pady=(0, 8))
        colunas = (("pos", "#", 34, "center"), ("animal", "Animal", 100, "w"),
                   ("tutor", "Tutor", 150, "w"), ("chegada", "Chegada", 120, "w"),
                   ("queixa", "Queixa", 200, "w"))
        ttk.Label(espera, text="Fila de emergência (atendida primeiro)",
                  style="Suave.TLabel").pack(anchor="w")
        quadro, self.tabela_emergencia = ui.tabela(espera, colunas, altura=4)
        quadro.pack(fill="both", expand=True, pady=(2, 10))
        ttk.Label(espera, text="Fila normal (ordem de chegada)",
                  style="Suave.TLabel").pack(anchor="w")
        quadro, self.tabela_normal = ui.tabela(espera, colunas, altura=7)
        quadro.pack(fill="both", expand=True, pady=(2, 0))

        # ---- consultórios
        salas = ui.cartao(self, "2. Consultórios")
        salas.grid(row=1, column=1, sticky="nsew", padx=(6, 0))
        quadro, self.tabela_salas = ui.tabela(salas, (
            ("numero", "Nº", 36, "center"), ("vet", "Veterinário(a)", 140, "w"),
            ("situacao", "Situação", 200, "w")), altura=4)
        quadro.pack(fill="x")
        ttk.Button(salas, text="Chamar próximo animal e abrir prontuário",
                   style="Coral.TButton", command=self._chamar).pack(
            fill="x", pady=(12, 6))
        ttk.Button(salas, text="Ir para o prontuário selecionado",
                   command=self._ir_para_prontuario).pack(fill="x")
        ttk.Label(
            salas, style="Suave.TLabel", justify="left", wraplength=330,
            text="Quando um consultório fica livre (alta do animal), o sistema "
                 "indica acima quem é o próximo: primeiro a fila de emergência; "
                 "se ela estiver vazia, a fila normal.",
        ).pack(anchor="w", pady=(14, 0))

    # ---------------------------------------------------------- atualização
    def atualizar(self):
        clinica = self.app.clinica
        tutores = []  # o Combobox exige uma sequência nativa
        for tutor in clinica.cadastro.tutores:
            tutores.append("%s - %s" % (formatar_cpf(tutor.cpf), tutor.nome))
        self.c_tutor.configure(values=tutores)
        if self.c_tutor.get() not in tutores:
            self.c_tutor.set("")
        self._ao_escolher_tutor()

        self._preencher_fila(self.tabela_emergencia, clinica.espera.emergencias)
        self._preencher_fila(self.tabela_normal, clinica.espera.normais)

        proximo = clinica.proximo_da_espera()
        livres = clinica.consultorios.livres()
        if proximo is None:
            texto = "Sala de espera vazia."
        elif livres == 0:
            texto = ("Próximo: %s (%s) - aguardando um consultório ficar livre."
                     % (proximo.animal, proximo.tutor))
        else:
            texto = "Consultório livre! Próximo a ser atendido: %s (%s)%s" % (
                proximo.animal, proximo.tutor,
                " - EMERGÊNCIA" if proximo.emergencia else "")
        self.rotulo_proximo.configure(text=texto)

        ui.limpar_tabela(self.tabela_salas)
        for sala in clinica.consultorios.salas:
            if sala.esta_livre():
                situacao, marca = "Livre", "ok"
            else:
                prontuario = clinica.prontuarios.buscar(sala.prontuario)
                situacao = "Prontuário nº %d - %s" % (prontuario.numero,
                                                      prontuario.animal)
                marca = ""
            self.tabela_salas.insert("", "end", values=(
                sala.numero, sala.veterinario, situacao), tags=(marca,))

    def _preencher_fila(self, tabela, fila):
        ui.limpar_tabela(tabela)
        posicao = 1
        for ficha in fila:  # percorre da frente para o fim, sem retirar
            tabela.insert("", "end", values=(
                posicao, ficha.animal, ficha.tutor,
                data_hora_br(ficha.chegada), ficha.queixa))
            posicao += 1

    def _cpf_escolhido(self):
        texto = self.c_tutor.get()
        return limpar_cpf(texto.split(" - ")[0]) if texto else None

    def _ao_escolher_tutor(self, _evento=None):
        animais = []
        cpf = self._cpf_escolhido()
        if cpf is not None:
            tutor = self.app.clinica.cadastro.buscar_tutor(cpf)
            if tutor is not None:
                for animal in tutor.animais:
                    animais.append(animal.nome)
        self.c_animal.configure(values=animais)
        if self.c_animal.get() not in animais:
            self.c_animal.set(animais[0] if animais else "")

    # --------------------------------------------------------------- ações
    def _registrar(self):
        def acao():
            if self._cpf_escolhido() is None:
                raise ErroClinica("Escolha o tutor e o animal.")
            return self.app.clinica.registrar_chegada(
                self._cpf_escolhido(), self.c_animal.get(),
                self.c_queixa.get(), self.c_emergencia.get())

        if self.app.executar(acao) is not None:
            self.c_queixa.set("")
            self.c_emergencia.set(False)

    def _chamar(self):
        prontuario = self.app.executar(
            self.app.clinica.chamar_proximo,
            lambda p: "%s foi chamado(a) para o consultório %d (%s).\n"
                      "Prontuário nº %d aberto." % (
                          p.animal, p.consultorio, p.veterinario, p.numero))
        if prontuario is not None:
            self.app.tela("Prontuários").numero_selecionado = prontuario.numero

    def _ir_para_prontuario(self):
        linha = ui.linha_selecionada(self.tabela_salas)
        if linha is not None:
            sala = self.app.clinica.consultorios.salas.buscar(
                lambda s: s.numero == int(linha[0]))
            if sala is not None and sala.prontuario is not None:
                self.app.tela("Prontuários").numero_selecionado = sala.prontuario
        self.app.mostrar("Prontuários")
