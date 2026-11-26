"""Testes das regras da clínica. Rodar: python -m unittest discover -s testes"""

import os
import sys
import unittest
from datetime import datetime, timedelta

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from clinica import Clinica, ErroClinica
from clinica.dados_iniciais import carregar_exemplo
from clinica.diagnostico import ALTERADO, SAUDAVEL, ArvoreDiagnostico
from clinica.pagamento import CARTAO, DINHEIRO, PIX
from clinica.simulacao import simular

AGORA = datetime(2026, 11, 26, 9, 0)


def nova_clinica(com_exemplo=True):
    clinica = Clinica(relogio=lambda: AGORA)
    if com_exemplo:
        carregar_exemplo(clinica)
    return clinica


def nomes(estrutura):
    return ",".join(item.animal for item in estrutura)


def quantidades(produto):
    return ",".join(str(lote.quantidade) for lote in produto.lotes)


class TesteCadastro(unittest.TestCase):
    def test_tutor_com_varios_animais(self):
        clinica = nova_clinica(False)
        cadastro = clinica.cadastro
        cadastro.cadastrar_tutor("Ana", "529.982.247-25", "1")
        for nome in ("Rex", "Mia", "Bob", "Lua"):
            cadastro.cadastrar_animal("52998224725", nome, "Cão", "SRD", 2)
        self.assertEqual(cadastro.buscar_tutor("52998224725").animais.tamanho(), 4)
        self.assertEqual(cadastro.buscar_animal("529.982.247-25", "mia").nome, "Mia")
        self.assertIsNone(cadastro.buscar_animal("52998224725", "Tom"))
        cadastro.remover_animal("52998224725", "Bob")
        self.assertIsNone(cadastro.buscar_animal("52998224725", "Bob"))
        cadastro.remover_tutor("52998224725")
        self.assertIsNone(cadastro.buscar_tutor("52998224725"))

    def test_validacoes(self):
        cadastro = nova_clinica(False).cadastro
        cadastro.cadastrar_tutor("Ana", "52998224725", "1")
        with self.assertRaises(ErroClinica):
            cadastro.cadastrar_tutor("Outra", "52998224725", "2")  # CPF repetido
        with self.assertRaises(ErroClinica):
            cadastro.cadastrar_tutor("Curto", "123", "2")
        cadastro.cadastrar_animal("52998224725", "Rex", "Cão", "SRD", 2)
        with self.assertRaises(ErroClinica):
            cadastro.cadastrar_animal("52998224725", "rex", "Cão", "SRD", 2)
        with self.assertRaises(ErroClinica):
            cadastro.cadastrar_animal("00000000000", "Rex", "Cão", "SRD", 2)

    def test_nao_remove_quem_esta_na_espera(self):
        clinica = nova_clinica()
        clinica.registrar_chegada("11144477735", "Thor", "Tosse", False)
        with self.assertRaises(ErroClinica):
            clinica.remover_animal("11144477735", "Thor")
        with self.assertRaises(ErroClinica):
            clinica.remover_tutor("11144477735")


class TesteAtendimento(unittest.TestCase):
    def test_emergencia_passa_na_frente_respeitando_chegada(self):
        clinica = nova_clinica()
        clinica.registrar_chegada("11144477735", "Thor", "Apetite", False)
        clinica.registrar_chegada("22255588846", "Mel", "Atropelamento", True)
        clinica.registrar_chegada("33366699957", "Bolt", "Pata", False)
        clinica.registrar_chegada("12345678909", "Julhy", "Intoxicação", True)
        self.assertEqual(clinica.proximo_da_espera().animal, "Mel")
        ordem = ""
        for _ in range(3):
            ordem += clinica.chamar_proximo().animal + ","
        self.assertEqual(ordem, "Mel,Julhy,Thor,")
        with self.assertRaises(ErroClinica):  # 3 consultórios ocupados
            clinica.chamar_proximo()
        self.assertEqual(nomes(clinica.espera.normais), "Bolt")

    def test_alta_libera_consultorio_e_indica_proximo(self):
        clinica = nova_clinica()
        for cpf, animal in (("11144477735", "Thor"), ("22255588846", "Mel"),
                            ("33366699957", "Bolt"), ("44477700068", "Luna")):
            clinica.registrar_chegada(cpf, animal, "Queixa", False)
        primeiro = clinica.chamar_proximo()
        clinica.chamar_proximo()
        clinica.chamar_proximo()
        self.assertEqual(clinica.consultorios.livres(), 0)
        indicado = clinica.dar_alta(primeiro.numero)
        self.assertEqual(indicado.animal, "Luna")
        self.assertEqual(clinica.consultorios.livres(), 1)
        novo = clinica.chamar_proximo()
        self.assertEqual(novo.animal, "Luna")
        self.assertEqual(novo.consultorio, primeiro.consultorio)

    def test_nao_entra_duas_vezes(self):
        clinica = nova_clinica()
        clinica.registrar_chegada("11144477735", "Thor", "Tosse", False)
        with self.assertRaises(ErroClinica):
            clinica.registrar_chegada("11144477735", "Thor", "Tosse", True)
        with self.assertRaises(ErroClinica):
            clinica.registrar_chegada("11144477735", "Inexistente", "x", False)


