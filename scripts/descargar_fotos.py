"""
Descarga las fotos de los legisladores a la carpeta img/ para que la app las sirva
desde el propio sitio (y no dependa de que cada computadora pueda llegar al servidor
de la Legislatura).

Uso (desde la carpeta del proyecto, en una computadora donde las fotos SÍ se ven):
    python scripts/descargar_fotos.py

Después hacé commit + push de la carpeta img/ y de js/config.js.
Opcional: si tenés Pillow instalado (pip install pillow) las achica a 480 px de ancho.
"""
import re, sys, urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
IMG = RAIZ / "img"
IMG.mkdir(exist_ok=True)

texto = (RAIZ / "js" / "data.js").read_text(encoding="utf-8")
urls = sorted(set(re.findall(r'https://parlamentaria\.legislatura\.gob\.ar/[^"\s]+', texto)))
print(f"{len(urls)} fotos para descargar")

try:
    from PIL import Image
    import io
except ImportError:
    Image = None
    print("(Pillow no está instalado: se guardan en tamaño original)")

ok, fallos = 0, []
for u in urls:
    destino = IMG / u.split("/")[-1].lower()
    if destino.exists() and destino.stat().st_size > 0:
        ok += 1
        continue
    try:
        req = urllib.request.Request(u, headers={"User-Agent": "Mozilla/5.0"})
        datos = urllib.request.urlopen(req, timeout=30).read()
        if Image:
            im = Image.open(io.BytesIO(datos)).convert("RGB")
            if im.width > 480:
                im = im.resize((480, round(im.height * 480 / im.width)))
            buf = io.BytesIO()
            im.save(buf, "JPEG", quality=82)
            datos = buf.getvalue()
        destino.write_bytes(datos)
        ok += 1
        print("ok  ", destino.name)
    except Exception as e:
        fallos.append((u, str(e)))
        print("FALLÓ", u, "->", e)

print(f"\nDescargadas: {ok} / {len(urls)}")
if ok:
    (RAIZ / "js" / "config.js").write_text(
        "// Generado por scripts/descargar_fotos.py\nwindow.FOTOS_LOCALES = true;\n", encoding="utf-8")
    print("js/config.js actualizado: la app usará las fotos de img/ (y las remotas como respaldo).")
if fallos:
    print("Fotos que fallaron (la app usará la remota para esas):")
    for u, e in fallos:
        print(" -", u)
sys.exit(0)
