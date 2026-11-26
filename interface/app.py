"""Janela principal: menu lateral, troca de telas e gravação no banco."""

import os
import tkinter as tk
from tkinter import messagebox, ttk

from estruturas import ListaEncadeada
from clinica import Clinica, ErroClinica
from clinica.dados_iniciais import carregar_exemplo
from persistencia import Banco
from interface import componentes as ui
from interface.tela_atendimento import TelaAtendimento
from interface.tela_estoque import TelaEstoque
from interface.tela_financeiro import TelaFinanceiro
from interface.tela_inicio import TelaInicio
from interface.tela_prontuarios import TelaProntuarios
from interface.tela_tutores import TelaTutores

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")
BANCO_PADRAO = os.path.join(RAIZ, "dados", "clinica.db")


class Pagina:
    """Uma entrada do menu: nome, tela e botão."""

    def __init__(self, nome, tela, botao):
        self.nome = nome
        self.tela = tela
        self.botao = botao


class Aplicativo(tk.Tk):
    def __init__(self, caminho_banco=BANCO_PADRAO):
        super().__init__()
        self.title("Clínica Julhy")
        self.geometry("1280x780")
        self.minsize(1180, 720)
        self.configure(background=ui.FUNDO)
        ui.configurar_estilos(self)
        self._carregar_imagens()

        # ---- dados: estruturas em memória + banco local só para guardar
        self.clinica = Clinica()
        self.banco = Banco(caminho_banco)
        if self.banco.esta_vazio():
            carregar_exemplo(self.clinica)
        else:
            self.banco.carregar(self.clinica)
        self.perdas_iniciais = self.clinica.descartar_vencidos()
        self.banco.salvar(self.clinica)

        self.paginas = ListaEncadeada()
        self.pagina_atual = None
        self._montar()
        self.mostrar("Início")
        self.protocol("WM_DELETE_WINDOW", self._ao_fechar)

    # ------------------------------------------------------------- imagens
    def _carregar_imagens(self):
        def imagem(arquivo):
            return tk.PhotoImage(file=os.path.join(ASSETS, arquivo))

        # guardadas no objeto: o Tk descarta imagens sem referência
        self.img_icone = imagem("icone.png")
        self.img_lateral = imagem("logo_lateral.png")
        self.img_logo = imagem("logo_horizontal.png")
        self.img_julhy = imagem("julhy.png")
        self.iconphoto(True, self.img_icone)

    # ------------------------------------------------------------- montagem
    def _montar(self):
        self.columnconfigure(1, weight=1)
        self.rowconfigure(0, weight=1)

        self.menu = tk.Frame(self, background=ui.PETROLEO, width=250)
        self.menu.grid(row=0, column=0, sticky="ns")
        self.menu.grid_propagate(False)
        tk.Label(self.menu, image=self.img_lateral, background=ui.PETROLEO,
                 borderwidth=0).pack(pady=(18, 22), padx=6)

        self.area = ttk.Frame(self, padding=(22, 16, 22, 16))
        self.area.grid(row=0, column=1, sticky="nsew")
        self.area.columnconfigure(0, weight=1)
        self.area.rowconfigure(1, weight=1)
        self.titulo = ttk.Label(self.area, text="", style="Titulo.TLabel")
        self.titulo.grid(row=0, column=0, sticky="w", pady=(0, 10))
        self.miolo = ttk.Frame(self.area)
        self.miolo.grid(row=1, column=0, sticky="nsew")
        self.miolo.columnconfigure(0, weight=1)
        self.miolo.rowconfigure(0, weight=1)

        self._pagina("Início", TelaInicio)
        self._pagina("Tutores e animais", TelaTutores)
        self._pagina("Atendimento", TelaAtendimento)
        self._pagina("Prontuários", TelaProntuarios)
        self._pagina("Estoque", TelaEstoque)
        self._pagina("Pagamentos e consumo", TelaFinanceiro)

        tk.Label(self.menu, text="Projeto de Estrutura de Dados\nFatec Rio Claro",
                 background=ui.PETROLEO, foreground="#9CC3CB", justify="left",
                 font=ui.fonte(8)).pack(side="bottom", anchor="w", padx=18, pady=14)

    def _pagina(self, nome, classe_da_tela):
        tela = classe_da_tela(self.miolo, self)
        tela.grid(row=0, column=0, sticky="nsew")
        botao = tk.Button(
            self.menu, text="   " + nome, anchor="w", relief="flat",
            borderwidth=0, background=ui.PETROLEO, foreground=ui.BRANCO,
            activebackground=ui.PETROLEO_CLARO, activeforeground=ui.BRANCO,
            font=ui.fonte(11), cursor="hand2", padx=12, pady=9,
            highlightthickness=0, command=lambda: self.mostrar(nome),
        )
        botao.pack(fill="x")
        self.paginas.inserir_fim(Pagina(nome, tela, botao))

    # ---------------------------------------------------------- navegação
    def mostrar(self, nome):
        for pagina in self.paginas:
            ativa = pagina.nome == nome
            pagina.botao.configure(
                background=ui.PETROLEO_CLARO if ativa else ui.PETROLEO,
                font=ui.fonte(11, "bold" if ativa else "normal"),
            )
            if ativa:
                self.pagina_atual = pagina
                self.titulo.configure(text=nome)
                pagina.tela.atualizar()
                pagina.tela.tkraise()

    def tela(self, nome):
        return self.paginas.buscar(lambda pagina: pagina.nome == nome).tela

    def atualizar_tela(self):
        if self.pagina_atual is not None:
            self.pagina_atual.tela.atualizar()

    # ------------------------------------------------------------- ações
    def executar(self, acao, mensagem=None):
        """Roda uma ação da clínica, grava no banco e atualiza a tela.

        Erros de regra (ErroClinica) viram um aviso para o usuário.
        Devolve o resultado da ação, ou None se houve erro.
        """
        try:
            resultado = acao()
        except ErroClinica as erro:
            messagebox.showwarning("Clínica Julhy", str(erro), parent=self)
            return None
        self.banco.salvar(self.clinica)
        self.atualizar_tela()
        if mensagem:
            texto = mensagem(resultado) if callable(mensagem) else mensagem
            if texto:
                messagebox.showinfo("Clínica Julhy", texto, parent=self)
        return resultado

    def _ao_fechar(self):
        self.banco.salvar(self.clinica)
        self.banco.fechar()
        self.destroy()