class TesteDiagnostico(unittest.TestCase):
    def test_pre_ordem_indentada(self):
        texto = ArvoreDiagnostico().exibir_indentado().splitlines()
        self.assertEqual(texto[0], "Animal")
        self.assertEqual(texto[1], "  Sistema digestório")
        self.assertEqual(texto[2], "    Boca")
        self.assertEqual(texto[3], "      Dentes [DIG-01]")
        self.assertEqual(texto[-1], "    Unhas [PEL-02]")

    def test_marcar_propaga_para_os_ancestrais(self):
        arvore = ArvoreDiagnostico()
        arvore.marcar("Dentes")
        arvore.marcar("PEL-01")
        self.assertEqual(arvore.buscar_no("Boca").valor.estado, ALTERADO)
        self.assertEqual(arvore.buscar_no("Sistema digestório").valor.estado, ALTERADO)
        self.assertEqual(arvore.buscar_no("Animal").valor.estado, ALTERADO)
        self.assertEqual(arvore.buscar_no("Pulmões").valor.estado, SAUDAVEL)
        self.assertEqual(arvore.alterados().tamanho(), 2)
        arvore.marcar("Dentes", SAUDAVEL)
        self.assertEqual(arvore.buscar_no("Sistema digestório").valor.estado, SAUDAVEL)
        self.assertEqual(arvore.buscar_no("Animal").valor.estado, ALTERADO)  # pelos
        arvore.marcar("Pele", SAUDAVEL)  # limpa o que está abaixo
        self.assertEqual(arvore.alterados().tamanho(), 0)
        self.assertEqual(arvore.buscar_no("Animal").valor.estado, SAUDAVEL)
        with self.assertRaises(ErroClinica):
            arvore.marcar("Asas")

    def test_so_folhas_tem_codigo(self):
        for _nivel, no in ArvoreDiagnostico().percurso():
            self.assertEqual(no.eh_folha(), no.valor.codigo is not None)


class TesteEstoque(unittest.TestCase):
    def test_baixa_consome_lote_mais_antigo(self):
        clinica = nova_clinica()
        estoque = clinica.estoque
        produto = estoque.exigir_produto("ANT-001")
        self.assertEqual(quantidades(produto), "8,30")
        baixas = estoque.baixar("ANT-001", 10, AGORA)
        self.assertEqual(baixas.tamanho(), 2)
        self.assertEqual(baixas.obter(0).quantidade, 8)   # esgota o antigo
        self.assertEqual(baixas.obter(1).quantidade, 2)   # completa no novo
        self.assertAlmostEqual(baixas.obter(0).preco_venda, 4.50)
        self.assertAlmostEqual(baixas.obter(1).preco_venda, 5.00)
        self.assertEqual(quantidades(produto), "28")
        with self.assertRaises(ErroClinica):
            estoque.baixar("ANT-001", 29, AGORA)

    def test_estorno_devolve_lote_esgotado_para_a_frente(self):
        estoque = nova_clinica().estoque
        produto = estoque.exigir_produto("ANT-001")
        baixas = estoque.baixar("ANT-001", 10, AGORA)
        estoque.estornar(baixas, AGORA)
        self.assertEqual(quantidades(produto), "8,30")
        self.assertEqual(produto.lotes.frente().numero, 1)

    def test_vencidos_viram_perda(self):
        estoque = nova_clinica().estoque
        vacina = estoque.exigir_produto("VAC-001")
        self.assertEqual(quantidades(vacina), "6,15")
        perdas = estoque.descartar_vencidos(AGORA)
        self.assertEqual(perdas.tamanho(), 1)
        self.assertEqual(quantidades(vacina), "15")
        self.assertEqual(estoque.perdas().tamanho(), 1)
        self.assertAlmostEqual(estoque.valor_das_perdas(), 6 * 18.00)
        self.assertEqual(estoque.descartar_vencidos(AGORA).tamanho(), 0)

    def test_baixa_nunca_usa_lote_vencido(self):
        estoque = nova_clinica().estoque
        baixas = estoque.baixar("VAC-001", 1, AGORA)
        self.assertEqual(baixas.obter(0).numero_lote, 7)  # o lote válido
        self.assertEqual(estoque.perdas().tamanho(), 1)

    def test_ajuste_e_alerta(self):
        estoque = nova_clinica().estoque
        alertas = ",".join(p.codigo for p in estoque.alertas())
        self.assertEqual(alertas, "AIN-001")
        produto = estoque.exigir_produto("AIN-001")
        numero = produto.lotes.frente().numero
        estoque.ajustar_quantidade("AIN-001", numero, 20, AGORA, "Contagem")
        self.assertEqual(estoque.alertas().tamanho(), 0)
        estoque.ajustar_quantidade("AIN-001", numero, 0, AGORA)
        self.assertTrue(produto.lotes.esta_vazia())
        self.assertEqual(estoque.alertas().tamanho(), 1)

    def test_lote_fora_de_ordem_e_recusado(self):
        estoque = nova_clinica().estoque
        with self.assertRaises(ErroClinica):
            estoque.entrada_lote("ANT-001", "X", 1, 2,
                                 AGORA.date() - timedelta(days=200),
                                 None, 5, AGORA)


