#!/usr/bin/env python3
"""Angebotskarte (Einzelbild, 1080x1350) im bestehenden Gestaltungssystem.

Ausnahme, kein regulaerer Inhaltstyp: wird nur fuer befristete Angebote
gerendert und von Stefan einzeln freigegeben. Kein Seitenzaehler, damit
das Bild auf Instagram und Facebook gleich funktioniert.
"""
import json, sys
from PIL import ImageDraw
from render import font, hex2rgb, wrap, fit_font
from render_carousel import background, header, footer, rrect, W, H, MX, CW, TOP, BOT

CHIP = "Angebot bis Sonntag, 6. Dezember"
ZAHL = "40 %"
WORAUF = "auf die App und aufs Coaching"
CODE = "Code: Blackfriday40"


def card(brand):
    img = background(brand)
    header(img, brand, CHIP, 1, 1)
    d = ImageDraw.Draw(img)
    txt, dim, acc = hex2rgb(brand["text"]), hex2rgb(brand["text_dim"]), hex2rgb(brand["accent"])

    zf = font("InterDisplay-Bold", 260)
    wf, ws = fit_font(d, WORAUF, "InterDisplay-SemiBold", CW, 54, 38)
    wl = wrap(d, WORAUF, wf, CW)
    cf = font("InterDisplay-Bold", 46)

    block = 260 + 48 + len(wl) * int(ws * 1.2) + 64 + 128
    y = TOP + max(0, (BOT - TOP - block) // 2)

    d.text((W / 2, y + 130), ZAHL, font=zf, fill=acc + (255,), anchor="mm")
    y += 260 + 48

    for ln in wl:
        d.text((W / 2, y), ln, font=wf, fill=txt + (255,), anchor="ma")
        y += int(ws * 1.2)
    y += 64

    cw_ = d.textlength(CODE, font=cf)
    rrect(img, [(W - cw_) / 2 - 44, y, (W + cw_) / 2 + 44, y + 128], 28,
          acc + (34,), acc + (170,), 3)
    d.text((W / 2, y + 64), CODE, font=cf, fill=txt + (255,), anchor="mm")

    footer(img, brand, brand["url"], highlight=True)
    return img


if __name__ == "__main__":
    brand = json.load(open("brand/wfw.json", encoding="utf-8"))
    out = sys.argv[1] if len(sys.argv) > 1 else "docs/posts/a-blackfriday40.jpg"
    card(brand).convert("RGB").save(out, "JPEG", quality=90, optimize=True)
    print("gerendert:", out)
