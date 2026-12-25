"""era_theme.py - the 2020s look for ERAs: dark frosted glass, aurora gradients, wide modern type."""
import math
import numpy as np

THEME = {
    "decade": "2020s", "short": "'20s", "code_digit": "20", "pedal_tag": "MODELED IN THE '20s",
    "fonts": {"logo": "Unbounded-VF.ttf", "title": "Syne-VF.ttf", "label": "Oswald-VF.ttf", "brand": "Unbounded-VF.ttf"},
    "panel": {"style": "gradient", "base": (34, 30, 52), "base2": (14, 22, 34), "trim": (120, 255, 210),
              "header_text": (220, 255, 245), "well": (8, 10, 16, 228), "well_rim": (160, 255, 230, 40),
              "well_line": (120, 255, 210, 110)},
    "colours": {"input": (255, 230, 120), "pitch": (190, 120, 255), "dist": (255, 130, 70), "delay": (230, 240, 255),
                "mod": (90, 220, 255), "amp": (255, 80, 140), "cab": (110, 255, 180), "dyn": (110, 140, 255),
                "reverb": (120, 255, 230), "master": (200, 170, 255)},
    "amp_tolex": (30, 30, 34), "amp_grille": (20, 20, 24), "amp_piping": (120, 255, 210), "amp_panel": (40, 42, 50),
    "amp_knob": (230, 232, 240), "amp_label": (220, 230, 240), "amp_logo": (120, 255, 210), "cab_cloth": (26, 26, 30),
    "cab_speakers": 2,
    "strip_face": (36, 38, 48), "strip_knob": (230, 232, 240), "strip_text": (200, 255, 240), "strip_name": "MODERN CHANNEL",
    "tape_face": (36, 38, 48), "tape_reel": (90, 96, 110), "tape_text": (200, 255, 240), "tape_name": "HYBRID MASTER",
    "kit": {"accent": "ff78ffd2", "background": "ff07090d", "text": "ffeefcff", "muted": "ffb4cad2"},
}


def aurora(W, H, A, seed=1):
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    n = A.fbm(W, H, 300, 3, seed)
    t = (xx / W * 0.8 + n * 0.9 + np.sin(yy * 0.01) * 0.1) % 1.0
    return A.colorize(t, [(0, (40, 20, 90)), (0.3, (30, 160, 200)), (0.55, (120, 255, 210)), (0.8, (200, 90, 255)), (1, (40, 20, 90))])


def panel_motif(img, page, A):
    W, H = A.W, A.H
    rgb = aurora(W, H, A, hash(page) % 30)
    from PIL import Image
    a = A.to_img(rgb, np.full((H, W), 0.18, np.float32))
    m = A.rounded_mask(W, H, (6, 6, 628, H - 12), 18)
    layer = Image.new("RGBA", (W, H), (0, 0, 0, 0)); layer.paste(a, (0, 0), m)
    img.alpha_composite(layer)


def right_motif(img, page, A):
    W, H = A.W, A.H
    c = A.Cairo(W, H); cr = c.ctx
    for k in range(0, 640, 40):
        c.rgba((120, 255, 210, 10)); cr.set_line_width(1); cr.move_to(640 + k, 0); cr.line_to(640 + k, H); cr.stroke()
    for k in range(0, H, 40):
        c.rgba((120, 255, 210, 10)); cr.move_to(640, k); cr.line_to(1280, k); cr.stroke()
    img.alpha_composite(c.image())


def main_background(img, A):
    W, H = A.W, A.H
    img.alpha_composite(A.to_img(aurora(W, H, A, 3) * 0.85))
    base = A.panel_texture("gradient", 2)
    m = A.rounded_mask(W, H, (8, 180, W - 16, H - 188), 24)
    img.paste(A.to_img(base), (0, 0), m)
    c = A.Cairo(W, H); cr = c.ctx
    c.rgba((120, 255, 210, 200)); cr.set_line_width(2); A.rr(cr, 10, 182, W - 20, H - 192, 23); cr.stroke()
    img.alpha_composite(c.image())


def main_logo(img, A):
    W, H = A.W, A.H
    c = A.Cairo(W, H); cr = c.ctx
    c.rgba((8, 10, 16, 170)); A.rr(cr, 300, 24, 680, 140, 30); cr.fill()
    c.rgba((255, 255, 255, 60)); cr.set_line_width(1.5); A.rr(cr, 300, 24, 680, 140, 30); cr.stroke()
    img.alpha_composite(c.image())
    f = A.font("Unbounded-VF.ttf", 86)
    img.alpha_composite(A.text_layer(W, H, (520, 90), "ERAs", f, (240, 255, 250, 255), "mm"))
    g = A.font("Syne-VF.ttf", 54)
    A.glow_text(img, (810, 92), "2020s", g, (120, 255, 210), True, blur_r=5)
    s = A.font("Syne-VF.ttf", 18)
    img.alpha_composite(A.text_layer(W, H, (640, 146), "ECHOSCAPE  ·  DECADE MULTI-FX", s, (200, 230, 240, 255), "mm"))

THEME["pedal_style"] = "holo"; THEME["tape_style"] = "neonline"; THEME["amp_style"] = "holo"; THEME["cab_style"] = "holo"
