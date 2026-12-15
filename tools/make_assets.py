"""Gera assets/print.png e assets/demo.gif (820×460) com PIL.

Cena: caixa de tipos de chumbo à esquerda, prova do pôster da demo
("A tipografia respira") à direita. O GIF acende os tipos que compõem
TIPOGRAFIA e desloca a sombra do lettering.
"""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
SERIF = "/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf"
SERIF_R = "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"
MONO = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def fonte(caminho, tamanho):
    try:
        return ImageFont.truetype(caminho, tamanho)
    except OSError:
        return ImageFont.load_default()


LETRAS = "ABCDEFGHIJKLMNOPQRSTUVWXYZÁÉÍÓÚÂÊÔÃÕÇ0123456789"
DESTAQUE = "TIPOGRAFIA"


def cena(quadro=0):
    img = Image.new("RGB", (820, 460), (23, 20, 15))
    d = ImageDraw.Draw(img)
    # Caixa de madeira
    d.rounded_rectangle([18, 18, 802, 442], 12, fill=(74, 52, 30), outline=(30, 19, 8), width=5)
    d.rounded_rectangle([30, 30, 790, 430], 8, outline=(122, 90, 51), width=2)
    d.text((44, 42), "ARA 814 · Tipografia Criativa", font=fonte(SERIF, 27), fill=(243, 234, 216))
    d.text((44, 78), "caixa de tipos de chumbo — 127.0.0.1:8140", font=fonte(MONO, 13),
           fill=(216, 195, 154))
    # Gaveta compartimentada
    d.rounded_rectangle([44, 108, 468, 356], 6, fill=(42, 29, 15), outline=(20, 13, 5), width=3)
    acesas = set(DESTAQUE[:quadro]) if quadro else set()
    cols, larg, alt, x0, y0 = 9, 44, 44, 56, 120
    for i, ch in enumerate(LETRAS[:45]):
        x, y = x0 + (i % cols) * larg, y0 + (i // cols) * alt
        if ch in acesas:
            fill, tinta = (200, 67, 43), (255, 244, 224)
        else:
            fill, tinta = (112, 108, 100), (25, 23, 19)
        d.rounded_rectangle([x, y, x + 38, y + 38], 3, fill=fill, outline=(40, 38, 34), width=1)
        d.line([x + 2, y + 2, x + 36, y + 2], fill=(205, 202, 194), width=2)
        caixa = d.textbbox((0, 0), ch, font=fonte(SERIF, 20))
        d.text((x + 19 - (caixa[2] - caixa[0]) / 2, y + 8), ch,
               font=fonte(SERIF, 20), fill=tinta)
    d.text((44, 372), "palavra-herói: tipografia (10 letras) · ritmo equilibrado",
           font=fonte(MONO, 13), fill=(232, 220, 192))
    d.text((44, 396), "escala maior terça 1,25 · corpo 16 px · herói 61,04 px",
           font=fonte(MONO, 13), fill=(201, 177, 131))
    # Prova do pôster
    px, py, pw, ph = 496, 108, 262, 312
    d.rectangle([px, py, px + pw, py + ph], fill=(35, 32, 29), outline=(20, 13, 5), width=3)
    for gy in range(py + 24, py + ph - 18, 24):
        d.line([px + 22, gy, px + pw - 22, gy], fill=(74, 68, 60), width=1)
    d.rectangle([px + 22, py + 22, px + pw - 22, py + ph - 22], outline=(74, 68, 60), width=1)
    d.rectangle([px + 34, py + 38, px + 72, py + 44], fill=(200, 67, 43))
    d.text((px + 34, py + 52), "PÔSTER TIPOGRÁFICO", font=fonte(MONO, 10), fill=(185, 171, 143))
    desloc = 2 + (quadro % 4)
    for i, linha in enumerate(["A", "TIPOGRAFIA", "RESPIRA"]):
        y = py + 84 + i * 46
        d.text((px + 34 + desloc, y + desloc), linha, font=fonte(SERIF, (27 if i==1 else 32) if i else 28),
               fill=(200, 67, 43))
        d.text((px + 34, y), linha, font=fonte(SERIF, (27 if i==1 else 32) if i else 28), fill=(243, 234, 216))
    d.line([px + 34, py + 228, px + pw - 34, py + 228], fill=(200, 67, 43), width=3)
    d.text((px + 34, py + 240), "Fontes, lettering e pôsteres", font=fonte(SERIF_R, 13),
           fill=(243, 234, 216))
    d.text((px + 34, py + 258), "tipográficos compostos na grade.", font=fonte(SERIF_R, 13),
           fill=(243, 234, 216))
    d.text((px + 34, py + 278), "TIPOGRAFIA · 10 letras", font=fonte(SERIF, 13), fill=(200, 67, 43))
    return img


def main():
    assets = RAIZ / "assets"
    assets.mkdir(exist_ok=True)
    cena(10).save(assets / "print.png")
    quadros = [cena(q) for q in range(12)]
    quadros[0].save(assets / "demo.gif", save_all=True, append_images=quadros[1:],
                    duration=260, loop=0)
    print("assets/print.png e assets/demo.gif gerados (820×460, 12 quadros)")


if __name__ == "__main__":
    main()
