"""Robot de fotos de Toma de Inventarios (Vibras Positivas HM).

Baja fotos reales (Unsplash; si falla, Wikimedia Commons) para el encabezado
y la galeria del servicio, y arma la imagen de vista previa (la que sale al
compartir el enlace) con la URL de Netlify. Si una foto no baja, deja la que habia.
"""
import io
import json
import os
import time
import urllib.error
import urllib.parse
import urllib.request

from PIL import Image, ImageDraw, ImageFilter, ImageFont

MALAS = ["newspaper", "poster", "advert", "logo", "map", "drawing", "diagram", "svg", "chart",
         "engraving", "illustration", "catalog", "museum", "1908", "1912", "1969", "covid", "pandemic", "empty", "fire", "flood", "protest"]

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(RAIZ, "img")
os.makedirs(IMG, exist_ok=True)
UA = {"User-Agent": "TomaDeInventarios/1.0 (Vibras Positivas HM; github.com/haroldco45/toma-de-inventarios)"}
URL_APP = "toma-de-inventarios.netlify.app"

FOTOS = {
    # Encabezado: bodega con estanterias
    "hero": {"unsplash": ["photo-1553413077-190dd305871c", "photo-1586528116311-ad8dd3c8310d", "photo-1587293852726-70cdb56c2866"],
             "commons": ["warehouse shelves pallets", "warehouse interior racks", "storage warehouse aisle"], "w": 1600, "h": 900},
    "g1": {"unsplash": ["photo-1586528116311-ad8dd3c8310d", "photo-1553413077-190dd305871c"],
           "commons": ["warehouse racks boxes", "distribution warehouse interior"], "w": 800, "h": 600},
    "g2": {"unsplash": ["photo-1542838132-92c53300491e", "photo-1578916171728-46686eac8d58"],
           "commons": ["supermarket aisle shelves", "grocery store shelves products"], "w": 800, "h": 600},
    "g3": {"unsplash": ["photo-1581783898377-1c85bf937427", "photo-1585435557343-3b092031a831"],
           "commons": ["hardware store interior shelves", "pharmacy shelves medicines", "hardware store tools aisle"], "w": 800, "h": 600},
    "g4": {"unsplash": ["photo-1604719312566-8912e9227c6a", "photo-1578916171728-46686eac8d58", "photo-1534723452862-4c874018d66d"],
           "commons": ["tienda de barrio Colombia", "corner shop shelves"], "w": 800, "h": 600},
}


def bajar(url, timeout=25):
    for intento in range(3):
        try:
            time.sleep(1.5)
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and intento < 2:
                time.sleep(15 * (intento + 1))
                continue
            raise


def abrir(data, minimo=500):
    im = Image.open(io.BytesIO(data))
    im.load()
    im = im.convert("RGB")
    # Descarta grabados y fotos viejas en blanco y negro o sepia: deben tener color
    sat = im.resize((64, 64)).convert("HSV").split()[1]
    if sum(sat.getdata()) / 4096 < 55:
        raise ValueError("foto sin color")
    if im.width < minimo or im.height < minimo * 0.55:
        raise ValueError("foto pequeña")
    return im


def de_unsplash(ids, ancho):
    for i in ids:
        try:
            return abrir(bajar(f"https://images.unsplash.com/{i}?w={ancho}&q=80&auto=format&fit=crop")), f"Unsplash {i}"
        except Exception as e:  # noqa: BLE001
            print("  unsplash falló", i, e)
    return None, None


def de_commons(consultas, ancho, minimo):
    for q in consultas:
        try:
            api = "https://commons.wikimedia.org/w/api.php?" + urllib.parse.urlencode({
                "action": "query", "format": "json", "generator": "search",
                "gsrsearch": f"filetype:bitmap {q}", "gsrnamespace": 6, "gsrlimit": 8,
                "prop": "imageinfo", "iiprop": "url", "iiurlwidth": ancho,
            })
            datos = json.loads(bajar(api))
            for p in (datos.get("query", {}).get("pages", {}) or {}).values():
                info = (p.get("imageinfo") or [{}])[0]
                url = info.get("thumburl") or info.get("url")
                titulo = p.get("title", "").lower()
                if not url or any(m in titulo for m in MALAS):
                    continue
                try:
                    return abrir(bajar(url), minimo), "Wikimedia Commons " + p.get("title", "")
                except Exception:  # noqa: BLE001
                    continue
        except Exception as e:  # noqa: BLE001
            print("  commons falló", q, e)
    return None, None


