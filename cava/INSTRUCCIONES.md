# Lectura diaria de José Luis Cava para el Panel de mercados

Cada día laborable, José Luis Cava sube un vídeo a su canal de YouTube «Bolsacava» (@JoseLuisCavatv). El vídeo principal lleva «José Luis Cava» en el título. Esta tarea resume ese vídeo en `cava.json`. El panel (`index.html`) lo enseña en la sección «Lectura del día» y en las tarjetas de los activos que menciona.

## Pasos

1. Prepara el material desde la carpeta `~/Proyectos/panel-bolsa`:
   `.venv/bin/python -W ignore cava/obtener.py`
   - Si sale con código 2 («Sin vídeo nuevo»), termina: no hay nada que hacer.
   - Si falla la transcripción (YouTube a veces bloquea o el vídeo aún no tiene subtítulos), termina e informa del error en una línea.
2. Lee `cava/trabajo/video.json`, `cava/trabajo/transcripcion.txt` (texto automático, con errores de reconocimiento de voz) y `cava/trabajo/mercado.json` (cifras actuales del panel; porcentajes en %).
3. Reescribe `cava.json` con el formato de abajo. Antes de escribirlo, lee el `cava.json` actual para conservar su `historial`.
4. Comprueba el resultado con `python3 -I cava/validar.py` y corrige lo que diga hasta que salga «correcto».
5. Publica con `./publicar.sh "Lectura de Cava DD-MM"`.
6. Termina con una línea: título del vídeo y tono.

## Formato de cava.json

```json
{
  "generado": "fecha y hora ISO con zona, p. ej. 2026-12-07T15:31:00+01:00",
  "video": {"id": "...", "titulo": "...", "publicado": "...", "url": "https://www.youtube.com/watch?v=..."},
  "titular": "Una frase (máx. 220 caracteres) con la idea central del vídeo",
  "tono": "alcista | bajista | prudente | mixto",
  "tono_txt": "Una frase corta (máx. 160) que explique el tono",
  "claves": ["3 a 6 ideas del vídeo, cada una de una o dos frases (máx. 240 caracteres)"],
  "activos": [
    {"s": "símbolo EXACTO de mercado.json, o null si no está en el panel", "nombre": "nombre corto",
     "lectura": "alcista | bajista | vigilar | neutral", "nota": "qué dice de él (máx. 200)"}
  ],
  "niveles": [{"activo": "...", "nivel": "49.000", "tipo": "soporte | resistencia | objetivo | ruptura falsa | …", "nota": "por qué"}],
  "encaje": ["1 a 5 frases que comparan lo que dice con las cifras de mercado.json"],
  "historial": [{"fecha": "AAAA-MM-DD del vídeo", "id": "...", "titulo": "...", "tono": "..."}]
}
```

- `activos`: máximo 8, solo los que trata de verdad. Para los índices y sectores, usa el símbolo del panel (S&P 500 = `SP:SPX`, Nasdaq 100 = `NASDAQ:NDX`, IBEX = `BME:IBC`, oro = `TVC:GOLD`, bitcoin = `BITSTAMP:BTCUSD`, bono EE. UU. 10 años = `TVC:US10Y`, etc.). Si no está en el panel, pon `"s": null`.
- `niveles`: solo las cifras que él da (soportes, resistencias, objetivos). Escríbelas como él las dice, en formato español. Pon `[]` si no da ninguna.
- `encaje`: hechos del panel, con cifras de `mercado.json` en formato español (coma decimal, signo menos «−», «%»). Por ejemplo: «Bitcoin ya está por debajo de los 49.000 que marca: 44.723 $, −44 % en un mes». Di si las cifras le dan la razón o no, sin opinar sobre qué hacer.
- `historial`: pon el vídeo nuevo el primero y deja los anteriores debajo (máximo 30). No dupliques el mismo `id`.

## Estilo

- Español claro, frases cortas, voz activa.
- Resume con tus palabras: nada de copiar frases largas del vídeo. Como mucho, una cita corta entre comillas.
- Son opiniones de Cava: atribúyelas («cree», «ve», «espera»). No añadas recomendaciones de compra o venta propias.
- Ignora saludos, bromas y publicidad del vídeo.
