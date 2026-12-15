"""Núcleo do ARA 814 — Tipografia Criativa.

Ferramenta local e determinística: escala modular, estimativa de largura
de texto, quebra de linhas, pares tipográficos, análise de texto para
pôster e geração de pôster tipográfico em SVG (grade, hierarquia,
alinhamento e lettering com contorno/offset). Só stdlib, sem rede.
"""
import math
import re
from xml.sax.saxutils import escape

RAZOES = {
    "menor-terca": ("menor terça", 1.200),
    "maior-terca": ("maior terça", 1.250),
    "quarta-perfeita": ("quarta perfeita", 1.333),
    "quinta-perfeita": ("quinta perfeita", 1.500),
    "aurea": ("proporção áurea", 1.618),
}

# Pares recomendados: (título, corpo, categoria, contraste, uso)
PARES = [
    ("Playfair Display", "Source Sans 3", "editorial", "serifa expressiva × sans neutra",
     "revistas, pôsteres culturais e capas"),
    ("Libre Baskerville", "Libre Franklin", "editorial", "serifa clássica × grotesca",
     "jornais, ensaios e programas de teatro"),
    ("Archivo Black", "Archivo", "poster", "display pesada × sans da mesma família",
     "pôsteres tipográficos e chamadas grandes"),
    ("Bebas Neue", "Inter", "poster", "condensada alta × sans legível",
     "cartazes, eventos e sinalização"),
    ("Fraunces", "Work Sans", "poster", "serifa macia × sans geométrica",
     "pôsteres artesanais e identidade de cafés"),
    ("Space Grotesk", "Space Mono", "tecnologia", "grotesca técnica × mono",
     "produtos digitais e documentação"),
    ("IBM Plex Serif", "IBM Plex Sans", "tecnologia", "superfamília coerente",
     "relatórios, interfaces e manuais"),
    ("Cormorant Garamond", "Montserrat", "convite", "serifa delicada × geométrica espaçada",
     "convites, casamentos e cardápios finos"),
    ("DM Serif Display", "DM Sans", "convite", "display elegante × sans limpa",
     "convites modernos e marcas pessoais"),
    ("Oswald", "Merriweather", "esporte", "condensada firme × serifa de leitura",
     "esporte, manchetes e números grandes"),
    ("Anton", "Roboto Condensed", "esporte", "impacto × condensada econômica",
     "cartazes de jogo e promoções"),
    ("Lora", "Nunito Sans", "livro", "serifa calorosa × sans arredondada",
     "livros, blogs e leitura longa"),
]

TEMAS = {
    "chumbo": {"fundo": "#23201d", "tinta": "#f3ead8", "destaque": "#c8432b",
               "grade": "#4a443c", "suave": "#b9ab8f"},
    "papel": {"fundo": "#f6efe0", "tinta": "#211d18", "destaque": "#b33a24",
              "grade": "#d8cbb0", "suave": "#6f6250"},
    "azul": {"fundo": "#16283f", "tinta": "#eef3f8", "destaque": "#e8a33d",
             "grade": "#33506f", "suave": "#9db6cc"},
    "verde": {"fundo": "#1d2b22", "tinta": "#f0ecd9", "destaque": "#d96f32",
              "grade": "#3c5244", "suave": "#a9bfa9"},
}

_FATOR_FAMILIA = {"serifa": 1.02, "sans": 0.98, "mono": 1.0, "display": 1.06}
_ESTREITOS = set("iljtf.,:;!'|()[]{}Iíìîï")
_LARGOS = set("mwMW@%QO0")


def escala_modular(base=16.0, razao=1.25, abaixo=2, acima=6):
    """Escala modular: tamanhos base × razão^passo, do menor ao maior."""
    if base <= 0 or razao <= 1:
        raise ValueError("base precisa ser positiva e razão maior que 1")
    nomes = {-2: "nota", -1: "legenda", 0: "corpo", 1: "subtítulo",
             2: "título 3", 3: "título 2", 4: "título 1", 5: "display",
             6: "herói"}
    passos = []
    for passo in range(-abaixo, acima + 1):
        px = base * (razao ** passo)
        passos.append({"passo": passo, "nome": nomes.get(passo, f"passo {passo}"),
                       "px": round(px, 2), "rem": round(px / 16.0, 3)})
    return passos


