#!/usr/bin/env python3
"""Capa quadrada (3000x3000) de um episódio para o Spotify for Creators.

Usa a mesma imagem do capítulo no YouTube (youtube/imagens/capNN.jpg),
recortada em quadrado, com o número do capítulo em destaque, o título e a
marca Romance no Bolso. O número grande é o que se lê na lista de episódios,
onde a capa aparece pequena.

  python3 gerar-capa.py --cap 1 --titulo "O lugar que|ficou vazio" --foco 0.3
--titulo: quebra automática; use "|" para forçar as linhas.
--foco: 0..1, ponto horizontal da imagem que fica no centro do quadrado.
"""
import argparse, os
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
YT = os.path.join(AQUI, "..", "youtube")
A = lambda n: os.path.join(YT, "assets", n)
S = 3000
MAGENTA = (255, 8, 100)
BRANCO = (255, 255, 255)


def quadrado(img, foco_x, foco_y, zoom):
    s = S / min(img.width, img.height) * zoom
    img = img.resize((round(img.width * s), round(img.height * s)), Image.LANCZOS)
    x = int(np.clip(foco_x * img.width - S / 2, 0, img.width - S))
    y = int(np.clip(foco_y * img.height - S / 2, 0, img.height - S))
    return img.crop((x, y, x + S, y + S))


def escurecer():
    ys = np.linspace(0, 1, S)
    base = np.clip((ys - 0.40) / 0.45, 0, 1) ** 1.4 * 235      # base escura p/ texto
    topo = np.clip((0.16 - ys) / 0.16, 0, 1) ** 1.5 * 120      # leve, p/ o logo
    alfa = np.maximum(base, topo)
    cam = np.zeros((S, S, 4), np.uint8)
    cam[..., :3] = (12, 6, 10)
    cam[..., 3] = np.repeat(alfa[:, None], S, 1).astype(np.uint8)
    return Image.fromarray(cam, "RGBA")


def sombra_txt(base, xy, txt, fonte, cor, blur=16, off=(8, 12), **kw):
    sb = Image.new("RGBA", base.size, (0, 0, 0, 0))
    ImageDraw.Draw(sb).text((xy[0] + off[0], xy[1] + off[1]), txt, font=fonte, fill=(0, 0, 0, 200), **kw)
    base.alpha_composite(sb.filter(ImageFilter.GaussianBlur(blur)))
    ImageDraw.Draw(base).text(xy, txt, font=fonte, fill=cor, **kw)


def quebrar(d, titulo, largura):
    """Quebra o título em até 3 linhas, diminuindo a fonte até caber."""
    if "|" in titulo:
        linhas = titulo.split("|")
        for tam in range(210, 100, -10):
            f = ImageFont.truetype(A("PlayfairDisplay-BlackItalic.ttf"), tam)
            if max(d.textlength(l, font=f) for l in linhas) <= largura:
                return linhas, f
        return linhas, f
    palavras = titulo.split()
    for tam in range(210, 100, -10):
        f = ImageFont.truetype(A("PlayfairDisplay-BlackItalic.ttf"), tam)
        linhas, atual = [], ""
        for w in palavras:
            t = (atual + " " + w).strip()
            if d.textlength(t, font=f) <= largura:
                atual = t
            else:
                linhas.append(atual); atual = w
        linhas.append(atual)
        if len(linhas) <= 3 and all(d.textlength(l, font=f) <= largura for l in linhas):
            return linhas, f
    return linhas, f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--cap", type=int, required=True)
    ap.add_argument("--titulo", required=True)
    ap.add_argument("--imagem")
    ap.add_argument("--foco", type=float, default=0.5)
    ap.add_argument("--foco-y", type=float, default=0.45)
    ap.add_argument("--zoom", type=float, default=1.0)
    ap.add_argument("--saida")
    a = ap.parse_args()
    imagem = a.imagem or os.path.join(YT, "imagens", f"cap{a.cap:02d}.jpg")
    saida = a.saida or os.path.join(AQUI, "capas", f"cap{a.cap:02d}.jpg")

    img = quadrado(Image.open(imagem).convert("RGB"), a.foco, a.foco_y, a.zoom)
    img = ImageEnhance.Contrast(img).enhance(1.10)
    img = ImageEnhance.Color(img).enhance(1.10)
    base = img.convert("RGBA")
    base.alpha_composite(escurecer())
    d = ImageDraw.Draw(base)
    m = 170

    # logo no topo à esquerda, selo "AUDIOLIVRO" à direita
    logo = Image.open(A("logo-romance-no-bolso.png")).convert("RGBA")
    lw = 560
    logo = logo.resize((lw, round(logo.height * lw / logo.width)), Image.LANCZOS)
    base.alpha_composite(logo, (m - 20, m - 40))
    fsel = ImageFont.truetype(A("Montserrat-ExtraBold.ttf"), 76)
    t = "AUDIOLIVRO"
    l, tp, r, b = d.textbbox((0, 0), t, font=fsel)
    pw, ph = r - l + 100, b - tp + 60
    x0 = S - m - pw
    d.rounded_rectangle((x0, m, x0 + pw, m + ph), ph // 2, fill=BRANCO)
    d.text((x0 + 50 - l, m + 30 - tp), t, font=fsel, fill=(20, 14, 18))

    # bloco de baixo: número grande + série + título
    fnum = ImageFont.truetype(A("PlayfairDisplay-BlackItalic.ttf"), 1000)
    num = str(a.cap)
    nl, nt, nr, nb = d.textbbox((0, 0), num, font=fnum)
    yb = S - m  # base do bloco
    sombra_txt(base, (m - nl, yb - nb), num, fnum, MAGENTA, blur=30, off=(14, 20))
    xt = m + (nr - nl) + 90

    largura = S - m - xt
    linhas, ftit = quebrar(d, a.titulo, largura)
    alt = int(ftit.size * 1.12)
    fser = ImageFont.truetype(A("Montserrat-ExtraBold.ttf"), 78)
    ytit = yb - alt * len(linhas)
    serie = "O AFILHADO  ·  CAPÍTULO " + num
    d.text((xt, ytit - 150), serie, font=fser, fill=(255, 255, 255, 235))
    d.rectangle((xt, ytit - 40, xt + 200, ytit - 24), fill=MAGENTA)
    for i, ln in enumerate(linhas):
        sombra_txt(base, (xt, ytit + i * alt), ln, ftit, BRANCO)

    base.convert("RGB").save(saida, quality=84, optimize=True, progressive=True)
    print(saida, os.path.getsize(saida) // 1024, "KB")


if __name__ == "__main__":
    main()
