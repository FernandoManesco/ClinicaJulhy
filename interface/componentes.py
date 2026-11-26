"""Cores, estilos e pequenos construtores de componentes da interface."""

import tkinter as tk
from datetime import datetime
from tkinter import font as tkfont
from tkinter import ttk

from clinica.util import ErroClinica

FUNDO = "#F6F4F0"
BRANCO = "#FFFFFF"
PETROLEO = "#0F4C5C"
PETROLEO_CLARO = "#1B6B7E"
CORAL = "#E85D75"
CORAL_ESCURO = "#B8324F"
TEXTO = "#1F2A2E"
SUAVE = "#6B7A80"
BORDA = "#DDD8CF"
VERDE = "#2E7D5B"

FAMILIA = "Segoe UI"


def configurar_estilos(janela):
    """Define a fonte e os estilos ttk usados em todas as telas."""
    global FAMILIA
    if FAMILIA not in tkfont.families(janela):
        FAMILIA = "DejaVu Sans"
    for nome in ("TkDefaultFont", "TkTextFont", "TkHeadingFont", "TkMenuFont"):
        tkfont.nametofont(nome).configure(family=FAMILIA, size=10)

    estilo = ttk.Style(janela)
    estilo.theme_use("clam")
    estilo.configure(".", background=FUNDO, foreground=TEXTO, font=(FAMILIA, 10))
    estilo.configure("TFrame", background=FUNDO)
    estilo.configure("Cartao.TFrame", background=BRANCO)
    estilo.configure("TLabel", background=FUNDO, foreground=TEXTO)
    estilo.configure("Cartao.TLabel", background=BRANCO)
    estilo.configure("Suave.TLabel", background=BRANCO, foreground=SUAVE)
    estilo.configure("Titulo.TLabel", background=FUNDO, foreground=PETROLEO,
                     font=(FAMILIA, 18, "bold"))
    estilo.configure("Subtitulo.TLabel", background=BRANCO, foreground=PETROLEO,
                     font=(FAMILIA, 11, "bold"))
    estilo.configure("Numero.TLabel", background=BRANCO, foreground=PETROLEO,
                     font=(FAMILIA, 22, "bold"))
    estilo.configure("Destaque.TLabel", background=BRANCO, foreground=CORAL_ESCURO,
                     font=(FAMILIA, 11, "bold"))
    estilo.configure("TCheckbutton", background=BRANCO)
    estilo.configure("TButton", padding=(10, 5), background="#E9E5DD",
                     bordercolor=BORDA, focuscolor=BORDA)
    estilo.map("TButton", background=[("active", "#DDD8CF")])
    estilo.configure("Primario.TButton", background=PETROLEO, foreground=BRANCO,
                     bordercolor=PETROLEO, font=(FAMILIA, 10, "bold"))
    estilo.map("Primario.TButton", background=[("active", PETROLEO_CLARO)])
    estilo.configure("Coral.TButton", background=CORAL, foreground=BRANCO,
                     bordercolor=CORAL, font=(FAMILIA, 10, "bold"))
    estilo.map("Coral.TButton", background=[("active", CORAL_ESCURO)])
    estilo.configure("Treeview", background=BRANCO, fieldbackground=BRANCO,
                     foreground=TEXTO, rowheight=25, bordercolor=BORDA)
    estilo.configure("Treeview.Heading", background="#ECE8E1", foreground=PETROLEO,
                     font=(FAMILIA, 9, "bold"), padding=(4, 4))
    estilo.map("Treeview", background=[("selected", PETROLEO_CLARO)],
               foreground=[("selected", BRANCO)])
    estilo.configure("TNotebook", background=FUNDO, bordercolor=BORDA)
    estilo.configure("TNotebook.Tab", padding=(14, 6), background="#E9E5DD")
    estilo.map("TNotebook.Tab", background=[("selected", BRANCO)],
               foreground=[("selected", PETROLEO)])
    estilo.configure("TEntry", fieldbackground=BRANCO, bordercolor=BORDA)
    estilo.configure("TCombobox", fieldbackground=BRANCO, bordercolor=BORDA)


def cartao(pai, titulo=None):
    """Quadro branco com margem interna e título opcional."""
    quadro = ttk.Frame(pai, style="Cartao.TFrame", padding=12)
    if titulo:
        ttk.Label(quadro, text=titulo, style="Subtitulo.TLabel").pack(
            anchor="w", pady=(0, 8))
    return quadro


