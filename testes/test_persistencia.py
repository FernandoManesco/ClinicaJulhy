"""Teste de gravar e recarregar: o estado volta idêntico."""

import os
import sys
import tempfile
import unittest
from datetime import datetime

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clinica import Clinica
from clinica.dados_iniciais import carregar_exemplo
from clinica.pagamento import PIX
from persistencia import Banco

AGORA = datetime(2026, 11, 26, 9, 0)


def retrato(clinica):
    """Texto com todo o estado, na ordem das estruturas."""
    t = ""
    for tutor in clinica.cadastro.tutores:
        t += "T %s %s %s\n" % (tutor.nome, tutor.cpf, tutor.telefone)
        for a in tutor.animais:
            t += " A %s %s %s %d\n" % (a.nome, a.especie, a.raca, a.idade)
    for fila in (clinica.espera.emergencias, clinica.espera.normais):
        for f in fila:
            t += "E %s %s %s %s %s\n" % (f.animal, f.tutor, f.chegada, f.queixa,
                                         f.emergencia)
    for sala in clinica.consultorios.salas:
        t += "C %d %s\n" % (sala.numero, sala.prontuario)
    for produto in clinica.estoque.produtos:
        t += "P %s %s %s %d\n" % (produto.codigo, produto.nome, produto.tipo,
                                  produto.minimo)
        for l in produto.lotes:
            t += " L %d %s %.2f %.2f %s %s %d\n" % (
                l.numero, l.fornecedor, l.preco_compra, l.preco_venda,
                l.data_compra, l.validade, l.quantidade)
    for m in clinica.estoque.movimentos:
        t += "M %s %s %s %s %d %.2f %s\n" % (
            m.data_hora, m.tipo, m.codigo, m.numero_lote, m.quantidade,
            m.valor, m.observacao)
    for lista in (clinica.prontuarios.abertos, clinica.prontuarios.fechados):
        for p in lista:
            t += "R %d %s %s %s %s %s %s %s %d\n" % (
                p.numero, p.animal, p.veterinario, p.consultorio, p.abertura,
                p.data_alta, p.data_fechamento, p.emergencia,
                p.proxima_sequencia)
            for i in p.medicamentos:
                t += " RM %d %s %d %.2f\n" % (i.sequencia, i.codigo,
                                              i.quantidade, i.valor())
                for b in i.baixas:
                    t += "  B %d %d %.2f %s\n" % (b.numero_lote, b.quantidade,
                                                  b.preco_venda, b.validade)
            for i in p.procedimentos:
                t += " RP %d %s %.2f\n" % (i.sequencia, i.nome, i.valor())
            t += p.diagnostico.exibir_indentado()
            t += " pilha:" + ",".join(str(i.sequencia) for i in p.inclusoes) + "\n"
    for g in clinica.pagamentos.registros:
        t += "G %d %s %d %s %d %.2f %s\n" % (
            g.numero, g.pagador, g.numero_prontuario, g.forma, g.parcelas,
            g.valor_total, g.data_hora)
    for r in clinica.consumo.registros:
        t += "U %d %s %s %d %.2f\n" % (r.numero_prontuario, r.animal, r.codigo,
                                       r.quantidade, r.valor())
    t += "N %d %d %d\n" % (clinica.estoque.proximo_lote,
                           clinica.prontuarios.proximo_numero,
                           clinica.pagamentos.proximo_numero)
    return t


class TestePersistencia(unittest.TestCase):
    def test_ida_e_volta(self):
        clinica = Clinica(relogio=lambda: AGORA)
        carregar_exemplo(clinica)
        clinica.descartar_vencidos()
        clinica.registrar_chegada("11144477735", "Thor", "Apetite", False)
        clinica.registrar_chegada("22255588846", "Mel", "Vômito", False)
        clinica.registrar_chegada("33366699957", "Bolt", "Pata", False)
        clinica.registrar_chegada("12345678909", "Julhy", "Intoxicação", True)
        clinica.registrar_chegada("44477700068", "Luna", "Atropelamento", True)
        julhy = clinica.chamar_proximo()
        luna = clinica.chamar_proximo()
        clinica.marcar_diagnostico(julhy.numero, "Estômago")
        clinica.adicionar_medicamento(julhy.numero, "ANT-001", 10)
        clinica.adicionar_procedimento(julhy.numero, "SANG")
        clinica.adicionar_medicamento(julhy.numero, "MAT-002", 1)
        clinica.dar_alta(julhy.numero)
        clinica.fechar_prontuario(julhy.numero, "Fernando", PIX)
        clinica.marcar_diagnostico(luna.numero, "LOC-03")
        clinica.adicionar_procedimento(luna.numero, "RAIO")
        clinica.adicionar_medicamento(luna.numero, "ANL-001", 2)
        clinica.adicionar_procedimento(luna.numero, "SUTU")

        with tempfile.TemporaryDirectory() as pasta:
            caminho = os.path.join(pasta, "dados", "teste.db")
            banco = Banco(caminho)
            self.assertTrue(banco.esta_vazio())
            banco.salvar(clinica)
            banco.salvar(clinica)  # salvar duas vezes não duplica nada
            banco.fechar()

            banco = Banco(caminho)
            self.assertFalse(banco.esta_vazio())
            recarregada = Clinica(relogio=lambda: AGORA)
            banco.carregar(recarregada)
            banco.fechar()

        self.assertEqual(retrato(recarregada), retrato(clinica))
        # a clínica recarregada continua funcionando de onde parou
        self.assertEqual(recarregada.proximo_da_espera().animal, "Thor")
        desfeito = recarregada.desfazer_ultima_inclusao(luna.numero)
        self.assertEqual(desfeito.nome, "Sutura")
        desfeito = recarregada.desfazer_ultima_inclusao(luna.numero)
        self.assertEqual(desfeito.codigo, "ANL-001")
        self.assertEqual(
            recarregada.estoque.exigir_produto("ANL-001").quantidade_total(), 12)


if __name__ == "__main__":
    unittest.main()
