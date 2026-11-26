"""Tela inicial: identidade da clínica, indicadores e avisos."""

import tkinter as tk
from tkinter import ttk

from clinica.simulacao import simular
from clinica.util import moeda
from interface import componentes as ui


class TelaInicio(ttk.Frame):
    def __init__(self, pai, app):
        super().__init__(pai)
        self.app = app
        self.columnconfigure(0, weight=1)
        self.rowconfigure(2, weight=1)

        # ---- faixa de identidade: logotipo + foto da Julhy
        faixa = ui.cartao(self)
        faixa.grid(row=0, column=0, sticky="we")
        faixa.columnconfigure(0, weight=1)
        esquerda = ttk.Frame(faixa, style="Cartao.TFrame")
        esquerda.grid(row=0, column=0, sticky="w")
        tk.Label(esquerda, image=app.img_logo, background=ui.BRANCO,
                 borderwidth=0).pack(anchor="w")
        ttk.Label(
            esquerda, style="Suave.TLabel", justify="left",
            text="Sistema de gestão do atendimento veterinário: chegada, espera,\n"
                 "diagnóstico, medicamentos e procedimentos, alta e pagamento.",
        ).pack(anchor="w", pady=(8, 10))
        ttk.Button(esquerda, text="▶  Simular um atendimento completo",
                   style="Coral.TButton", command=self._simular).pack(anchor="w")
        direita = ttk.Frame(faixa, style="Cartao.TFrame")
        direita.grid(row=0, column=1, sticky="e")
        tk.Label(direita, image=app.img_julhy, background=ui.BRANCO,
                 borderwidth=0).pack()
        ttk.Label(direita, text="Julhy, a inspiração da clínica",
                  style="Suave.TLabel").pack(pady=(4, 0))

        # ---- indicadores
        linha = ttk.Frame(self)
        linha.grid(row=1, column=0, sticky="we", pady=12)
        self.n_espera = self._indicador(linha, 0, "Animais na espera")
        self.n_livres = self._indicador(linha, 1, "Consultórios livres")
        self.n_abertos = self._indicador(linha, 2, "Prontuários abertos")
        self.n_recebido = self._indicador(linha, 3, "Total recebido")

        # ---- avisos
        avisos = ui.cartao(self, "Avisos do dia")
        avisos.grid(row=2, column=0, sticky="nsew")
        quadro, self.tabela = ui.tabela(
            avisos, (("tipo", "Tipo", 170, "w"), ("aviso", "Aviso", 760, "w")),
            altura=6)
        quadro.pack(fill="both", expand=True)

    def _indicador(self, pai, coluna, rotulo):
        pai.columnconfigure(coluna, weight=1, uniform="indicadores")
        quadro = ui.cartao(pai)
        quadro.grid(row=0, column=coluna, sticky="we",
                    padx=(0 if coluna == 0 else 12, 0))
        numero = ttk.Label(quadro, text="0", style="Numero.TLabel")
        numero.pack(anchor="w")
        ttk.Label(quadro, text=rotulo, style="Suave.TLabel").pack(anchor="w")
        return numero

    def atualizar(self):
        clinica = self.app.clinica
        self.n_espera.configure(text=str(clinica.espera.tamanho()))
        self.n_livres.configure(text="%d de %d" % (
            clinica.consultorios.livres(), clinica.consultorios.salas.tamanho()))
        self.n_abertos.configure(text=str(clinica.prontuarios.abertos.tamanho()))
        self.n_recebido.configure(text=moeda(clinica.pagamentos.total_recebido()))

        ui.limpar_tabela(self.tabela)
        proximo = clinica.proximo_da_espera()
        if proximo is not None:
            self._aviso("Próximo da espera", "%s (tutor: %s) - %s%s" % (
                proximo.animal, proximo.tutor, proximo.queixa,
                "  [EMERGÊNCIA]" if proximo.emergencia else ""), "forte")
        for produto in clinica.estoque.alertas():
            self._aviso("Estoque baixo", "%s: %d em estoque (mínimo %d)" % (
                produto.nome, produto.quantidade_total(), produto.minimo),
                "alerta")
        for perda in self.app.perdas_iniciais:
            self._aviso("Lote vencido", "%s, lote %d: %d un. descartadas hoje "
                        "(perda de %s)" % (perda.produto, perda.numero_lote,
                                           perda.quantidade, moeda(perda.valor)),
                        "alerta")
        for prontuario in clinica.prontuarios.abertos:
            if prontuario.teve_alta():
                self._aviso("Aguardando pagamento", "Prontuário nº %d - %s (%s): %s"
                            % (prontuario.numero, prontuario.animal,
                               prontuario.tutor, moeda(prontuario.valor_total())),
                            "")
        if not self.tabela.get_children():
            self._aviso("Tudo certo", "Nenhum aviso no momento.", "ok")

    def _aviso(self, tipo, texto, marca):
        self.tabela.insert("", "end", values=(tipo, texto), tags=(marca,))

    def _simular(self):
        """Roda a simulação em uma clínica separada e mostra o relato."""
        janela = tk.Toplevel(self)
        janela.title("Simulação de um atendimento completo")
        janela.geometry("900x640")
        janela.configure(background=ui.FUNDO)
        texto = tk.Text(janela, wrap="none", font=("Consolas", 10),
                        background=ui.BRANCO, foreground=ui.TEXTO,
                        borderwidth=0, padx=14, pady=12)
        barra = ttk.Scrollbar(janela, orient="vertical", command=texto.yview)
        texto.configure(yscrollcommand=barra.set)
        barra.pack(side="right", fill="y")
        texto.pack(fill="both", expand=True)
        texto.insert("end", "Esta simulação usa uma clínica separada, só de "
                            "memória: não altera os dados do sistema.\n\n")
        simular(lambda linha: texto.insert("end", linha + "\n"))
        texto.configure(state="disabled")