def _largura_caractere(ch, tamanho, familia):
    if familia == "mono":
        return 0.6 * tamanho
    if ch == " ":
        fator = 0.28
    elif ch in _ESTREITOS:
        fator = 0.32
    elif ch in _LARGOS:
        fator = 0.92
    elif ch.isupper():
        fator = 0.72
    elif ch.isdigit():
        fator = 0.56
    elif ch in "-–—":
        fator = 0.45
    else:
        fator = 0.52
    return fator * tamanho * _FATOR_FAMILIA.get(familia, 1.0)


def largura_estimada(texto, tamanho=16.0, familia="sans"):
    """Estima a largura (px) de um texto por classes de glifo."""
    if familia not in _FATOR_FAMILIA:
        raise ValueError(f"família desconhecida: {familia} "
                         f"(use {', '.join(sorted(_FATOR_FAMILIA))})")
    return round(sum(_largura_caractere(c, tamanho, familia) for c in texto), 2)


def quebrar_linhas(texto, largura_max, tamanho=16.0, familia="sans"):
    """Quebra gulosa por palavras; palavra maior que a linha é fatiada."""
    if largura_max <= 0:
        raise ValueError("largura_max precisa ser positiva")
    linhas, atual = [], ""
    for palavra in texto.split():
        while largura_estimada(palavra, tamanho, familia) > largura_max:
            corte = max(1, int(len(palavra) * largura_max /
                               largura_estimada(palavra, tamanho, familia)))
            while corte > 1 and largura_estimada(palavra[:corte], tamanho, familia) > largura_max:
                corte -= 1
            if atual:
                linhas.append(atual); atual = ""
            linhas.append(palavra[:corte])
            palavra = palavra[corte:]
        candidata = f"{atual} {palavra}".strip()
        if atual and largura_estimada(candidata, tamanho, familia) > largura_max:
            linhas.append(atual); atual = palavra
        else:
            atual = candidata
    if atual:
        linhas.append(atual)
    return linhas


def pares_por_categoria(categoria=None):
    pares = [{"titulo": t, "corpo": c, "categoria": cat,
              "contraste": contraste, "uso": uso}
             for t, c, cat, contraste, uso in PARES
             if categoria is None or cat == categoria]
    if categoria is not None and not pares:
        cats = sorted({p[2] for p in PARES})
        raise ValueError(f"categoria desconhecida: {categoria} (use {', '.join(cats)})")
    return pares


def _silabas(palavra):
    grupos = re.findall(r"[aeiouáéíóúâêôãõàü]+", palavra.lower())
    return max(1, len(grupos))


def analisar_texto(texto):
    """Analisa um texto para pôster: palavra-herói, ritmo e hierarquia."""
    palavras = re.findall(r"[A-Za-zÀ-ÖØ-öø-ÿ0-9]+(?:[-'][A-Za-zÀ-ÖØ-öø-ÿ0-9]+)?", texto)
    if not palavras:
        raise ValueError("texto sem palavras para analisar")
    heroi = max(palavras, key=lambda p: (len(p), -palavras.index(p)))
    silabas = sum(_silabas(p) for p in palavras)
    frases = max(1, len(re.findall(r"[.!?…]+", texto)))
    media = sum(len(p) for p in palavras) / len(palavras)
    if len(palavras) <= 4:
        nivel, razao = "display", 1.618
    elif len(palavras) <= 10:
        nivel, razao = "título 1", 1.5
    elif len(palavras) <= 25:
        nivel, razao = "título 2", 1.333
    else:
        nivel, razao = "título 3", 1.25
    return {
        "palavras": len(palavras),
        "caracteres": len(texto),
        "palavra_heroi": heroi,
        "letras_heroi": len(heroi),
        "media_letras_palavra": round(media, 2),
        "silabas_estimadas": silabas,
        "frases": frases,
        "palavras_por_frase": round(len(palavras) / frases, 2),
        "ritmo": ("curto e percussivo" if media < 4.5 else
                  "equilibrado" if media < 6.5 else "longo e solene"),
        "nivel_sugerido": nivel,
        "razao_sugerida": razao,
    }


def _ancora(alinhamento, margem, largura):
    return {"esquerda": (margem, "start"), "centro": (largura / 2, "middle"),
            "direita": (largura - margem, "end")}[alinhamento]