def recortar(im, w, h):
    r = max(w / im.width, h / im.height)
    im = im.resize((int(im.width * r) + 1, int(im.height * r) + 1), Image.LANCZOS)
    x = (im.width - w) // 2
    y = (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def fuente(tam, negrita=True):
    nombres = ["DejaVuSans-Bold.ttf" if negrita else "DejaVuSans.ttf"]
    for base in ["/usr/share/fonts/truetype/dejavu/", ""]:
        for n in nombres:
            try:
                return ImageFont.truetype(base + n, tam)
            except Exception:  # noqa: BLE001
                pass
    return ImageFont.load_default()



def vista_previa(foto):
    W, H = 1200, 630
    base = Image.new("RGB", (W, H), (14, 47, 68)) if foto is None else recortar(foto, W, H).filter(ImageFilter.GaussianBlur(1))
    capa = Image.new("RGBA", (W, H))
    d = ImageDraw.Draw(capa)
    for x in range(W):
        a = int(240 - 160 * (x / W))
        d.line([(x, 0), (x, H)], fill=(10, 34, 50, max(a, 70)))
    base = Image.alpha_composite(base.convert("RGBA"), capa)
    d = ImageDraw.Draw(base)
    d.rounded_rectangle([60, 66, 460, 114], 24, fill=(245, 166, 35, 255))
    d.text((84, 76), "SERVICIO PROFESIONAL", font=fuente(26), fill=(30, 20, 0))
    d.text((60, 146), "Toma de Inventarios", font=fuente(80), fill="white")
    d.text((60, 250), "Contamos tu inventario con escaner,", font=fuente(38, False), fill=(225, 238, 245))
    d.text((60, 298), "recontamos lo que no cuadra y te", font=fuente(38, False), fill=(225, 238, 245))
    d.text((60, 346), "entregamos faltantes, sobrantes y acta.", font=fuente(38, False), fill=(225, 238, 245))
    d.rounded_rectangle([60, 450, 760, 520], 18, fill=(255, 255, 255, 255))
    d.text((84, 466), URL_APP, font=fuente(34), fill=(14, 47, 68))
    d.text((60, 556), "Vibras Positivas HM  ·  WhatsApp 311 770 0431", font=fuente(28), fill=(245, 166, 35))
    return base.convert("RGB")


def main():
    creditos_p = os.path.join(IMG, "creditos.json")
    try:
        creditos = json.load(open(creditos_p, encoding="utf-8"))
    except Exception:  # noqa: BLE001
        creditos = {}
    usadas = set()
    hero = None
    for clave, c in FOTOS.items():
        destino = os.path.join(IMG, clave + ".jpg")
        if clave != "hero" and os.path.exists(destino):
            continue  # ya tiene una buena; para cambiarla, borra el archivo
        print("Foto", clave)
        ids = [i for i in c["unsplash"] if i not in usadas]
        im, f = (None, None) if c.get("primero") == "commons" else de_unsplash(ids, c["w"])
        if im is None:
            im, f = de_commons(c["commons"], c["w"], int(c["h"] * 0.8))
        if im is None:
            continue
        if f and f.startswith("Unsplash "):
            usadas.add(f.split(" ", 1)[1])
        recortar(im, c["w"], c["h"]).save(destino, "JPEG", quality=80, optimize=True)
        creditos[clave] = f
        if clave == "hero":
            hero = im
    if hero is None:
        try:
            hero = Image.open(os.path.join(IMG, "hero.jpg")).convert("RGB")
        except Exception:  # noqa: BLE001
            hero = None
    vista_previa(hero).save(os.path.join(RAIZ, "og-inventarios.jpg"), "JPEG", quality=86, optimize=True)
    json.dump(creditos, open(creditos_p, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("Listo")


if __name__ == "__main__":
    main()
