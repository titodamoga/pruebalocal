#!/usr/bin/env python3
"""Sirve esta copia local de LeeVCE en http://127.0.0.1:8123

Uso:  python serve.py [puerto]

Hace falta un servidor HTTP (no vale abrir index.html con file://) porque la app
usa modulos ES y registra un service worker, y los navegadores bloquean ambas
cosas sobre file://.
"""

import http.server
import os
import socketserver
import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8123

# Sin esto, Python sirve .js como text/plain y el navegador rechaza el modulo,
# y .webmanifest como octet-stream.
MIME = {
    ".html": "text/html; charset=utf-8",
    ".js": "text/javascript; charset=utf-8",
    ".mjs": "text/javascript; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".json": "application/json",
    ".webmanifest": "application/manifest+json",
    ".svg": "image/svg+xml",
    ".png": "image/png",
    ".ico": "image/x-icon",
    ".txt": "text/plain; charset=utf-8",
    ".xml": "application/xml",
}


class Handler(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=ROOT, **kwargs)

    def guess_type(self, path):
        ext = os.path.splitext(path)[1].lower()
        return MIME.get(ext) or super().guess_type(path)

    def send_head(self):
        target = self.translate_path(self.path)
        if not os.path.exists(target):
            # una ruta sin extension -> su .html si existe
            if os.path.isfile(target + ".html"):
                self.path = self.path.rstrip("/") + ".html"
            else:
                # Como en el sitio original: lo que no exista devuelve index.html.
                self.path = "/index.html"
        return super().send_head()

    def end_headers(self):
        # Evita quedarse con una version vieja tras reemplazar los ficheros.
        self.send_header("Cache-Control", "no-store")
        super().end_headers()

    def log_message(self, fmt, *args):
        sys.stderr.write("%s - %s\n" % (self.address_string(), fmt % args))


socketserver.TCPServer.allow_reuse_address = True

if __name__ == "__main__":
    with socketserver.ThreadingTCPServer(("127.0.0.1", PORT), Handler) as httpd:
        print("LeeVCE local: http://127.0.0.1:%d/   (Ctrl+C para parar)" % PORT)
        try:
            httpd.serve_forever()
        except KeyboardInterrupt:
            print("\nParado.")
