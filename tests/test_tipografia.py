import json
import sys
import threading
import unittest
import urllib.request
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from tipografia import core
from tipografia.cli import main
from tipografia.server import fazer_handler


class TestEscalaELargura(unittest.TestCase):
    def test_escala_maior_terca(self):
        escala = core.escala_modular(16.0, 1.25)
        px = [p["px"] for p in escala]
        self.assertEqual(px, [10.24, 12.8, 16.0, 20.0, 25.0, 31.25, 39.06, 48.83, 61.04])
        self.assertEqual(escala[2]["nome"], "corpo")

    def test_escala_invalida(self):
        with self.assertRaises(ValueError):
            core.escala_modular(16.0, 1.0)

    def test_largura_mono_exata(self):
        self.assertEqual(core.largura_estimada("ABCDE", 10, "mono"), 30.0)

    def test_largura_classes(self):
        self.assertLess(core.largura_estimada("iiii", 16), core.largura_estimada("MMMM", 16))
        self.assertEqual(core.largura_estimada(core.TITULO_DEMO.upper(), 64, "display"), 849.36)

    def test_quebra_linhas_demo(self):
        linhas = core.quebrar_linhas(core.SUBTITULO_DEMO, 656, 20, "serifa")
        self.assertEqual(linhas, [
            "Fontes, lettering e pôsteres tipográficos compostos na grade, sem",
            "sair da sua máquina."])

    def test_quebra_palavra_longa(self):
        linhas = core.quebrar_linhas("tipografia", 60, 20, "sans")
        self.assertGreater(len(linhas), 1)
        self.assertEqual("".join(linhas), "tipografia")
        for linha in linhas:
            self.assertLessEqual(core.largura_estimada(linha, 20), 60)


class TestAnaliseEPares(unittest.TestCase):
    def test_analise_demo(self):
        a = core.analisar_texto(core.TITULO_DEMO)
        self.assertEqual(a["palavra_heroi"], "tipografia")
        self.assertEqual(a["palavras"], 3)
        self.assertEqual(a["silabas_estimadas"], 8)
        self.assertEqual(a["ritmo"], "equilibrado")
        self.assertEqual(a["nivel_sugerido"], "display")

    def test_analise_vazia(self):
        with self.assertRaises(ValueError):
            core.analisar_texto("  !!!  ")

    def test_pares(self):
        self.assertEqual(len(core.pares_por_categoria()), 12)
        poster = core.pares_por_categoria("poster")
        self.assertEqual([p["titulo"] for p in poster],
                         ["Archivo Black", "Bebas Neue", "Fraunces"])
        with self.assertRaises(ValueError):
            core.pares_por_categoria("inexistente")


class TestPosterEGrafico(unittest.TestCase):
    def test_poster_demo(self):
        svg = core.poster_svg(core.TITULO_DEMO, core.SUBTITULO_DEMO)
        self.assertIn('width="800" height="1131"', svg)
        self.assertIn("TIPOGRAFIA · 10 letras", svg)
        self.assertEqual(len(svg.encode("utf-8")), 6074)
        self.assertEqual(svg, core.poster_svg(core.TITULO_DEMO, core.SUBTITULO_DEMO))

    def test_poster_escapa_e_temas(self):
        svg = core.poster_svg("A <B> & C", tema="papel", alinhamento="centro")
        self.assertIn("&lt;B&gt;", svg)
        self.assertIn("&amp; C", svg)
        self.assertNotIn("<B>", svg)
        self.assertIn('text-anchor="middle"', svg)
        with self.assertRaises(ValueError):
            core.poster_svg("x", tema="neon")

    def test_grafico_deterministico(self):
        g = core.grafico_svg()
        self.assertEqual(g, core.grafico_svg())
        self.assertIn("61.04 px", g)
        self.assertIn("maior terça 1,25", g)

    def test_demo_valores_fixos(self):
        d = core.demo()
        self.assertEqual(d["poster"], {"largura": 800, "altura": 1131, "bytes_svg": 6074})
        self.assertEqual(d["largura_titulo_64px"], 849.36)
        self.assertEqual(len(d["pares_poster"]), 3)


class TestCliEServidor(unittest.TestCase):
    def test_cli_demo_e_pares(self):
        self.assertEqual(main(["demo"]), 0)
        self.assertEqual(main(["pares", "poster"]), 0)
        self.assertEqual(main(["--version"]), 0)
        self.assertEqual(main(["comando-que-nao-existe"]), 2)

    def test_servidor(self):
        servidor = ThreadingHTTPServer(("127.0.0.1", 0), fazer_handler())
        porta = servidor.server_address[1]
        fio = threading.Thread(target=servidor.serve_forever, daemon=True)
        fio.start()
        try:
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/api/health") as r:
                self.assertTrue(json.load(r)["ok"])
            with urllib.request.urlopen(f"http://127.0.0.1:{porta}/") as r:
                self.assertIn("caixa de tipos", r.read().decode("utf-8"))
            pedido = urllib.request.Request(
                f"http://127.0.0.1:{porta}/api/poster",
                data=json.dumps({"titulo": "Letras vivas"}).encode("utf-8"),
                headers={"Content-Type": "application/json"})
            with urllib.request.urlopen(pedido) as r:
                dados = json.load(r)
            self.assertIn("<svg", dados["svg"])
            self.assertEqual(dados["analise"]["palavra_heroi"], "Letras")
        finally:
            servidor.shutdown()


if __name__ == "__main__":
    unittest.main()