def poster_svg(titulo, subtitulo="", rodape="ARA 814 · Tipografia Criativa",
               tema="chumbo", alinhamento="esquerda", razao=1.5):
    """Pôster tipográfico SVG 800×1131 (proporção A) sobre grade modular.

    Hierarquia pela escala modular; a palavra-herói ganha lettering com
    contorno e offset (camadas deslocadas), como prova de prelo.
    """
    if tema not in TEMAS:
        raise ValueError(f"tema desconhecido: {tema} (use {', '.join(sorted(TEMAS))})")
    if alinhamento not in ("esquerda", "centro", "direita"):
        raise ValueError("alinhamento precisa ser esquerda, centro ou direita")
    titulo = " ".join(titulo.split()) or "SEM TÍTULO"
    t = TEMAS[tema]
    L, A, margem = 800, 1131, 72
    util = L - 2 * margem
    analise = analisar_texto(titulo)
    escala = {p["passo"]: p["px"] for p in escala_modular(16.0, razao, 2, 8)}
    # Título: maior tamanho da escala que caiba em até 3 linhas.
    tam_titulo = escala[5]
    for passo in range(8, 2, -1):
        linhas = quebrar_linhas(titulo.upper(), util, escala[passo], "display")
        if len(linhas) <= 3 and len(linhas) * escala[passo] * 1.04 <= 540:
            tam_titulo = escala[passo]
            break
    linhas_titulo = quebrar_linhas(titulo.upper(), util, tam_titulo, "display")
    tam_sub = escala[1]
    linhas_sub = quebrar_linhas(subtitulo, util, tam_sub, "serifa") if subtitulo else []
    x, anchor = _ancora(alinhamento, margem, L)

    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{A}" '
              f'viewBox="0 0 {L} {A}" role="img">',
              f'<rect width="{L}" height="{A}" fill="{t["fundo"]}"/>']
    # Grade de linhas de base (módulo do corpo × razão).
    modulo = round(16 * razao, 2)
    y = margem
    while y < A - margem:
        partes.append(f'<line x1="{margem}" y1="{y:.0f}" x2="{L - margem}" '
                      f'y2="{y:.0f}" stroke="{t["grade"]}" stroke-width="1" opacity="0.45"/>')
        y += modulo
    partes.append(f'<rect x="{margem}" y="{margem}" width="{util}" height="{A - 2 * margem}" '
                  f'fill="none" stroke="{t["grade"]}" stroke-width="1.5"/>')
    # Filete e olho (kicker).
    partes.append(f'<rect x="{margem}" y="{margem + 34}" width="64" height="8" fill="{t["destaque"]}"/>')
    partes.append(f'<text x="{x}" y="{margem + 84}" text-anchor="{anchor}" '
                  f'font-family="Georgia, serif" font-size="{escala[0]:.1f}" '
                  f'letter-spacing="6" fill="{t["suave"]}">PÔSTER TIPOGRÁFICO</text>')
    # Título com lettering: contorno deslocado atrás da tinta.
    y = margem + 150
    for linha in linhas_titulo:
        y += tam_titulo * 1.04
        for dx, dy, cor, op in ((5, 5, t["destaque"], 0.85), (-3, -3, "none", 1)):
            if cor == "none":
                partes.append(
                    f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}" '
                    f'font-family="Georgia, serif" font-weight="bold" '
                    f'font-size="{tam_titulo:.1f}" fill="none" stroke="{t["suave"]}" '
                    f'stroke-width="1.2" opacity="0.7">{escape(linha)}</text>')
            else:
                partes.append(
                    f'<text x="{x + dx:.0f}" y="{y + dy:.0f}" text-anchor="{anchor}" '
                    f'font-family="Georgia, serif" font-weight="bold" '
                    f'font-size="{tam_titulo:.1f}" fill="{cor}" opacity="{op}">{escape(linha)}</text>')
        partes.append(
            f'<text x="{x}" y="{y:.0f}" text-anchor="{anchor}" '
            f'font-family="Georgia, serif" font-weight="bold" '
            f'font-size="{tam_titulo:.1f}" fill="{t["tinta"]}">{escape(linha)}</text>')
    y += 46
    partes.append(f'<line x1="{margem}" y1="{y:.0f}" x2="{L - margem}" y2="{y:.0f}" '
                  f'stroke="{t["destaque"]}" stroke-width="3"/>')
    for linha in linhas_sub:
        y += tam_sub * 1.45
        partes.append(f'<text x="{x}" y="{y:.0f}" text-anchor="{anchor}" '
                      f'font-family="Georgia, serif" font-style="italic" '
                      f'font-size="{tam_sub:.1f}" fill="{t["tinta"]}">{escape(linha)}</text>')
    # Palavra-herói em caixa de tipos, no rodapé da grade.
    y_heroi = A - margem - 96
    partes.append(f'<text x="{margem}" y="{y_heroi}" font-family="monospace" '
                  f'font-size="{escala[-1]:.1f}" letter-spacing="3" fill="{t["suave"]}">'
                  f'PALAVRA-HERÓI</text>')
    partes.append(f'<text x="{margem}" y="{y_heroi + 44}" font-family="Georgia, serif" '
                  f'font-size="{escala[2]:.1f}" fill="{t["destaque"]}">'
                  f'{escape(analise["palavra_heroi"].upper())} · {analise["letras_heroi"]} letras</text>')
    partes.append(f'<text x="{L - margem}" y="{A - margem + 34}" text-anchor="end" '
                  f'font-family="monospace" font-size="{escala[-1]:.1f}" '
                  f'fill="{t["suave"]}">{escape(rodape)}</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


def grafico_svg():
    """Escala tipográfica modular visual (base 16, maior terça 1.25)."""
    escala = escala_modular(16.0, 1.25, 2, 6)
    L, A = 820, 520
    partes = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{L}" height="{A}" '
              f'viewBox="0 0 {L} {A}" role="img">',
              '<rect width="820" height="520" fill="#23201d"/>',
              '<text x="48" y="52" font-family="Georgia, serif" font-size="26" '
              'fill="#f3ead8">Escala modular · base 16 px · maior terça 1,25</text>',
              '<text x="48" y="80" font-family="monospace" font-size="13" '
              'fill="#b9ab8f">ARA 814 Tipografia Criativa — cada degrau é o anterior × 1,25</text>']
    y = 118
    for p in reversed(escala):
        tam = min(p["px"], 76)
        partes.append(f'<text x="48" y="{y + tam * 0.8:.0f}" font-family="Georgia, serif" '
                      f'font-weight="bold" font-size="{tam:.1f}" fill="#f3ead8">Aa</text>')
        largura_barra = round(p["px"] * 3.2, 1)
        partes.append(f'<rect x="190" y="{y + 6}" width="{largura_barra}" height="14" '
                      f'fill="#c8432b"/>')
        rotulo = (f'{p["nome"]} · passo {p["passo"]:+d} · {p["px"]:.2f} px · '
                  f'{p["rem"]:.3f} rem')
        partes.append(f'<text x="190" y="{y + 42}" font-family="monospace" '
                      f'font-size="13" fill="#b9ab8f">{escape(rotulo)}</text>')
        y += 44
    partes.append("</svg>")
    return "\n".join(partes) + "\n"


TITULO_DEMO = "A tipografia respira"
SUBTITULO_DEMO = "Fontes, lettering e pôsteres tipográficos compostos na grade, sem sair da sua máquina."


def demo():
    """Demonstração determinística e offline, com valores fixos."""
    analise = analisar_texto(TITULO_DEMO)
    escala = escala_modular(16.0, 1.25, 2, 6)
    poster = poster_svg(TITULO_DEMO, SUBTITULO_DEMO)
    return {
        "agente": "ARA 814 Tipografia Criativa",
        "titulo_demo": TITULO_DEMO,
        "subtitulo_demo": SUBTITULO_DEMO,
        "analise": analise,
        "escala_maior_terca": escala,
        "largura_titulo_64px": largura_estimada(TITULO_DEMO.upper(), 64, "display"),
        "linhas_subtitulo_656px": quebrar_linhas(SUBTITULO_DEMO, 656, 20, "serifa"),
        "pares_poster": pares_por_categoria("poster"),
        "poster": {"largura": 800, "altura": 1131, "bytes_svg": len(poster.encode("utf-8"))},
    }
