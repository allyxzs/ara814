"""Servidor local do ARA 814 (só 127.0.0.1, sem rede externa)."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlparse

from . import core
from .web import PAGINA

LIMITE_BYTES = 64 * 1024


def fazer_handler():
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *a):
            pass

        def _enviar(self, codigo, corpo, tipo="application/json; charset=utf-8"):
            dados = corpo.encode("utf-8") if isinstance(corpo, str) else corpo
            self.send_response(codigo)
            self.send_header("Content-Type", tipo)
            self.send_header("Content-Length", str(len(dados)))
            self.end_headers()
            self.wfile.write(dados)

        def _json(self, codigo, obj):
            self._enviar(codigo, json.dumps(obj, ensure_ascii=False))

        def do_GET(self):
            u = urlparse(self.path)
            q = parse_qs(u.query)
            try:
                if u.path == "/":
                    self._enviar(200, PAGINA, "text/html; charset=utf-8")
                elif u.path == "/api/health":
                    self._json(200, {"ok": True, "agente": "ARA 814 Tipografia Criativa"})
                elif u.path == "/api/demo":
                    self._json(200, core.demo())
                elif u.path == "/api/pares":
                    self._json(200, {"pares": core.pares_por_categoria(
                        q.get("categoria", [None])[0])})
                elif u.path == "/api/escala":
                    razao = float(q.get("razao", ["1.25"])[0].replace(",", "."))
                    self._json(200, {"escala": core.escala_modular(16.0, razao)})
                else:
                    self._json(404, {"erro": "rota não encontrada"})
            except (ValueError, KeyError) as e:
                self._json(400, {"erro": str(e)})

        def do_POST(self):
            u = urlparse(self.path)
            if u.path not in ("/api/poster", "/api/analisar"):
                return self._json(404, {"erro": "rota não encontrada"})
            try:
                tamanho = int(self.headers.get("Content-Length") or 0)
                if tamanho > LIMITE_BYTES:
                    raise ValueError("corpo grande demais")
                corpo = json.loads(self.rfile.read(tamanho) or b"{}")
                if u.path == "/api/analisar":
                    return self._json(200, core.analisar_texto(corpo.get("texto", "")))
                titulo = str(corpo.get("titulo") or core.TITULO_DEMO)[:200]
                svg = core.poster_svg(
                    titulo, str(corpo.get("subtitulo") or "")[:400],
                    tema=corpo.get("tema") or "chumbo",
                    alinhamento=corpo.get("alinhamento") or "esquerda",
                    razao=float(corpo.get("razao") or 1.5))
                self._json(200, {"svg": svg, "bytes": len(svg.encode("utf-8")),
                                 "analise": core.analisar_texto(titulo)})
            except (ValueError, TypeError) as e:
                self._json(400, {"erro": str(e)})

        def do_PUT(self):
            self._json(405, {"erro": "método não permitido"})

        do_DELETE = do_PUT
        do_PATCH = do_PUT

    return Handler


def servir(porta=8140):
    servidor = ThreadingHTTPServer(("127.0.0.1", porta), fazer_handler())
    print(f"ARA 814 Tipografia Criativa em http://127.0.0.1:{porta} (Ctrl+C para parar)")
    try:
        servidor.serve_forever()
    except KeyboardInterrupt:
        pass
