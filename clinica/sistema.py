"""Clínica Julhy: junta os módulos e conduz o ciclo do atendimento.

chegada -> espera -> consultório/prontuário -> diagnóstico ->
medicamentos e procedimentos -> alta -> fechamento e pagamento.
"""

from datetime import datetime

from estruturas import ListaEncadeada
from clinica.atendimento import Consultorios, FichaEspera, SalaDeEspera
from clinica.cadastro import CadastroTutores
from clinica.consumo import ControleConsumo
from clinica.diagnostico import ALTERADO, SAUDAVEL
from clinica.estoque import Estoque
from clinica.pagamento import Pagamentos
from clinica.prontuario import ItemMedicamento, Procedimento, Prontuarios
from clinica.util import ErroClinica, texto_obrigatorio


class Clinica:
    def __init__(self, relogio=None):
        self.relogio = relogio or datetime.now  # trocável nos testes
        self.cadastro = CadastroTutores()
        self.espera = SalaDeEspera()
        self.consultorios = Consultorios()
        self.estoque = Estoque()
        self.prontuarios = Prontuarios()
        self.pagamentos = Pagamentos()
        self.consumo = ControleConsumo()
        self.procedimentos = ListaEncadeada()  # tabela de preços
        self._configurar()

    def agora(self):
        return self.relogio()

    def _configurar(self):
        """Consultórios (número limitado) e tabela de procedimentos."""
        self.consultorios.adicionar(1, "Dra. Helena Prado")
        self.consultorios.adicionar(2, "Dr. Caio Mendes")
        self.consultorios.adicionar(3, "Dra. Lívia Torres")
        tabela = self.procedimentos
        tabela.inserir_fim(Procedimento("CONS", "Consulta clínica", 150.00))
        tabela.inserir_fim(Procedimento("EMER", "Consulta de emergência", 280.00))
        tabela.inserir_fim(Procedimento("VACI", "Aplicação de vacina", 40.00))
        tabela.inserir_fim(Procedimento("CURA", "Curativo", 60.00))
        tabela.inserir_fim(Procedimento("SANG", "Exame de sangue", 120.00))
        tabela.inserir_fim(Procedimento("RAIO", "Raio-X", 180.00))
        tabela.inserir_fim(Procedimento("ULTR", "Ultrassom", 220.00))
        tabela.inserir_fim(Procedimento("SUTU", "Sutura", 250.00))
        tabela.inserir_fim(Procedimento("FLUI", "Fluidoterapia", 130.00))
        tabela.inserir_fim(Procedimento("NEBU", "Nebulização", 70.00))

    def buscar_procedimento(self, codigo):
        procedimento = self.procedimentos.buscar(lambda p: p.codigo == codigo)
        if procedimento is None:
            raise ErroClinica("Procedimento não encontrado.")
        return procedimento

    # ================================================ tutores e animais
    def remover_tutor(self, cpf):
        tutor = self.cadastro.exigir_tutor(cpf)
        if self.espera.tutor_esta_esperando(tutor.cpf):
            raise ErroClinica("Tutor tem animal na espera: não pode ser removido.")
        if self.prontuarios.tutor_em_atendimento(tutor.cpf):
            raise ErroClinica("Tutor tem prontuário aberto: não pode ser removido.")
        return self.cadastro.remover_tutor(cpf)

    def remover_animal(self, cpf, nome_animal):
        tutor = self.cadastro.exigir_tutor(cpf)
        if self.espera.esta_esperando(tutor.cpf, nome_animal):
            raise ErroClinica("Animal está na espera: não pode ser removido.")
        if self.prontuarios.animal_em_atendimento(tutor.cpf, nome_animal):
            raise ErroClinica("Animal tem prontuário aberto: não pode ser removido.")
        return self.cadastro.remover_animal(cpf, nome_animal)

    # ============================================= 1. chegada e espera
    def registrar_chegada(self, cpf, nome_animal, queixa, emergencia):
        tutor = self.cadastro.exigir_tutor(cpf)
        animal = self.cadastro.buscar_animal(cpf, nome_animal)
        if animal is None:
            raise ErroClinica("Animal não cadastrado para este tutor.")
        queixa = texto_obrigatorio(queixa, "a queixa relatada")
        if self.espera.esta_esperando(tutor.cpf, animal.nome):
            raise ErroClinica("Este animal já está na espera.")
        if self.prontuarios.animal_em_atendimento(tutor.cpf, animal.nome):
            raise ErroClinica("Este animal já está em atendimento.")
        ficha = FichaEspera(animal.nome, tutor.nome, tutor.cpf, self.agora(),
                            queixa, bool(emergencia))
        self.espera.registrar_chegada(ficha)
        return ficha

    def proximo_da_espera(self):
        """Quem o sistema indica para o próximo consultório livre."""
        return self.espera.proximo()

    # ================================== 2. chamada e abertura do prontuário
    def chamar_proximo(self):
        sala = self.consultorios.primeiro_livre()
        if sala is None:
            raise ErroClinica("Todos os consultórios estão ocupados.")
        ficha = self.espera.chamar_proximo()
        prontuario = self.prontuarios.abrir(
            ficha.animal, ficha.tutor, ficha.cpf_tutor, sala.veterinario,
            sala.numero, self.agora(), ficha.queixa, ficha.emergencia,
        )
        sala.prontuario = prontuario.numero
        codigo = "EMER" if ficha.emergencia else "CONS"
        prontuario.incluir_procedimento(self.buscar_procedimento(codigo))
        return prontuario

    # ====================================================== 3. diagnóstico
    def marcar_diagnostico(self, numero, nome_ou_codigo, alterado=True):
        prontuario = self.prontuarios.exigir_aberto(numero)
        if prontuario.teve_alta():
            raise ErroClinica("Animal já teve alta: diagnóstico encerrado.")
        estado = ALTERADO if alterado else SAUDAVEL
        return prontuario.diagnostico.marcar(nome_ou_codigo, estado)

    # ================================= 4. medicamentos e procedimentos
    def adicionar_medicamento(self, numero, codigo, quantidade):
        """Inclui no prontuário já com a baixa no estoque (lote mais antigo)."""
        prontuario = self.prontuarios.exigir_aberto(numero)
        produto = self.estoque.exigir_produto(codigo)
        baixas = self.estoque.baixar(
            codigo, quantidade, self.agora(), "Prontuário nº %d" % numero
        )
        return prontuario.incluir_medicamento(
            produto.codigo, produto.nome, int(quantidade), baixas
        )

    def adicionar_procedimento(self, numero, codigo):
        prontuario = self.prontuarios.exigir_aberto(numero)
        return prontuario.incluir_procedimento(self.buscar_procedimento(codigo))

    def remover_item(self, numero, sequencia):
        """Remove medicamento (com estorno ao estoque) ou procedimento."""
        prontuario = self.prontuarios.exigir_aberto(numero)
        item = prontuario.retirar_item(sequencia)
        self._estornar_se_medicamento(numero, item)
        return item

    def desfazer_ultima_inclusao(self, numero):
        """Usa a pilha do prontuário: desfaz a inclusão mais recente."""
        prontuario = self.prontuarios.exigir_aberto(numero)
        item = prontuario.desempilhar_ultima_inclusao()
        prontuario.retirar_item(item.sequencia)
        self._estornar_se_medicamento(numero, item)
        return item

    def _estornar_se_medicamento(self, numero, item):
        if isinstance(item, ItemMedicamento):
            self.estoque.estornar(
                item.baixas, self.agora(),
                "Removido do prontuário nº %d" % numero,
            )

    # ============================== 5. alta, fechamento e pagamento
    def dar_alta(self, numero):
        """Dá alta e libera o consultório.

        Devolve a ficha do próximo animal indicado para o consultório
        que acabou de ficar livre (ou ``None`` se a espera está vazia).
        """
        prontuario = self.prontuarios.exigir_aberto(numero)
        if prontuario.teve_alta():
            raise ErroClinica("Este animal já recebeu alta.")
        prontuario.data_alta = self.agora()
        self.consultorios.liberar(numero)
        return self.espera.proximo()

    def fechar_prontuario(self, numero, pagador, forma, parcelas=1):
        """Fecha o prontuário: registra o consumo e o pagamento."""
        prontuario = self.prontuarios.exigir_aberto(numero)
        if not prontuario.teve_alta():
            raise ErroClinica(
                "O prontuário só pode ser fechado depois que o animal receber alta."
            )
        self.pagamentos.validar(pagador, forma, parcelas)
        momento = self.agora()
        self.consumo.registrar_prontuario(prontuario, momento)
        pagamento = self.pagamentos.registrar(
            pagador, prontuario, forma, parcelas, momento
        )
        prontuario.data_fechamento = momento
        prontuario.inclusoes.limpar()  # fechado: nada mais a desfazer
        self.prontuarios.arquivar(prontuario)
        return pagamento

    # ============================================================ estoque
    def descartar_vencidos(self):
        return self.estoque.descartar_vencidos(self.agora())