class TesteProntuarioEPagamento(unittest.TestCase):
    def abrir(self, clinica):
        clinica.registrar_chegada("12345678909", "Julhy", "Vômito", False)
        return clinica.chamar_proximo()

    def test_itens_estorno_e_pilha(self):
        clinica = nova_clinica()
        prontuario = self.abrir(clinica)
        numero = prontuario.numero
        self.assertEqual(prontuario.procedimentos.tamanho(), 1)  # consulta
        produto = clinica.estoque.exigir_produto("VER-001")
        item = clinica.adicionar_medicamento(numero, "VER-001", 3)
        self.assertEqual(produto.quantidade_total(), 17)
        clinica.remover_item(numero, item.sequencia)
        self.assertEqual(produto.quantidade_total(), 20)
        clinica.adicionar_procedimento(numero, "SANG")
        clinica.adicionar_medicamento(numero, "VER-001", 5)
        desfeito = clinica.desfazer_ultima_inclusao(numero)   # o vermífugo
        self.assertEqual(desfeito.codigo, "VER-001")
        self.assertEqual(produto.quantidade_total(), 20)
        desfeito = clinica.desfazer_ultima_inclusao(numero)   # o exame
        self.assertEqual(desfeito.codigo, "SANG")
        self.assertEqual(prontuario.procedimentos.tamanho(), 1)
        self.assertEqual(prontuario.medicamentos.tamanho(), 0)

    def test_so_fecha_depois_da_alta(self):
        clinica = nova_clinica()
        numero = self.abrir(clinica).numero
        with self.assertRaises(ErroClinica):
            clinica.fechar_prontuario(numero, "Fernando", PIX)
        clinica.dar_alta(numero)
        clinica.fechar_prontuario(numero, "Fernando", PIX)
        self.assertIsNone(clinica.prontuarios.buscar_aberto(numero))
        self.assertTrue(clinica.prontuarios.buscar(numero).esta_fechado())
        with self.assertRaises(ErroClinica):
            clinica.adicionar_procedimento(numero, "CURA")

    def test_pagamento_e_consumo(self):
        clinica = nova_clinica()
        prontuario = self.abrir(clinica)
        numero = prontuario.numero
        clinica.marcar_diagnostico(numero, "Estômago")
        clinica.adicionar_medicamento(numero, "ANT-001", 10)  # 8x4,50 + 2x5,00
        clinica.adicionar_procedimento(numero, "CURA")        # 60
        clinica.dar_alta(numero)
        with self.assertRaises(ErroClinica):
            clinica.fechar_prontuario(numero, "Fernando", CARTAO, 13)
        with self.assertRaises(ErroClinica):
            clinica.fechar_prontuario(numero, "", PIX)
        pagamento = clinica.fechar_prontuario(numero, "Fernando", CARTAO, 4)
        self.assertAlmostEqual(pagamento.valor_medicamentos, 46.00)
        self.assertAlmostEqual(pagamento.valor_procedimentos, 210.00)
        self.assertAlmostEqual(pagamento.valor_total, 256.00)
        self.assertAlmostEqual(pagamento.valor_da_parcela(), 64.00)
        self.assertEqual(pagamento.descricao_forma(), "Cartão em 4x")
        consumo = clinica.consumo.do_animal("12345678909", "Julhy")
        self.assertEqual(consumo.tamanho(), 2)  # dois lotes tocados
        self.assertAlmostEqual(clinica.consumo.valor_do_prontuario(numero), 46.00)
        self.assertEqual(clinica.consumo.do_tutor("11144477735").tamanho(), 0)
        for linha in clinica.consumo.conferir(clinica.pagamentos):
            self.assertTrue(linha.confere())
        self.assertAlmostEqual(clinica.pagamentos.total_recebido(), 256.00)

    def test_dinheiro_e_pix_nao_parcelam(self):
        clinica = nova_clinica()
        numero = self.abrir(clinica).numero
        clinica.dar_alta(numero)
        pagamento = clinica.fechar_prontuario(numero, "Fernando", DINHEIRO, 5)
        self.assertEqual(pagamento.parcelas, 1)


class TesteSimulacao(unittest.TestCase):
    def test_simulacao_completa_roda(self):
        linhas = []
        clinica = simular(linhas.append)
        self.assertTrue(any("CONFERE" in linha for linha in linhas))
        self.assertEqual(clinica.pagamentos.registros.tamanho(), 1)
        self.assertEqual(clinica.prontuarios.fechados.tamanho(), 1)


if __name__ == "__main__":
    unittest.main()
