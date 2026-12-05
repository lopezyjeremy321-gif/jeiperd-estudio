# Estudio Jeiperd

Web de servicios y ventas del estudio creativo de Jeiperd Solutions (Santo Domingo, República Dominicana): diez servicios con su propia página, precio publicado y una muestra real hecha para la marca de demostración Grano Alto, más un catálogo de productos digitales en preparación.

- En vivo: https://jeiperd-estudio.vercel.app (español) y https://jeiperd-estudio.vercel.app/en/ (inglés)
- Sitio estático generado con Python, sin JavaScript propio, con CSP estricta.
- Accesibilidad verificada con axe (WCAG 2.2 AA) en las 24 páginas.

## Generar y probar

```powershell
py -3.13 scripts/build_site.py
py -3.13 -X utf8 -m unittest discover -s tests -t .
```

Más detalle en `AGENTS.md`. Decisiones y pendientes en `DECISIONES.md` y `PENDIENTES.md`.

## Licencia

Código bajo MIT. Las muestras de `web/media/` son trabajo del estudio para una marca inventada; las fotos de café de origen son de dominio público (Wikimedia Commons, CC0) y la música es "Calm Currents" de HoliznaCC0 (CC0).
