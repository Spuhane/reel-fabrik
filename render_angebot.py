#!/usr/bin/env python3
"""Angebotskarte (Einzelbild, 1080x1350).

Ausnahme, kein regulaerer Inhaltstyp: nur fuer befristete Angebote, von
Stefan einzeln freigegeben. Kein Seitenzaehler, damit das Bild auf
Instagram und Facebook gleich funktioniert.

Gestaltung nach dem Vorbild der Angebotsbanner vom Juli 2026: Verlaufs-
zahl, Frist-Badge, Leistungskacheln, Preis-Button. Marken-Badge bleibt
gerade (STYLE.md). Typografisch, ohne Stockfoto.
"""
import json, sys
from PIL import Image, ImageDraw, ImageFilter
import numpy as np
from render import font, hex2rgb, wrap, fit_font
from render_carousel import background, header, footer, rrect, ellipse_a, W, H, MX, CW, TOP, BOT

KICKER = "BLACK WEEK"
HEAD = "SPARE"
ZAHL = "40%"
SUB = "AUF ALLES"
BADGE = ["NUR BIS", "06.12."]
KACHELN = [
    ("buch", "Über 1.300 Fragen", "mit Erklärung zu jeder Antwort"),
    ("doc", "Original-Prüfungen", "realitätsnah und optimal vorbereitet"),
    ("ziel", "Strategien & Quiz", "effektiver lernen, Wissen behalten"),
    ("app", "App & Webversion", "lernen, wann und wo du willst"),
]
ALT, NEU = "statt 49,99 €", "nur 29,99 €"
CODE = "Code: Blackfriday40"


def gradient_text(img, xy, text, fnt, c1, c2, anchor="la"):
    """Text mit Farbverlauf: Maske zeichnen, Verlauf hindurchlegen."""
    mask = Image.new("L", img.size, 0)
    ImageDraw.Draw(mask).text(xy, text, font=fnt, fill=255, anchor=anchor)
    bbox = mask.getbbox()
    grad = Image.new("RGBA", img.size, c1 + (255,))
    if bbox:
        x0, _, x1, _ = bbox
        span = max(1, x1 - x0)
        ramp = np.zeros((img.size[1], img.size[0], 4), dtype=np.uint8)
        t = np.clip((np.arange(img.size[0]) - x0) / span, 0, 1)
        for i in range(3):
            ramp[:, :, i] = (c1[i] + (c2[i] - c1[i]) * t).astype(np.uint8)[None, :]
        ramp[:, :, 3] = 255
        grad = Image.fromarray(ramp)
    img.paste(grad, (0, 0), mask)


def glow(img, box, color, strength=120, blur=48):
    layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    ImageDraw.Draw(layer).ellipse(box, fill=color + (strength,))
    img.alpha_composite(layer.filter(ImageFilter.GaussianBlur(blur)))


def icon(d, kind, x, y, col):
    """Schlichte gezeichnete Symbole, 44x44 ab (x, y)."""
    if kind == "buch":
        d.rounded_rectangle([x, y + 4, x + 40, y + 40], 5, outline=col + (255,), width=4)
        d.line([x + 20, y + 8, x + 20, y + 36], fill=col + (255,), width=4)
    elif kind == "doc":
        d.rounded_rectangle([x + 2, y, x + 34, y + 42], 5, outline=col + (255,), width=4)
        d.line([x + 12, y + 24, x + 19, y + 31, x + 32, y + 14], fill=col + (255,), width=5,
               joint="curve")
    elif kind == "ziel":
        for r in (21, 13, 5):
            d.ellipse([x + 21 - r, y + 21 - r, x + 21 + r, y + 21 + r],
                      outline=col + (255,), width=4)
    elif kind == "app":
        d.rounded_rectangle([x, y + 4, x + 24, y + 42], 5, outline=col + (255,), width=4)
        d.rounded_rectangle([x + 18, y, x + 42, y + 30], 4, outline=col + (255,), width=4)


