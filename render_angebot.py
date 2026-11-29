#!/usr/bin/env python3
"""Angebotskarte (Einzelbild, 1080x1350) im bestehenden Gestaltungssystem.

Ausnahme, kein regulaerer Inhaltstyp: wird nur fuer befristete Angebote
gerendert und von Stefan einzeln freigegeben. Kein Seitenzaehler, damit
das Bild auf Instagram und Facebook gleich funktioniert.

Infodichte nach dem Vorbild der Angebotsbanner vom Juli 2026: Leistungen,
Preis, Frist, Code. Typografisch, ohne Stockfoto.
"""
import json, sys
from PIL import ImageDraw
from render import font, hex2rgb, wrap, fit_font
from render_carousel import background, header, footer, rrect, W, H, MX, CW, TOP, BOT

CHIP = "Black Week · nur bis 6. Dezember"
HEAD = "Spare 40 % auf alles"
LEISTUNGEN = [
    ("Über 1.300 Prüfungsfragen", "mit Erklärung zu jeder Antwort"),
    ("Original-Prüfungen", "realitätsnah und optimal vorbereitet"),
    ("Strategien & Quiz", "effektiver lernen, Wissen behalten"),
    ("App & Webversion", "lernen, wann und wo du willst"),
]
ALT, NEU = "statt 49,99 €", "jetzt 29,99 €"
CODE = "Code: Blackfriday40"


def card(brand):
    img = background(brand)
    header(img, brand, CHIP, 1, 1)
    d = ImageDraw.Draw(img)
    txt, dim, acc = hex2rgb(brand["text"]), hex2rgb(brand["text_dim"]), hex2rgb(brand["accent"])

    hf, hs = fit_font(d, HEAD, "InterDisplay-Bold", CW, 88, 54)
    hl = wrap(d, HEAD, hf, CW)
    tf = font("InterDisplay-SemiBold", 36)
    sf = font("Inter-Medium", 29)
    af = font("Inter-Medium", 38)
    nf = font("InterDisplay-Bold", 54)
    cf = font("InterDisplay-SemiBold", 34)

    rowh = 92
    block = len(hl) * int(hs * 1.2) + 44 + len(LEISTUNGEN) * rowh + 44 + 140 + 24 + 46
    y = TOP + max(0, (BOT - TOP - block) // 2)

    for ln in hl:
        d.text((MX, y), ln, font=hf, fill=txt + (255,), anchor="la")
        y += int(hs * 1.2)
    y += 44

    for titel, unter in LEISTUNGEN:
        d.ellipse([MX, y + 9, MX + 14, y + 23], fill=acc + (255,))
        d.text((MX + 38, y + 16), titel, font=tf, fill=txt + (255,), anchor="lm")
        d.text((MX + 38, y + 58), unter, font=sf, fill=dim + (255,), anchor="lm")
        y += rowh
    y += 44

    rrect(img, [MX, y, W - MX, y + 140], 28, acc + (34,), acc + (170,), 3)
    aw = d.textlength(ALT, font=af)
    nw = d.textlength(NEU, font=nf)
    gap = 36
    x = (W - (aw + gap + nw)) / 2
    d.text((x, y + 70), ALT, font=af, fill=dim + (255,), anchor="lm")
    d.line([x, y + 70, x + aw, y + 70], fill=dim + (255,), width=3)
    d.text((x + aw + gap, y + 70), NEU, font=nf, fill=txt + (255,), anchor="lm")
    y += 140 + 24

    d.text((W / 2, y + 23), CODE, font=cf, fill=acc + (255,), anchor="mm")

    footer(img, brand, brand["url"], highlight=True)
    return img


if __name__ == "__main__":
    brand = json.load(open("brand/wfw.json", encoding="utf-8"))
    out = sys.argv[1] if len(sys.argv) > 1 else "docs/posts/a-blackweek40.jpg"
    card(brand).convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print("gerendert:", out)
