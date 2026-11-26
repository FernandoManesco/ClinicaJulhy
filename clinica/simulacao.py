"""Simulação de um atendimento completo (os 5 passos do enunciado).

Roda em uma clínica só de memória, com os dados de exemplo, e narra
cada passo pela função ``escrever`` recebida (print, tela, ...).
"""

from clinica.dados_iniciais import carregar_exemplo
from clinica.pagamento import CARTAO
from clinica.sistema import Clinica
from clinica.util import ErroClinica, data_hora_br, formatar_cpf, moeda


def simular(escrever):
    clinica = Clinica()
    carregar_exemplo(clinica)

    escrever("=== CLÍNICA JULHY - SIMULAÇÃO DE ATENDIMENTO COMPLETO ===")
    perdas = clinica.descartar_vencidos()
    for perda in perdas:
        escrever("Estoque: lote %d de %s descartado (%s) - perda de %s"
                 % (perda.numero_lote, perda.produto, perda.observacao,
                    moeda(perda.valor)))
    for produto in clinica.estoque.alertas():
        escrever("Alerta: %s com %d unidades (mínimo %d)"
                 % (produto.nome, produto.quantidade_total(), produto.minimo))

    escrever("")
    escrever("1) CHEGADA DOS ANIMAIS E ENTRADA NA ESPERA")
    _chegada(clinica, escrever, "11144477735", "Thor", "Falta de apetite", False)
    _chegada(clinica, escrever, "22255588846", "Mel", "Vômito", False)
    _chegada(clinica, escrever, "33366699957", "Bolt", "Ferimento na pata", False)
    _chegada(clinica, escrever, "44477700068", "Luna", "Tosse leve", False)
    _chegada(clinica, escrever, "12345678909", "Julhy",
             "Intoxicação - comeu chocolate", True)
    _mostrar_espera(clinica, escrever)

    escrever("")
    escrever("2) CHAMADA DO PRÓXIMO E ABERTURA DO PRONTUÁRIO")
    escrever("   A emergência (Julhy) chegou por último, mas é chamada primeiro.")
    julhy = None
    for _ in range(3):
        prontuario = clinica.chamar_proximo()
        if julhy is None:
            julhy = prontuario
        escrever("   Consultório %d (%s): prontuário nº %d - %s, de %s%s"
                 % (prontuario.consultorio, prontuario.veterinario,
                    prontuario.numero, prontuario.animal, prontuario.tutor,
                    " [EMERGÊNCIA]" if prontuario.emergencia else ""))
    try:
        clinica.chamar_proximo()
    except ErroClinica as erro:
        escrever("   Tentativa de chamar mais um: %s" % erro)
    _mostrar_espera(clinica, escrever)

    numero = julhy.numero
    escrever("")
    escrever("3) DIAGNÓSTICO NA ÁRVORE DE SISTEMAS (prontuário nº %d)" % numero)
    clinica.marcar_diagnostico(numero, "Estômago")
    clinica.marcar_diagnostico(numero, "DIG-08")  # Fígado, pelo código
    escrever("   Marcados como Alterado: Estômago e Fígado.")
    escrever("   Árvore em pré-ordem, indentada:")
    for linha in julhy.diagnostico.exibir_indentado().splitlines():
        escrever("      " + linha)

    escrever("")
    escrever("4) MEDICAMENTOS E PROCEDIMENTOS, COM BAIXA PELO LOTE MAIS ANTIGO")
    antibiotico = clinica.estoque.exigir_produto("ANT-001")
    _mostrar_lotes(antibiotico, escrever, "Antes")
    item = clinica.adicionar_medicamento(numero, "ANT-001", 10)
    for baixa in item.baixas:
        escrever("   Baixa: %d un. do lote %d (comprado em %s) a %s"
                 % (baixa.quantidade, baixa.numero_lote,
                    baixa.data_compra.strftime("%d/%m/%Y"),
                    moeda(baixa.preco_venda)))
    _mostrar_lotes(antibiotico, escrever, "Depois")
    clinica.adicionar_medicamento(numero, "MAT-002", 1)
    clinica.adicionar_procedimento(numero, "FLUI")
    clinica.adicionar_procedimento(numero, "SANG")
    raio_x = clinica.adicionar_procedimento(numero, "RAIO")
    escrever("   Incluídos: soro, fluidoterapia, exame de sangue e raio-X.")
    clinica.remover_item(numero, raio_x.sequencia)
    escrever("   O tutor não autorizou o raio-X: procedimento removido.")
    extra = clinica.adicionar_medicamento(numero, "ANL-001", 2)
    escrever("   Incluída dipirona (2 un.) por engano...")
    clinica.desfazer_ultima_inclusao(numero)
    escrever("   ...desfeita pela pilha de inclusões (%s voltou ao estoque)."
             % extra.nome)
    _mostrar_itens(julhy, escrever)

    escrever("")
    escrever("5) ALTA, FECHAMENTO DO PRONTUÁRIO E PAGAMENTO")
    try:
        clinica.fechar_prontuario(numero, julhy.tutor, CARTAO, 3)
    except ErroClinica as erro:
        escrever("   Tentativa de fechar antes da alta: %s" % erro)
    proximo = clinica.dar_alta(numero)
    escrever("   Alta de %s. Consultório %d livre." % (julhy.animal, julhy.consultorio))
    if proximo is not None:
        escrever("   Próximo indicado automaticamente: %s (%s)"
                 % (proximo.animal, proximo.queixa))
    pagamento = clinica.fechar_prontuario(numero, julhy.tutor, CARTAO, 3)
    escrever("   Pagamento nº %d em %s: %s por %s"
             % (pagamento.numero, data_hora_br(pagamento.data_hora),
                pagamento.descricao_forma(), pagamento.pagador))
    escrever("      Medicamentos:  %s" % moeda(pagamento.valor_medicamentos))
    escrever("      Procedimentos: %s" % moeda(pagamento.valor_procedimentos))
    escrever("      Total pago:    %s (3 x %s)"
             % (moeda(pagamento.valor_total), moeda(pagamento.valor_da_parcela())))

    escrever("")
    escrever("CONTROLE DO QUE FOI CONSUMIDO")
    for registro in clinica.consumo.do_animal(julhy.cpf_tutor, julhy.animal):
        escrever("   %s (CPF %s) / %s: %d x %s, lote %d = %s"
                 % (registro.tutor, formatar_cpf(registro.cpf_tutor),
                    registro.animal, registro.quantidade, registro.produto,
                    registro.numero_lote, moeda(registro.valor())))
    for linha in clinica.consumo.conferir(clinica.pagamentos):
        escrever("   Conferência do prontuário nº %d: pago em medicamentos %s, "
                 "consumido %s -> %s"
                 % (linha.pagamento.numero_prontuario,
                    moeda(linha.pagamento.valor_medicamentos),
                    moeda(linha.valor_consumido),
                    "CONFERE" if linha.confere() else "DIVERGENTE"))
    escrever("")
    escrever("=== FIM DA SIMULAÇÃO ===")
    return clinica


