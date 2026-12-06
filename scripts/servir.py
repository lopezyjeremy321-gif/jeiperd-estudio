"""Sirve site/ en http://127.0.0.1:4520 con la misma CSP que web/vercel.json (para probar antes de publicar)."""
import functools
import sys
from http.server import ThreadingHTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from verify_site import Q, SITE  # noqa: E402

ThreadingHTTPServer(("127.0.0.1", 4520), functools.partial(Q, directory=str(SITE))).serve_forever()
