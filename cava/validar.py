"""Comprueba que cava.json tiene la forma que espera el panel. Sale con código 1 si algo falla."""
import json, re, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TONOS = {"alcista", "bajista", "prudente", "mixto"}
LECTURAS = {"alcista", "bajista", "vigilar", "neutral"}
errores = []


def mal(msg):
    errores.append(msg)


try:
    d = json.loads((RAIZ / "cava.json").read_text())
except Exception as e:
    print("cava.json no es JSON válido:", e)
    sys.exit(1)

simbolos = set(re.findall(r'\{s:"([^"]+)"', (RAIZ / "index.html").read_text()))

v = d.get("video", {})
for k in ("id", "titulo", "publicado", "url"):
    if not v.get(k):
        mal(f"video.{k} vacío")
if not str(v.get("url", "")).startswith("https://www.youtube.com/watch?v="):
    mal("video.url debe ser https://www.youtube.com/watch?v=…")
if not d.get("titular") or len(d["titular"]) > 220:
    mal("titular vacío o de más de 220 caracteres")
if d.get("tono") not in TONOS:
    mal(f"tono debe ser uno de {sorted(TONOS)}")
if len(d.get("tono_txt", "")) > 160:
    mal("tono_txt de más de 160 caracteres")

claves = d.get("claves", [])
if not 3 <= len(claves) <= 6:
    mal("claves: entre 3 y 6")
for c in claves:
    if len(c) > 240:
        mal(f"clave demasiado larga (máx. 240): {c[:60]}…")

for a in d.get("activos", []):
    if a.get("s") and a["s"] not in simbolos:
        mal(f"activo con símbolo que no está en el panel: {a['s']}")
    if a.get("lectura") not in LECTURAS:
        mal(f"lectura de {a.get('nombre')} debe ser una de {sorted(LECTURAS)}")
    if len(a.get("nota", "")) > 200:
        mal(f"nota de {a.get('nombre')} de más de 200 caracteres")
if len(d.get("activos", [])) > 8:
    mal("activos: máximo 8")

for n in d.get("niveles", []):
    for k in ("activo", "nivel", "tipo"):
        if not n.get(k):
            mal(f"nivel sin {k}")
if len(d.get("niveles", [])) > 8:
    mal("niveles: máximo 8")

encaje = d.get("encaje", [])
if not 1 <= len(encaje) <= 5:
    mal("encaje: entre 1 y 5")

h = d.get("historial", [])
if not h or h[0].get("id") != v.get("id"):
    mal("historial[0] debe ser el vídeo actual")
if len(h) > 30:
    mal("historial: máximo 30 entradas")
for e in h:
    if e.get("tono") not in TONOS:
        mal(f"tono del historial no válido: {e}")

if errores:
    print("cava.json tiene errores:")
    for e in errores:
        print(" -", e)
    sys.exit(1)
print(f"cava.json correcto: {v['titulo']}")
