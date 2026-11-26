"""Dados de exemplo, carregados na primeira execução (banco vazio).

Todos os nomes e CPFs são fictícios. As datas dos lotes são relativas
ao dia de hoje, para que sempre exista um lote vencido e um produto
abaixo do mínimo na demonstração.
"""

from datetime import timedelta


def carregar_exemplo(clinica):
    _tutores(clinica.cadastro)
    _estoque(clinica.estoque, clinica.agora())


def _tutores(cadastro):
    cadastro.cadastrar_tutor("Fernando Manesco", "12345678909", "(19) 90000-0001")
    cadastro.cadastrar_animal("12345678909", "Julhy", "Cão", "Shih Tzu", 6)
    cadastro.cadastrar_animal("12345678909", "Pipoca", "Gato", "Siamês", 3)

    cadastro.cadastrar_tutor("Marina Duarte", "11144477735", "(19) 90000-0002")
    cadastro.cadastrar_animal("11144477735", "Thor", "Cão", "Labrador", 4)

    cadastro.cadastrar_tutor("Rafael Antunes", "22255588846", "(19) 90000-0003")
    cadastro.cadastrar_animal("22255588846", "Mel", "Cão", "Vira-lata", 9)
    cadastro.cadastrar_animal("22255588846", "Nina", "Gato", "Persa", 2)

    cadastro.cadastrar_tutor("Beatriz Lacerda", "33366699957", "(19) 90000-0004")
    cadastro.cadastrar_animal("33366699957", "Bolt", "Cão", "Border Collie", 5)

    cadastro.cadastrar_tutor("Otávio Sampaio", "44477700068", "(19) 90000-0005")
    cadastro.cadastrar_animal("44477700068", "Luna", "Gato", "Sem raça definida", 1)
    cadastro.cadastrar_animal("44477700068", "Kiwi", "Ave", "Calopsita", 2)


def _estoque(estoque, agora):
    hoje = agora.date()

    def dias(quantidade):
        return hoje + timedelta(days=quantidade)

    def lote(codigo, fornecedor, compra, venda, comprado, validade, quantidade):
        estoque.entrada_lote(codigo, fornecedor, compra, venda, dias(comprado),
                             None if validade is None else dias(validade),
                             quantidade, agora)

    estoque.cadastrar_produto("ANT-001", "Amoxicilina 250 mg (antibiótico)", "Medicamento", 10)
    lote("ANT-001", "VetFarma Distribuidora", 2.10, 4.50, -120, 300, 8)
    lote("ANT-001", "Agropet Atacado", 2.40, 5.00, -20, 500, 30)

    estoque.cadastrar_produto("VER-001", "Vermífugo oral", "Medicamento", 8)
    lote("VER-001", "VetFarma Distribuidora", 6.00, 14.00, -90, 400, 20)

    estoque.cadastrar_produto("ANL-001", "Dipirona gotas (analgésico)", "Medicamento", 5)
    lote("ANL-001", "Agropet Atacado", 3.50, 9.00, -60, 350, 12)

    # fica abaixo do mínimo: gera alerta
    estoque.cadastrar_produto("AIN-001", "Meloxicam 0,5 mg (anti-inflamatório)", "Medicamento", 6)
    lote("AIN-001", "VetFarma Distribuidora", 4.20, 11.00, -45, 280, 4)

    # o primeiro lote está vencido: será descartado e registrado como perda
    estoque.cadastrar_produto("VAC-001", "Vacina antirrábica", "Vacina", 5)
    lote("VAC-001", "BioVet Imunizantes", 18.00, 45.00, -300, -5, 6)
    lote("VAC-001", "BioVet Imunizantes", 19.50, 48.00, -30, 330, 15)

    estoque.cadastrar_produto("VAC-002", "Vacina V10", "Vacina", 5)
    lote("VAC-002", "BioVet Imunizantes", 32.00, 80.00, -40, 320, 10)

    estoque.cadastrar_produto("MAT-001", "Atadura de crepom", "Material", 10)
    lote("MAT-001", "Hospitalar Rio Claro", 1.20, 3.00, -150, None, 40)

    estoque.cadastrar_produto("MAT-002", "Soro fisiológico 500 ml", "Material", 6)
    lote("MAT-002", "Hospitalar Rio Claro", 5.50, 12.00, -25, 600, 12)