def card(brand):
    img = background(brand)
    header(img, brand, None, 1, 1)
    d = ImageDraw.Draw(img)
    txt, dim = hex2rgb(brand["text"]), hex2rgb(brand["text_dim"])
    acc, vio = hex2rgb(brand["accent"]), hex2rgb(brand["secondary"])

    # ---- Hero ----
    y = 250
    d.text((MX, y), KICKER, font=font("InterDisplay-Bold", 34), fill=acc + (255,), anchor="la")
    y += 48
    d.text((MX, y), HEAD, font=font("InterDisplay-Bold", 64), fill=txt + (255,), anchor="la")
    y += 76
    zf = font("InterDisplay-Bold", 160)
    glow(img, [MX - 10, y + 10, MX + 350, y + 180], acc, 85, 56)
    gradient_text(img, (MX - 6, y), ZAHL, zf, acc, vio)
    d = ImageDraw.Draw(img)
    y += 170
    d.text((MX, y), SUB, font=font("InterDisplay-Bold", 64), fill=txt + (255,), anchor="la")

    # ---- Frist-Badge ----
    bx, by, br = W - MX - 108, 408, 108
    glow(img, [bx - br, by - br, bx + br, by + br], vio, 110, 44)
    d = ImageDraw.Draw(img)
    d.ellipse([bx - br, by - br, bx + br, by + br], outline=vio + (255,), width=6)
    ellipse_a(img, [bx - br + 6, by - br + 6, bx + br - 6, by + br - 6], (10, 10, 14, 215))
    d = ImageDraw.Draw(img)
    d.text((bx, by - 28), BADGE[0], font=font("InterDisplay-SemiBold", 30),
           fill=dim + (255,), anchor="mm")
    d.text((bx, by + 24), BADGE[1], font=font("InterDisplay-Bold", 52),
           fill=acc + (255,), anchor="mm")

    # ---- Leistungskacheln 2x2 ----
    gap, tw, th, ty0 = 20, (CW - 20) // 2, 152, 652
    tf, sf = font("InterDisplay-SemiBold", 31), font("Inter-Medium", 24)
    for i, (kind, titel, unter) in enumerate(KACHELN):
        cx = MX + (i % 2) * (tw + gap)
        cy = ty0 + (i // 2) * (th + gap)
        rrect(img, [cx, cy, cx + tw, cy + th], 22, (255, 255, 255, 12), (255, 255, 255, 36), 2)
        d = ImageDraw.Draw(img)
        icon(d, kind, cx + 24, cy + 26, acc)
        tx = cx + 86
        d.text((tx, cy + 34), titel, font=tf, fill=txt + (255,), anchor="la")
        yy = cy + 80
        for ln in wrap(d, unter, sf, tw - 86 - 24 + 62)[:2]:
            d.text((cx + 24, yy), ln, font=sf, fill=dim + (255,), anchor="la")
            yy += 32

    # ---- Preis-Button ----
    py = ty0 + 2 * th + gap + 30
    rrect(img, [MX, py, W - MX, py + 110], 55, acc + (255,))
    d = ImageDraw.Draw(img)
    af, nf = font("Inter-Medium", 32), font("InterDisplay-Bold", 48)
    aw, nw = d.textlength(ALT, font=af), d.textlength(NEU, font=nf)
    x = (W - (aw + 28 + nw)) / 2
    d.text((x, py + 55), ALT, font=af, fill=(92, 42, 8, 255), anchor="lm")
    d.line([x, py + 55, x + aw, py + 55], fill=(92, 42, 8, 255), width=3)
    d.text((x + aw + 28, py + 55), NEU, font=nf, fill=(16, 10, 6, 255), anchor="lm")

    d.text((W / 2, py + 148), CODE, font=font("InterDisplay-SemiBold", 34),
           fill=txt + (255,), anchor="mm")

    footer(img, brand, brand["url"])
    return img


if __name__ == "__main__":
    brand = json.load(open("brand/wfw.json", encoding="utf-8"))
    out = sys.argv[1] if len(sys.argv) > 1 else "docs/posts/a-blackweek40.jpg"
    card(brand).convert("RGB").save(out, "JPEG", quality=92, optimize=True)
    print("gerendert:", out)
