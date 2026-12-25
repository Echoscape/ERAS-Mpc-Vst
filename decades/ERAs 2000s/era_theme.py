"""era_theme.py - the 2000s look for ERAs: gunmetal diamond plate, chrome Y2K bubbles, blackletter and tech type."""
import math
import numpy as np

THEME = {
    "decade": "2000s", "short": "'00s", "code_digit": "00", "pedal_tag": "Y2K READY",
    "fonts": {"logo": "UnifrakturMaguntia-Book.ttf", "title": "Michroma-Regular.ttf", "label": "Oswald-VF.ttf",
              "brand": "Michroma-Regular.ttf"},
    "panel": {"style": "brushed", "base": (78, 82, 92), "trim": (200, 206, 220), "header_text": (230, 236, 250),
              "well": (12, 13, 16, 240), "well_rim": (220, 230, 255, 55), "well_line": (150, 200, 255, 120)},
    "colours": {"input": (230, 220, 120), "pitch": (170, 110, 255), "dist": (255, 110, 40), "delay": (235, 240, 250),
                "mod": (80, 190, 255), "amp": (255, 60, 60), "cab": (120, 230, 120), "dyn": (60, 110, 230),
                "reverb": (80, 220, 220), "master": (190, 200, 230)},
    "amp_tolex": (20, 20, 22), "amp_grille": (30, 30, 34), "amp_piping": (210, 214, 224), "amp_panel": (160, 166, 178),
    "amp_knob": (20, 20, 22), "amp_label": (16, 16, 20), "amp_logo": (220, 230, 255), "cab_cloth": (28, 28, 30),
    "cab_speakers": 4,
    "strip_face": (170, 176, 188), "strip_knob": (30, 30, 34), "strip_text": (20, 22, 26), "strip_name": "BOUTIQUE CHANNEL",
    "tape_face": (150, 156, 168), "tape_reel": (210, 214, 224), "tape_text": (20, 22, 28), "tape_name": "HARD DISK + TAPE",
    "kit": {"accent": "ff7ec8ff", "background": "ff0a0b0e", "text": "fff0f4fa", "muted": "ffbcc6d6"},
}


def diamond(img, A, x0, y0, x1, y1, alpha=40):
    W, H = A.W, A.H
    c = A.Cairo(W, H); cr = c.ctx
    for y in range(y0, y1, 22):
        for x in range(x0 + (11 if (y // 22) % 2 else 0), x1, 22):
            cr.save(); cr.translate(x, y); cr.rotate(math.pi / 4)
            c.rgba((255, 255, 255, alpha)); cr.rectangle(-6, -1.6, 12, 3.2); cr.fill()
            c.rgba((0, 0, 0, alpha)); cr.rectangle(-6, 1.6, 12, 1.4); cr.fill()
            cr.restore()
    img.alpha_composite(c.image())


def panel_motif(img, page, A):
    diamond(img, A, 10, 10, 630, A.H - 10, 26)


def right_motif(img, page, A):
    W, H = A.W, A.H
    c = A.Cairo(W, H); cr = c.ctx
    import random
    rnd = random.Random(hash(page) % 50)
    for _ in range(14):
        x, y, r = rnd.uniform(660, 1260), rnd.uniform(20, 600), rnd.uniform(10, 40)
        c.rgba((150, 200, 255, 16)); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
        c.rgba((255, 255, 255, 22)); cr.set_line_width(1.5); cr.arc(x, y, r, 0, 2 * math.pi); cr.stroke()
    img.alpha_composite(c.image())


def main_background(img, A):
    W, H = A.W, A.H
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    t = (yy / 185.0 * 2.0 + A.fbm(W, H, 260, 3, 4) * 1.4) % 1.0
    chrome = A.colorize(t, [(0, (30, 32, 40)), (0.25, (190, 200, 220)), (0.45, (250, 252, 255)), (0.5, (60, 64, 80)),
                            (0.75, (140, 150, 170)), (1, (30, 32, 40))])
    img.alpha_composite(A.to_img(chrome))
    base = A.panel_texture("brushed", 6)
    m = A.rounded_mask(W, H, (8, 180, W - 16, H - 188), 12)
    img.paste(A.to_img(base), (0, 0), m)
    diamond(img, A, 10, 184, W - 10, H - 10, 24)
    c = A.Cairo(W, H); cr = c.ctx
    c.rgba((200, 206, 220, 255)); cr.set_line_width(3); A.rr(cr, 10, 182, W - 20, H - 192, 11); cr.stroke()
    img.alpha_composite(c.image())


def main_logo(img, A):
    W, H = A.W, A.H
    f = A.font("UnifrakturMaguntia-Book.ttf", 120)
    img.alpha_composite(A.text_layer(W, H, (552, 98), "ERAs", f, (0, 0, 0, 200), "mm"))
    img.alpha_composite(A.text_layer(W, H, (548, 94), "ERAs", f, (20, 22, 28, 255), "mm", stroke=3, stroke_fill=(230, 236, 250, 255)))
    g = A.font("Michroma-Regular.ttf", 46)
    A.glow_text(img, (850, 100), "2000s", g, (120, 200, 255), True, blur_r=5)
    s = A.font("Michroma-Regular.ttf", 15)
    img.alpha_composite(A.text_layer(W, H, (640, 165), "ECHOSCAPE  ·  DECADE MULTI-FX", s, (20, 22, 30, 255), "mm"))

THEME["pedal_style"] = "lcd"
