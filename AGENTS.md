# AGENTS.md: Estudio Jeiperd (web de servicios y ventas)

| Qué | Dónde / comando |
|---|---|
| Textos, precios y muestras de los 10 servicios | `scripts/contenido.py` (SERVICIOS, PRODUCTOS) |
| Muestras del portafolio desde la demo Grano Alto | `D:\ClaudeBrain\apps\python-contenido\Scripts\python.exe scripts\medios.py` → `web/media/` |
| Piezas de las 10 marcas de demostración | `marcas/kit.py`, `piezas.py`, `movimiento.py`, `landing.py` (venv de n02 + `PLAYWRIGHT_BROWSERS_PATH`) → `marcas/salida/`; después `marcas/publicar.py` → `web/media/galeria/` y `web/galeria.json` |
| Imagen para compartir | `...python-contenido...\python.exe scripts\og.py` → `web/og.png` |
| Generar el sitio (ES en `/`, EN en `/en/`) | `py -3.13 scripts/build_site.py` → `site/` (incluye `scripts/seo.py`) |
| Pruebas | `py -3.13 -X utf8 -m unittest discover -s tests -t .` |
| Servir `site/` en local con la misma CSP que Vercel | `scripts/servir.py` (127.0.0.1:4520) |
| Clips del muro y antes/después | `scripts/medios.py --extra` |
| Vaso 3D para los visores | Blender 5.2: `blender -b --factory-startup -P scripts/vaso_glb.py` → `web/3d/vaso-12oz.glb` |
| Landing de muestra en vivo | `web/muestras/grano-alto/` (se copia tal cual); video y capturas con `scripts/grabar_landing.py` (venv de n02, desde `scripts/`) |
| Verificación en navegador (axe, móvil, medios) | `scripts/verify_site.py` con el venv de n02 y `PLAYWRIGHT_BROWSERS_PATH=D:/ClaudeBrain/cache/ms-playwright` → `verificacion/sitio.json` |
| Diseño | Hallmark, tema Caribe (crema, flamboyán, mar, mango, cielo), género editorial-tropical; bloques de color con `.tono--*` que cambian los tokens de tinta; sello al inicio de `web/site.css`; registro en `.hallmark/log.json` |
| Publicación | Vercel `jeiperd-estudio`, Root Directory `site`, rama `main` de `lopezyjeremy321-gif/jeiperd-estudio` |

## Reglas
- Nada en línea: la CSP de `web/vercel.json` bloquea scripts y estilos en línea. Un solo CSS (`site.css`, que incrusta tokens y base al generar).
- No se nombran las apps con que se hicieron las muestras ni se escribe "hecho con IA".
- Nada de clientes, reseñas ni cifras inventadas. Las cifras de la página salen de los archivos de la demo (28 s, −14,6 LUFS, 240 m²…).
- Prohibido: certificado, garantizado, certified, guaranteed. Nunca prometer primer lugar en Google.
- Sin correos personales de Gmail en el repo; el contacto público es `jeremy@jeiperdservices.com` y el WhatsApp del negocio.
- Los precios son propuesta (ver `DECISIONES.md`) hasta que Jeremy los apruebe.
