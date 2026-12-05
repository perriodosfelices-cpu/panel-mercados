"""Prepara el material para la lectura diaria de José Luis Cava.

Deja en cava/trabajo/ (no se sube a la web):
  - video.json       vídeo elegido (id, título, fecha, url)
  - transcripcion.txt texto automático del vídeo en español
  - mercado.json     cifras actuales de todos los símbolos del panel

Uso: .venv/bin/python cava/obtener.py [--video ID]
Sale con código 2 si no hay vídeo nuevo (ya resumido en cava.json).
"""
import json, re, sys, urllib.request, datetime as dt, xml.etree.ElementTree as ET
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TRABAJO = RAIZ / "cava" / "trabajo"
CANAL = "UCvCCLJkQpRg0NdT3zNcI08A"  # @JoseLuisCavatv (Bolsacava)
NS = {"a": "http://www.w3.org/2005/Atom", "yt": "http://www.youtube.com/xml/schemas/2015"}


def videos_recientes():
    url = f"https://www.youtube.com/feeds/videos.xml?channel_id={CANAL}"
    raiz = ET.fromstring(urllib.request.urlopen(url, timeout=30).read())
    out = []
    for e in raiz.findall("a:entry", NS):
        out.append({
            "id": e.find("yt:videoId", NS).text,
            "titulo": e.find("a:title", NS).text,
            "publicado": e.find("a:published", NS).text,
        })
    return out


def elegir(videos):
    # El vídeo principal del día lleva «José Luis Cava» en el título; si no hay, el más reciente
    principales = [v for v in videos if "cava" in v["titulo"].lower()]
    return (principales or videos)[0]


def mercado():
    html = (RAIZ / "index.html").read_text()
    items = re.findall(r'\{s:"([^"]+)", n:"([^"]+)"', html)
    cols = ["close", "change", "Perf.W", "Perf.1M", "Perf.3M", "Perf.YTD", "SMA50", "SMA200"]
    body = json.dumps({"symbols": {"tickers": [s for s, _ in items]}, "columns": cols}).encode()
    req = urllib.request.Request("https://scanner.tradingview.com/global/scan", data=body)
    datos = {x["s"]: dict(zip(cols, x["d"])) for x in json.load(urllib.request.urlopen(req, timeout=30))["data"]}
    out = []
    for s, n in items:
        d = datos.get(s)
        if not d:
            continue
        c, a, b = d["close"], d["SMA50"], d["SMA200"]
        t = None
        if c is not None and a is not None and b is not None:
            t = "alcista" if c > a > b else "bajista" if c < a < b else "lateral"
        out.append({"s": s, "nombre": n, "precio": c, "hoy": d["change"], "1S": d["Perf.W"], "1M": d["Perf.1M"],
                    "3M": d["Perf.3M"], "año": d["Perf.YTD"], "tendencia": t})
    return out


def transcripcion(video_id):
    from youtube_transcript_api import YouTubeTranscriptApi
    tr = YouTubeTranscriptApi().fetch(video_id, languages=["es"])
    return " ".join(s.text for s in tr)


def main():
    TRABAJO.mkdir(parents=True, exist_ok=True)
    args = sys.argv[1:]
    videos = videos_recientes()
    if "--video" in args:
        vid = args[args.index("--video") + 1]
        v = next((x for x in videos if x["id"] == vid), {"id": vid, "titulo": "", "publicado": ""})
    else:
        v = elegir(videos)
        previo = RAIZ / "cava.json"
        if previo.exists() and json.loads(previo.read_text()).get("video", {}).get("id") == v["id"]:
            print(f"Sin vídeo nuevo: {v['titulo']} ya está resumido.")
            sys.exit(2)
    v["url"] = f"https://www.youtube.com/watch?v={v['id']}"
    (TRABAJO / "video.json").write_text(json.dumps(v, ensure_ascii=False, indent=1))
    texto = transcripcion(v["id"])
    (TRABAJO / "transcripcion.txt").write_text(texto)
    (TRABAJO / "mercado.json").write_text(json.dumps(mercado(), ensure_ascii=False, indent=0))
    print(f"Vídeo: {v['titulo']} ({v['publicado']}) · {len(texto)} caracteres de transcripción")
    print(f"Material en {TRABAJO}")


if __name__ == "__main__":
    main()