def tabela(pai, colunas, altura=8):
    """Treeview com barra de rolagem.

    ``colunas``: sequência de (id, título, largura, alinhamento).
    Devolve (quadro, treeview).
    """
    quadro = ttk.Frame(pai, style="Cartao.TFrame")
    ids = tuple(coluna[0] for coluna in colunas)  # exigência do widget
    arvore = ttk.Treeview(quadro, columns=ids, show="headings", height=altura,
                          selectmode="browse")
    for identificador, titulo, largura, alinhamento in colunas:
        arvore.heading(identificador, text=titulo, anchor=alinhamento)
        arvore.column(identificador, width=largura, minwidth=40,
                      anchor=alinhamento)

    def ajustar_colunas(evento):
        """Distribui a largura disponível na proporção pedida por coluna."""
        total = 0
        for coluna in colunas:
            total += coluna[2]
        for coluna in colunas:
            arvore.column(coluna[0], width=int(evento.width * coluna[2] / total))

    arvore.bind("<Configure>", ajustar_colunas)
    barra = ttk.Scrollbar(quadro, orient="vertical", command=arvore.yview)
    arvore.configure(yscrollcommand=barra.set)
    arvore.grid(row=0, column=0, sticky="nsew")
    barra.grid(row=0, column=1, sticky="ns")
    quadro.rowconfigure(0, weight=1)
    quadro.columnconfigure(0, weight=1)
    arvore.tag_configure("alerta", foreground=CORAL_ESCURO)
    arvore.tag_configure("ok", foreground=VERDE)
    arvore.tag_configure("forte", font=(FAMILIA, 10, "bold"))
    arvore.tag_configure("suave", foreground=SUAVE)
    return quadro, arvore


def limpar_tabela(arvore):
    arvore.delete(*arvore.get_children())


def linha_selecionada(arvore):
    """Valores (textos) da linha selecionada, ou None."""
    selecao = arvore.selection()
    if not selecao:
        return None
    return arvore.item(selecao[0], "values")


def selecionar_por_valor(arvore, coluna, valor):
    """Reseleciona a linha cuja coluna tem o valor dado (após atualizar)."""
    for identificador in arvore.get_children():
        if str(arvore.set(identificador, coluna)) == str(valor):
            arvore.selection_set(identificador)
            arvore.see(identificador)
            return True
    return False


def campo(pai, rotulo, linha, coluna=0, largura=18, valor=""):
    """Rótulo em cima + Entry embaixo, em um grid. Devolve o StringVar."""
    variavel = tk.StringVar(value=valor)
    ttk.Label(pai, text=rotulo, style="Suave.TLabel").grid(
        row=linha, column=coluna, sticky="w", padx=(0, 10))
    ttk.Entry(pai, textvariable=variavel, width=largura).grid(
        row=linha + 1, column=coluna, sticky="we", padx=(0, 10), pady=(0, 6))
    return variavel


def combo(pai, rotulo, linha, coluna=0, largura=18, valores=()):
    """Rótulo + Combobox somente leitura. Devolve o widget."""
    ttk.Label(pai, text=rotulo, style="Suave.TLabel").grid(
        row=linha, column=coluna, sticky="w", padx=(0, 10))
    caixa = ttk.Combobox(pai, values=valores, width=largura, state="readonly")
    caixa.grid(row=linha + 1, column=coluna, sticky="we", padx=(0, 10),
               pady=(0, 6))
    return caixa


def ler_data(texto, nome, obrigatoria=True):
    """'dd/mm/aaaa' -> date. Vazio devolve None quando não é obrigatória."""
    texto = texto.strip()
    if not texto:
        if obrigatoria:
            raise ErroClinica("Informe %s (dd/mm/aaaa)." % nome)
        return None
    try:
        return datetime.strptime(texto, "%d/%m/%Y").date()
    except ValueError:
        raise ErroClinica("%s inválida. Use dd/mm/aaaa." % nome.capitalize())


def fonte(tamanho=10, peso="normal"):
    """Fonte da interface (a família é decidida em configurar_estilos)."""
    return (FAMILIA, tamanho, peso)
