#!/usr/bin/env python3
"""Gera spotify/textos/capNN.md a partir de youtube/textos/capNN.md.

Mantém a sinopse do YouTube e troca o que só funciona lá (hashtags, sininho)
pelo equivalente do Spotify.   python3 gerar-textos.py 1 20
"""
import os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
YT = os.path.join(AQUI, "..", "youtube", "textos")

MOLDE = """# Ep. {n} — textos do Spotify for Creators

## Título do episódio
Capítulo {n}: {titulo} | O Afilhado

## Descrição
{sinopse}

O Afilhado é o Livro 1 da série Os Russels: um romance de época com slow burn e tensão contida, no estilo Bridgerton.

Escrito por Isadora. Uma produção Romance no Bolso.

Siga o podcast para ouvir o próximo capítulo assim que ele sair.
{proximo}
## Configurações
- Número do episódio: {n} · Temporada: 1 · Tipo: Completo (full)
- Conteúdo explícito: não
- Capa do episódio: `spotify/capas/cap{nn}.jpg` (3000×3000, JPG)
- Áudio: o mesmo do capítulo (pasta Openbooks no Drive)
"""


def gerar(n):
    yt = open(os.path.join(YT, f"cap{n:02d}.md"), encoding="utf-8").read()
    titulo = re.search(r"Capítulo \d+: (.+?) \|", yt).group(1)
    desc = yt.split("## Descrição", 1)[1]
    sinopse = desc.split("🎧", 1)[0].strip()
    prox = ""
    m = re.search(r"Próximo: Capítulo (\d+) – (.+)", desc)
    if m:
        prox = f"\nPróximo: Capítulo {m.group(1)}, {m.group(2).strip()}.\n"
    elif "chega em breve" in desc:
        prox = f"\nO capítulo {n + 1} chega em breve.\n"
    txt = MOLDE.format(n=n, nn=f"{n:02d}", titulo=titulo, sinopse=sinopse, proximo=prox)
    open(os.path.join(AQUI, "textos", f"cap{n:02d}.md"), "w", encoding="utf-8").write(txt)


if __name__ == "__main__":
    a, b = map(int, sys.argv[1:3])
    for n in range(a, b + 1):
        gerar(n)
