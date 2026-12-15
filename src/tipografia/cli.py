"""CLI do ARA 814 — Tipografia Criativa."""
import argparse
import json
import sys
from pathlib import Path

from . import __version__, core
from .server import servir

AJUDA = """ARA 814 Tipografia Criativa — fontes, lettering e pôsteres tipográficos.

Uso: ara814 <comando> [opções]

Comandos:
  demo                          demonstração offline com valores fixos (JSON)
  poster "Título" [opções]      gera o pôster tipográfico em SVG
      --subtitulo "..."         linha de apoio do pôster
      --tema TEMA               chumbo (padrão), papel, azul ou verde
      --alinhamento A           esquerda (padrão), centro ou direita
      --razao R                 razão da escala modular (padrão 1.5)
      --saida ARQUIVO           onde gravar (padrão: poster.svg)
  pares [CATEGORIA]             pares tipográficos recomendados
                                (editorial, poster, tecnologia, convite, esporte, livro)
  analisar "texto"              palavra-herói, ritmo e nível sugerido (JSON)
  escala [--razao R]            escala modular a partir de 16 px
  grafico [ARQUIVO]             gera assets/grafico.svg (ou o caminho dado)
  serve [--porta N]             caixa de tipos em 127.0.0.1:8140
  --version                     versão
  help                          esta ajuda

Tudo local e privado: só stdlib do Python, sem rede, sem CDN, sem nuvem.
"""


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if not argv or argv[0] in ("help", "-h", "--help"):
        print(AJUDA)
        return 0
    if argv[0] in ("--version", "-V", "version"):
        print(f"ara814 {__version__}")
        return 0
    comando, resto = argv[0], argv[1:]
    p = argparse.ArgumentParser(prog=f"ara814 {comando}")
    try:
        if comando == "demo":
            print(json.dumps(core.demo(), ensure_ascii=False, indent=2))
        elif comando == "poster":
            p.add_argument("titulo")
            p.add_argument("--subtitulo", default="")
            p.add_argument("--tema", default="chumbo")
            p.add_argument("--alinhamento", default="esquerda")
            p.add_argument("--razao", type=float, default=1.5)
            p.add_argument("--saida", default="poster.svg")
            a = p.parse_args(resto)
            svg = core.poster_svg(a.titulo, a.subtitulo, tema=a.tema,
                                  alinhamento=a.alinhamento, razao=a.razao)
            Path(a.saida).parent.mkdir(parents=True, exist_ok=True)
            Path(a.saida).write_text(svg, encoding="utf-8")
            analise = core.analisar_texto(a.titulo)
            print(f"Pôster gravado em {a.saida} (800×1131, {len(svg.encode('utf-8'))} bytes)")
            print(f"Palavra-herói: {analise['palavra_heroi']} · ritmo {analise['ritmo']} "
                  f"· nível sugerido {analise['nivel_sugerido']}")
        elif comando == "pares":
            p.add_argument("categoria", nargs="?", default=None)
            a = p.parse_args(resto)
            for par in core.pares_por_categoria(a.categoria):
                print(f"[{par['categoria']}] {par['titulo']} + {par['corpo']}")
                print(f"    {par['contraste']} — {par['uso']}")
        elif comando == "analisar":
            p.add_argument("texto")
            a = p.parse_args(resto)
            print(json.dumps(core.analisar_texto(a.texto), ensure_ascii=False, indent=2))
        elif comando == "escala":
            p.add_argument("--razao", type=float, default=1.25)
            p.add_argument("--base", type=float, default=16.0)
            a = p.parse_args(resto)
            for passo in core.escala_modular(a.base, a.razao):
                print(f"passo {passo['passo']:+d}  {passo['nome']:<10} "
                      f"{passo['px']:>8.2f} px  {passo['rem']:.3f} rem")
        elif comando == "grafico":
            p.add_argument("arquivo", nargs="?", default="assets/grafico.svg")
            a = p.parse_args(resto)
            Path(a.arquivo).parent.mkdir(parents=True, exist_ok=True)
            Path(a.arquivo).write_text(core.grafico_svg(), encoding="utf-8")
            print(f"Gráfico gerado em {a.arquivo}")
        elif comando == "serve":
            p.add_argument("--porta", type=int, default=8140)
            a = p.parse_args(resto)
            servir(a.porta)
        else:
            print(f"Comando desconhecido: {comando}\n\n{AJUDA}", file=sys.stderr)
            return 2
    except (ValueError, OSError) as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