def _chegada(clinica, escrever, cpf, animal, queixa, emergencia):
    ficha = clinica.registrar_chegada(cpf, animal, queixa, emergencia)
    escrever("   %s (tutor: %s) - %s%s"
             % (ficha.animal, ficha.tutor, ficha.queixa,
                " [EMERGÊNCIA]" if emergencia else ""))


def _mostrar_espera(clinica, escrever):
    nomes = ""
    for ficha in clinica.espera.emergencias:
        nomes += ficha.animal + " (emergência), "
    for ficha in clinica.espera.normais:
        nomes += ficha.animal + ", "
    escrever("   Espera agora: %s" % (nomes[:-2] if nomes else "vazia"))
    proximo = clinica.proximo_da_espera()
    if proximo is not None:
        escrever("   Próximo a ser atendido: %s" % proximo.animal)


def _mostrar_lotes(produto, escrever, momento):
    texto = ""
    for lote in produto.lotes:
        texto += "lote %d = %d un.; " % (lote.numero, lote.quantidade)
    escrever("   %s - %s: %s(total %d)"
             % (momento, produto.nome, texto, produto.quantidade_total()))


def _mostrar_itens(prontuario, escrever):
    escrever("   Prontuário nº %d ficou com:" % prontuario.numero)
    for item in prontuario.medicamentos:
        escrever("      medicamento  %d x %s = %s"
                 % (item.quantidade, item.nome, moeda(item.valor())))
    for item in prontuario.procedimentos:
        escrever("      procedimento %s = %s" % (item.nome, moeda(item.valor())))
