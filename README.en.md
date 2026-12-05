# Estudio Jeiperd

Services and sales site for the creative studio of Jeiperd Solutions (Santo Domingo, Dominican Republic): ten services, each with its own page, a published price and a real sample made for the demo brand Grano Alto, plus a catalogue of digital products in preparation.

- Live: https://jeiperd-estudio.vercel.app/en/ (English) and https://jeiperd-estudio.vercel.app (Spanish)
- Static site generated with Python, no first-party JavaScript, strict CSP.
- Accessibility checked with axe (WCAG 2.2 AA) on all 24 pages.

Build: `py -3.13 scripts/build_site.py`. Tests: `py -3.13 -X utf8 -m unittest discover -s tests -t .`

Code is MIT. Samples in `web/media/` are studio work for an invented brand; source coffee photos are public domain (Wikimedia Commons, CC0) and the music is "Calm Currents" by HoliznaCC0 (CC0).
