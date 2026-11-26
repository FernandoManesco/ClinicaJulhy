"""Diagnóstico: árvore de sistemas do animal (N-ária, pré-definida)."""

from estruturas import Arvore, ListaEncadeada
from clinica.util import ErroClinica

SAUDAVEL = "Saudável"
ALTERADO = "Alterado"


class ItemAnatomico:
    """Valor guardado em cada nó: sistema, órgão ou estrutura."""

    def __init__(self, nome, codigo=None):
        self.nome = nome
        self.codigo = codigo  # só os itens finais (folhas) têm código
        self.estado = SAUDAVEL


class ArvoreDiagnostico:
    """Regras do diagnóstico sobre a árvore genérica.

    Cada prontuário recebe a sua própria cópia da árvore pré-definida.
    """

    def __init__(self):
        self.arvore = Arvore(ItemAnatomico("Animal"))
        self._montar()

    # ----------------------------------------------------- pré-definição
    def _grupo(self, pai, nome):
        return pai.adicionar_filho(ItemAnatomico(nome))

    def _folha(self, pai, nome, codigo):
        return pai.adicionar_filho(ItemAnatomico(nome, codigo))

    def _montar(self):
        raiz = self.arvore.raiz

        digestorio = self._grupo(raiz, "Sistema digestório")
        boca = self._grupo(digestorio, "Boca")
        self._folha(boca, "Dentes", "DIG-01")
        self._folha(boca, "Gengiva", "DIG-02")
        self._folha(boca, "Língua", "DIG-03")
        self._folha(digestorio, "Esôfago", "DIG-04")
        self._folha(digestorio, "Estômago", "DIG-05")
        intestino = self._grupo(digestorio, "Intestino")
        self._folha(intestino, "Intestino delgado", "DIG-06")
        self._folha(intestino, "Intestino grosso", "DIG-07")
        self._folha(digestorio, "Fígado", "DIG-08")

        respiratorio = self._grupo(raiz, "Sistema respiratório")
        self._folha(respiratorio, "Narinas", "RES-01")
        self._folha(respiratorio, "Traqueia", "RES-02")
        self._folha(respiratorio, "Pulmões", "RES-03")

        cardio = self._grupo(raiz, "Sistema cardiovascular")
        self._folha(cardio, "Coração", "CAR-01")
        self._folha(cardio, "Vasos sanguíneos", "CAR-02")

        nervoso = self._grupo(raiz, "Sistema nervoso")
        self._folha(nervoso, "Cérebro", "NER-01")
        self._folha(nervoso, "Medula espinhal", "NER-02")

        locomotor = self._grupo(raiz, "Sistema locomotor")
        anteriores = self._grupo(locomotor, "Membros anteriores")
        self._folha(anteriores, "Pata anterior direita", "LOC-01")
        self._folha(anteriores, "Pata anterior esquerda", "LOC-02")
        posteriores = self._grupo(locomotor, "Membros posteriores")
        self._folha(posteriores, "Pata posterior direita", "LOC-03")
        self._folha(posteriores, "Pata posterior esquerda", "LOC-04")
        self._folha(locomotor, "Coluna vertebral", "LOC-05")

        urinario = self._grupo(raiz, "Sistema urinário")
        self._folha(urinario, "Rins", "URI-01")
        self._folha(urinario, "Bexiga", "URI-02")

        sentidos = self._grupo(raiz, "Órgãos dos sentidos")
        self._folha(sentidos, "Olhos", "SEN-01")
        self._folha(sentidos, "Ouvidos", "SEN-02")

        pele = self._grupo(raiz, "Pele")
        self._folha(pele, "Pelos", "PEL-01")
        self._folha(pele, "Unhas", "PEL-02")

    # ----------------------------------------------------------- consultas
    def percurso(self):
        """Pares (nível, nó) em pré-ordem. O(n)."""
        return self.arvore.pre_ordem()

    def exibir_indentado(self):
        """Texto da árvore, dois espaços por nível, em pré-ordem. O(n)."""
        linhas = ""
        for nivel, no in self.percurso():
            item = no.valor
            codigo = "" if item.codigo is None else " [%s]" % item.codigo
            marca = "  <-- ALTERADO" if item.estado == ALTERADO else ""
            linhas += "%s%s%s%s\n" % ("  " * nivel, item.nome, codigo, marca)
        return linhas

    def buscar_no(self, nome_ou_codigo):
        """Acha o nó pelo nome ou pelo código. O(n)."""
        alvo = str(nome_ou_codigo).strip().lower()
        return self.arvore.buscar(
            lambda item: item.nome.lower() == alvo
            or (item.codigo is not None and item.codigo.lower() == alvo)
        )

    def alterados(self):
        """Itens finais (folhas) marcados como Alterado, em pré-ordem."""
        resultado = ListaEncadeada()
        for _nivel, no in self.percurso():
            if no.eh_folha() and no.valor.estado == ALTERADO:
                resultado.inserir_fim(no.valor)
        return resultado

    def todos_alterados(self):
        """Todos os nós (de qualquer nível) em estado Alterado."""
        resultado = ListaEncadeada()
        for _nivel, no in self.percurso():
            if no.valor.estado == ALTERADO:
                resultado.inserir_fim(no.valor)
        return resultado

    # ---------------------------------------------------------- alterações
    def marcar(self, nome_ou_codigo, estado=ALTERADO):
        """Marca um nó como Alterado (ou volta para Saudável).

        O(n) para achar o nó + O(h * f) para atualizar os ancestrais
        (h = altura, f = filhos por nó): um sistema fica Alterado
        enquanto algum item abaixo dele estiver Alterado.
        """
        if estado not in (SAUDAVEL, ALTERADO):
            raise ErroClinica("Estado inválido.")
        no = self.buscar_no(nome_ou_codigo)
        if no is None:
            raise ErroClinica("Item não encontrado na árvore de sistemas.")
        no.valor.estado = estado
        if estado == SAUDAVEL:
            self._limpar_descendentes(no)  # sistema saudável = tudo abaixo saudável
        ancestral = no.pai
        while ancestral is not None:
            if estado == ALTERADO:
                ancestral.valor.estado = ALTERADO
            else:
                algum = ancestral.filhos.contem(
                    lambda filho: filho.valor.estado == ALTERADO
                )
                ancestral.valor.estado = ALTERADO if algum else SAUDAVEL
            ancestral = ancestral.pai
        return no.valor

    def _limpar_descendentes(self, no):
        for filho in no.filhos:
            filho.valor.estado = SAUDAVEL
            self._limpar_descendentes(filho)

    def restaurar_estado(self, nome, estado):
        """Usado só ao recarregar do banco: define o estado sem propagar."""
        no = self.buscar_no(nome)
        if no is not None:
            no.valor.estado = estado
