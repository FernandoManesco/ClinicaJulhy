"""Gera o logotipo e prepara a foto da Julhy (pasta assets/).

Só é preciso rodar de novo se quiser mudar o desenho. Requer Pillow
(pip install pillow); o sistema em si NÃO precisa de Pillow, pois o
Tkinter abre PNG nativamente.

Uso:  python ferramentas/gerar_imagens.py [foto_original.jpg]
"""

import os
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ASSETS = os.path.join(RAIZ, "assets")

PETROLEO = (15, 76, 92)
PETROLEO_ESCURO = (10, 54, 66)
CREME = (250, 247, 242)
BRANCO = (255, 255, 255)
CARAMELO = (203, 142, 84)
CARAMELO_ESCURO = (150, 96, 52)
CORAL = (232, 93, 117)
CORAL_ESCURO = (196, 62, 88)
PRETO = (38, 32, 30)

ESCALA = 4  # desenha grande e reduz: bordas suaves


def _fonte(nome, tamanho):
    for pasta in ("/usr/share/fonts/truetype/google-fonts",
                  "C:/Windows/Fonts", "/Library/Fonts"):
        caminho = os.path.join(pasta, nome)
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def desenhar_marca(lado):
    """Rosto de uma cachorrinha branca e caramelo com lacinho coral."""
    n = lado * ESCALA
    img = Image.new("RGBA", (n, n), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def e(x0, y0, x1, y1, cor):  # elipse em coordenadas 0..100
        d.ellipse([x0 * n / 100, y0 * n / 100, x1 * n / 100, y1 * n / 100], fill=cor)

    def p(pontos, cor):
        d.polygon([(x * n / 100, y * n / 100) for x, y in pontos], fill=cor)

    e(0, 0, 100, 100, PETROLEO)
    e(4, 4, 96, 96, PETROLEO_ESCURO)
    e(6, 6, 94, 94, PETROLEO)

    # orelhas caídas
    e(13, 30, 40, 80, CARAMELO_ESCURO)
    e(60, 30, 87, 80, CARAMELO_ESCURO)
    e(16, 31, 39, 74, CARAMELO)
    e(61, 31, 84, 74, CARAMELO)
    # cabeça e topete
    e(26, 22, 74, 76, BRANCO)
    e(34, 16, 66, 44, BRANCO)
    # bochechas / bigode
    e(27, 50, 53, 82, CREME)
    e(47, 50, 73, 82, CREME)
    e(38, 60, 62, 86, BRANCO)
    # olhos
    e(35, 42, 45, 52, PRETO)
    e(55, 42, 65, 52, PRETO)
    e(37.5, 43.5, 40.5, 46.5, BRANCO)
    e(57.5, 43.5, 60.5, 46.5, BRANCO)
    # focinho
    e(44, 54, 56, 63, PRETO)
    e(46.5, 55.5, 50, 58, (95, 85, 82))
    d.line([(50 * n / 100, 63 * n / 100), (50 * n / 100, 68 * n / 100)],
           fill=PRETO, width=max(2, n // 90))
    d.arc([43 * n / 100, 62 * n / 100, 50 * n / 100, 71 * n / 100], 20, 160,
          fill=PRETO, width=max(2, n // 90))
    d.arc([50 * n / 100, 62 * n / 100, 57 * n / 100, 71 * n / 100], 20, 160,
          fill=PRETO, width=max(2, n // 90))
    # lacinho na orelha
    p([(24, 22), (36, 29), (24, 37)], CORAL)
    p([(48, 22), (36, 29), (48, 37)], CORAL)
    p([(26, 25), (36, 29), (26, 34)], CORAL_ESCURO)
    p([(46, 25), (36, 29), (46, 34)], CORAL_ESCURO)
    e(32, 25.5, 40, 33.5, CORAL)
    # cruz veterinária
    e(68, 68, 92, 92, CREME)
    e(70, 70, 90, 90, CORAL)
    d.rounded_rectangle([77.5 * n / 100, 73 * n / 100, 82.5 * n / 100, 87 * n / 100],
                        radius=n // 100, fill=BRANCO)
    d.rounded_rectangle([73 * n / 100, 77.5 * n / 100, 87 * n / 100, 82.5 * n / 100],
                        radius=n // 100, fill=BRANCO)

    return img.resize((lado, lado), Image.LANCZOS)


def desenhar_logo_horizontal(altura, fundo, cor_nome, cor_lema):
    """Marca + nome 'Clínica Julhy' + lema, em uma faixa horizontal."""
    marca = desenhar_marca(altura)
    fonte_nome = _fonte("Poppins-Bold.ttf", int(altura * 0.34))
    fonte_lema = _fonte("Poppins-Regular.ttf", int(altura * 0.14))
    largura = int(altura * 4.1)
    img = Image.new("RGBA", (largura, altura), fundo)
    img.alpha_composite(marca, (0, 0))
    d = ImageDraw.Draw(img)
    x = int(altura * 1.18)
    d.text((x, int(altura * 0.13)), "Clínica Julhy", font=fonte_nome, fill=cor_nome)
    d.text((x + 2, int(altura * 0.64)), "cuidado veterinário com carinho",
           font=fonte_lema, fill=cor_lema)
    return img


def preparar_foto(origem):
    """Recorta a foto em quadrado, com a Julhy centralizada, e salva PNG."""
    foto = ImageOps.exif_transpose(Image.open(origem)).convert("RGB")
    largura, altura = foto.size
    lado = int(largura * 0.89)
    esquerda = int(largura * 0.09)
    topo = int(altura * 0.30)
    if esquerda + lado > largura:
        esquerda = largura - lado
    quadro = foto.crop((esquerda, topo, esquerda + lado, topo + lado))
    quadro.resize((230, 230), Image.LANCZOS).save(
        os.path.join(ASSETS, "julhy.png"), optimize=True)


def main():
    os.makedirs(ASSETS, exist_ok=True)
    desenhar_marca(512).save(os.path.join(ASSETS, "logo.png"))
    desenhar_marca(96).save(os.path.join(ASSETS, "logo_96.png"))
    desenhar_marca(64).save(os.path.join(ASSETS, "icone.png"))
    desenhar_marca(256).save(os.path.join(ASSETS, "icone.ico"),
                             sizes=[(16, 16), (32, 32), (48, 48), (256, 256)])
    desenhar_logo_horizontal(58, PETROLEO + (255,), BRANCO, (190, 220, 226)).save(
        os.path.join(ASSETS, "logo_lateral.png"))
    desenhar_logo_horizontal(120, BRANCO + (255,), PETROLEO, (90, 110, 116)).save(
        os.path.join(ASSETS, "logo_horizontal.png"))
    if len(sys.argv) > 1:
        preparar_foto(sys.argv[1])
    print("Imagens geradas em", ASSETS)


if __name__ == "__main__":
    main()
