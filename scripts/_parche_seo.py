"""Ajusta la copia local de seo.py a la regla hallmark de no unir textos con puntos medios (Floor 10):
los enlaces del pie que añade seo.py van separados por espacio (el CSS les da margen) y la línea de
actualización usa punto y seguido. Se ejecuta una vez tras copiar seo.py del repo modelo."""
from pathlib import Path

p = Path(__file__).with_name("seo.py")
s = p.read_text(encoding="utf-8")
s = s.replace("m.group(1) + f' · <a href=", "m.group(1) + f' <a href=")
s = s.replace("Actualizado el {HOY} · Por Jeremy López", "Actualizado el {HOY}. Por Jeremy López")
s = s.replace("Updated {HOY} · By Jeremy López", "Updated {HOY}. By Jeremy López")
s = s.replace('Ir al inicio</a> · <a href', 'Ir al inicio</a> <a href')
s = s.replace('Go to the home page</a> · <a href', 'Go to the home page</a> <a href')
p.write_text(s, encoding="utf-8")
print("quedan puntos medios en enlaces:", s.count("' · <a"))
