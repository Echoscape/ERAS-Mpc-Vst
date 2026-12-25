"""Era-specific pedal and tape-machine looks, after the user's FLOW GUI pedal sheets.

Every pedal keeps the same footprint (PX, PY, PW, PH) so the glowing outline and Q-Link strips still line up.
Styles: neon (1980s), grunge (1990s), lcd (2000s), worn (2010s), cyber (2020s).
Tape styles: stencil (1990s), neonline (2020s).
Original artwork only: generic shapes, no real brand names.
"""
import math
import random

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

A = None  # the art module, set by bind()


def bind(art_module):
    global A
    A = art_module


def _g(c):
    return tuple(v / 255 for v in c)


def _body(c, x, y, w, h, top, bot, r=26):
    cr = c.ctx
    c.rgba((0, 0, 0, 200)); A.rr(cr, x + 6, y + 10, w, h, r); cr.fill()
    g = A.cairo.LinearGradient(x, y, x + w * 0.4, y + h)
    g.add_color_stop_rgb(0, *_g(top)); g.add_color_stop_rgb(1, *_g(bot))
    cr.set_source(g); A.rr(cr, x, y, w, h, r); cr.fill()


def _footswitch(c, cx, cy, r=34):
    cr = c.ctx
    c.rgba((0, 0, 0, 150)); cr.arc(cx + 2, cy + 5, r + 6, 0, 2 * math.pi); cr.fill()
    c.rgba((90, 90, 96, 255)); cr.arc(cx, cy, r + 6, 0, 2 * math.pi); cr.fill()      # hex nut ring
    g = A.cairo.RadialGradient(cx - r * 0.35, cy - r * 0.4, 2, cx, cy, r)
    g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.5, 0.72, 0.72, 0.76); g.add_color_stop_rgb(1, 0.32, 0.32, 0.36)
    cr.set_source(g); cr.arc(cx, cy, r, 0, 2 * math.pi); cr.fill()
    c.rgba((255, 255, 255, 90)); cr.set_line_width(2); cr.arc(cx, cy, r * 0.62, 0, 2 * math.pi); cr.stroke()


def _jacks(c, x, y, w, h):
    cr = c.ctx
    for jx in (x - 10, x + w - 4):
        c.rgba((150, 150, 156, 255)); A.rr(cr, jx, y + h * 0.28, 14, 46, 4); cr.fill()
        c.rgba((60, 60, 66, 255)); A.rr(cr, jx + 3, y + h * 0.28 + 6, 8, 34, 3); cr.fill()


def _knobs_row(c, x, y, w, knobs, cy, r, cap, skirt, ring=None, lit=False):
    n = len(knobs)
    xs = []
    for i in range(n):
        kx = x + w * (i + 0.5) / n
        xs.append(kx)
        if ring:
            c.rgba(ring + (255 if lit else 110,)); c.ctx.set_line_width(4)
            c.ctx.arc(kx, cy, r + 8, math.radians(135), math.radians(135 + 200 + i * 20)); c.ctx.stroke()
        A.knob_cap(c, kx, cy, r, cap=cap, skirt=skirt, angle=-2.2 + i * 0.9)
    return xs


def _text(cv, xy, s, fnt, col, anchor="mm"):
    cv.alpha_composite(A.text_layer(A.W, A.H, xy, s, fnt, col, anchor))


def _neon_text(cv, xy, s, fnt, col, lit):
    A.glow_text(cv, xy, s, fnt, col if lit else A.shade(col, 0.55), lit, blur_r=8)


def _noise_paint(cv, rect, base, rust, seed, amount=0.55, radius=26):
    """Worn paint: base colour with blotches of rust/primer, clipped to a rounded rect."""
    x, y, w, h = rect
    n = A.fbm(A.W, A.H, 60, 5, seed)
    n = (n - n.min()) / max(1e-6, n.max() - n.min())
    spots = np.clip((n - (1 - amount)) * 4.0, 0, 1)[..., None]
    grain = (0.88 + 0.24 * A.fbm(A.W, A.H, 3, 2, seed + 5))[..., None]
    rgb = (np.array(base, np.float32) * (1 - spots) + np.array(rust, np.float32) * spots) * grain
    m = A.rounded_mask(A.W, A.H, (x, y, w, h), radius)
    cv.alpha_composite(A.to_img(np.clip(rgb, 0, 255), np.asarray(m)))


# ================================================================================================ pedals
def pedal_neon(cv, colour, code, name, knobs, lit):
    """1980s: purple lacquer, cyan-ringed knobs, neon sine wave and neon scan lines."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    body = A.mixc((70, 50, 140), colour, 0.35)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    _jacks(c, x, y, w, h)
    _body(c, x, y, w, h, A.shade(body, 1.25), A.shade(body, 0.7))
    ring = A.mixc(colour, (80, 230, 255), 0.5)
    c.rgba(ring + (200 if lit else 90,)); cr.set_line_width(3); A.rr(cr, x + 12, y + 12, w - 24, h - 24, 18); cr.stroke()
    xs = _knobs_row(c, x + 14, y, w - 28, knobs, y + 80, 24, (30, 40, 60), (40, 170, 220), ring=(90, 230, 255), lit=lit)
    # Neon sine wave.
    c.rgba(ring + (255 if lit else 120,)); cr.set_line_width(4)
    for k in range(0, 241, 3):
        px = x + 45 + k; py = y + 200 + 16 * math.sin(k / 240 * 6 * math.pi)
        (cr.move_to if k == 0 else cr.line_to)(px, py)
    cr.stroke()
    # Label box.
    c.rgba((20, 14, 40, 255)); A.rr(cr, x + 34, y + 238, w - 68, 70, 12); cr.fill()
    c.rgba(colour + (255 if lit else 130,)); cr.set_line_width(3); A.rr(cr, x + 34, y + 238, w - 68, 70, 12); cr.stroke()
    # Neon scan lines across the lower half.
    for k in range(7):
        yy = y + 400 + k * 14
        c.rgba(colour + (230 if lit else 80,)); cr.set_line_width(2.5); cr.move_to(x + 26, yy); cr.line_to(x + w - 26, yy); cr.stroke()
    c.rgba(A.shade(body, 0.6) + (255,)); A.rr(cr, x + w / 2 - 70, y + 392, 140, 110, 14); cr.fill()
    _footswitch(c, x + w / 2, y + 450)
    lay = c.image()
    if lit:
        cv.alpha_composite(A.glow(lay, 10, 0.5))
    cv.alpha_composite(lay)
    for kx, lab in zip(xs, knobs):
        _text(cv, (kx, y + 128), lab, A.F("label", 14), (220, 240, 255, 255))
    _neon_text(cv, (x + w / 2, y + 273), name, A.F("title", 26 if len(name) < 11 else 19), colour, lit)
    _text(cv, (x + w / 2, y + 340), "ERAs  " + code, A.F("label", 16), (200, 210, 255, 255))
    _text(cv, (x + w / 2, y + 364), A.T["pedal_tag"], A.F("label", 12), (170, 170, 220, 255))
    A.led(cv, x + w / 2, y + 160, (255, 40, 60), lit, 7)


def pedal_grunge(cv, colour, code, name, knobs, lit):
    """1990s: chipped army/rust paint, chicken-head knobs, taped stencil label, hazard stripes."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    seed = sum(map(ord, name))
    base = A.mixc(colour, (110, 120, 80), 0.35)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    _jacks(c, x, y, w, h)
    c.rgba((0, 0, 0, 200)); A.rr(cr, x + 6, y + 10, w, h, 22); cr.fill()
    cv.alpha_composite(c.image())
    _noise_paint(cv, (x, y, w, h), base, (120, 64, 34), seed, 0.42, 22)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    rnd = random.Random(seed)
    for _ in range(40):                                    # scratches
        sx_, sy_ = x + rnd.uniform(10, w - 10), y + rnd.uniform(10, h - 10)
        c.rgba((235, 225, 200, rnd.randint(40, 110))); cr.set_line_width(rnd.uniform(0.6, 1.6))
        cr.move_to(sx_, sy_); cr.line_to(sx_ + rnd.uniform(-30, 30), sy_ + rnd.uniform(-8, 8)); cr.stroke()
    c.rgba((0, 0, 0, 110)); cr.set_line_width(3); A.rr(cr, x + 2, y + 2, w - 4, h - 4, 20); cr.stroke()
    # Chicken-head knobs.
    n = len(knobs); xs = []
    for i in range(n):
        kx = x + 20 + (w - 40) * (i + 0.5) / n; ky = y + 84; xs.append(kx)
        c.rgba((10, 10, 10, 160)); cr.arc(kx + 2, ky + 4, 26, 0, 2 * math.pi); cr.fill()
        c.rgba((28, 24, 22, 255)); cr.arc(kx, ky, 24, 0, 2 * math.pi); cr.fill()
        a = -2.3 + i * 0.85
        cr.save(); cr.translate(kx, ky); cr.rotate(a + math.pi / 2)
        c.rgba((44, 38, 34, 255)); cr.move_to(-10, 14); cr.line_to(0, -34); cr.line_to(10, 14); cr.close_path(); cr.fill()
        c.rgba((235, 230, 215, 255)); cr.set_line_width(3); cr.move_to(0, -6); cr.line_to(0, -30); cr.stroke()
        cr.restore()
    # Toggle switch.
    c.rgba((180, 180, 186, 255)); cr.arc(x + w / 2, y + 170, 9, 0, 2 * math.pi); cr.fill()
    c.rgba((210, 210, 214, 255)); cr.set_line_width(5); cr.move_to(x + w / 2, y + 170); cr.line_to(x + w / 2 + 8, y + 150); cr.stroke()
    # Hazard stripes band.
    bx, by, bw, bh = x + 20, y + 380, w - 40, 150
    cr.save(); A.rr(cr, bx, by, bw, bh, 10); cr.clip()
    c.rgba((230, 190, 40, 255)); cr.rectangle(bx, by, bw, bh); cr.fill()
    c.rgba((20, 20, 18, 255))
    for k in range(-6, 14):
        x0 = bx + k * 34
        cr.move_to(x0, by + bh); cr.line_to(x0 + 17, by + bh); cr.line_to(x0 + 17 + bh, by); cr.line_to(x0 + bh, by); cr.close_path(); cr.fill()
    cr.restore()
    cv.alpha_composite(c.image())
    # Rub the stripes a bit with grime.
    _grime(cv, (bx, by, bw, bh), seed + 9)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    # Taped paper label, slightly rotated.
    cr.save(); cr.translate(x + w / 2, y + 268); cr.rotate(-0.04)
    c.rgba((0, 0, 0, 90)); cr.rectangle(-122, -40, 248, 86); cr.fill()
    c.rgba((236, 226, 196, 255)); cr.rectangle(-124, -44, 248, 84); cr.fill()
    c.rgba((210, 205, 190, 170))
    for tx in (-134, 104):
        cr.rectangle(tx, -50, 30, 22); cr.fill()
    cr.restore()
    _footswitch(c, x + w / 2, y + 455, 32)
    cv.alpha_composite(c.image())
    for kx, lab in zip(xs, knobs):
        _text(cv, (kx, y + 134), lab, A.F("label", 14), (240, 232, 210, 255))
    lab_layer = Image.new("RGBA", (A.W, A.H), (0, 0, 0, 0))
    lab_layer.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 258), name, A.F("logo", 28 if len(name) < 11 else 21), (30, 26, 24, 255), "mm"))
    lab_layer.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 292), "ERAs " + code + "  ·  " + A.T["pedal_tag"], A.F("title", 12), (70, 60, 50, 255), "mm"))
    cv.alpha_composite(lab_layer.rotate(2.3, center=(x + w / 2, y + 268), resample=Image.BICUBIC))
    A.led(cv, x + w / 2, y + 206, (90, 255, 90), lit, 7)


def _grime(cv, rect, seed):
    x, y, w, h = rect
    n = A.fbm(A.W, A.H, 18, 4, seed)
    n = (n - n.min()) / max(1e-6, n.max() - n.min())
    al = (np.clip((n - 0.55) * 3, 0, 1) * 150).astype(np.uint8)
    m = np.asarray(A.rounded_mask(A.W, A.H, (x, y, w, h), 10)) / 255.0
    rgb = np.zeros((A.H, A.W, 3), np.float32); rgb[...] = (60, 40, 25)
    cv.alpha_composite(A.to_img(rgb, (al * m).astype(np.uint8)))


def pedal_lcd(cv, colour, code, name, knobs, lit):
    """2000s: bright enamel, black LCD with a spectrum, gold knobs, big bold label, glitch dashes."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    c = A.Cairo(A.W, A.H); cr = c.ctx
    _jacks(c, x, y, w, h)
    _body(c, x, y, w, h, A.shade(colour, 1.2), A.shade(colour, 0.75), 24)
    c.rgba((20, 20, 22, 255)); A.rr(cr, x + 16, y + 16, w - 32, 330, 16); cr.fill()     # dark top deck
    # LCD.
    lx, ly, lw, lh = x + 30, y + 30, 160, 100
    c.rgba((70, 70, 74, 255)); A.rr(cr, lx - 5, ly - 5, lw + 10, lh + 10, 8); cr.fill()
    scr = (180, 220, 60) if lit else (60, 80, 40)
    c.rgba((14, 22, 12, 255)); A.rr(cr, lx, ly, lw, lh, 5); cr.fill()
    rnd = random.Random(len(name))
    for k in range(18):
        bh = rnd.uniform(8, 66) if lit else 6
        c.rgba(scr + (255,)); cr.rectangle(lx + 8 + k * 8.2, ly + lh - 10 - bh, 6, bh); cr.fill()
    # Gold knobs: one beside the screen, the rest in a row.
    xs = [x + w - 70]
    A.knob_cap(c, xs[0], y + 80, 28, cap=(40, 34, 20), skirt=(210, 170, 70), angle=-1.5)
    for i in range(1, len(knobs)):
        kx = x + 30 + (w - 60) * (i - 0.5) / (len(knobs) - 1); xs.append(kx)
        A.knob_cap(c, kx, y + 200, 26, cap=(40, 34, 20), skirt=(210, 170, 70), angle=-2.2 + i * 0.8)
    # Glitch dashes.
    for k in range(26):
        gy = y + 384 + rnd.uniform(0, 50); gx = x + rnd.uniform(24, w - 100)
        col = rnd.choice([(255, 60, 160), (60, 220, 255), (255, 255, 255), (20, 20, 20)])
        c.rgba(col + (200,)); cr.rectangle(gx, gy, rnd.uniform(12, 70), 3); cr.fill()
    _footswitch(c, x + w / 2, y + 482, 30)
    cv.alpha_composite(c.image())
    lab = [knobs[0]] + list(knobs[1:])
    _text(cv, (xs[0], y + 128), lab[0], A.F("label", 13), (235, 230, 210, 255))
    for kx, l in zip(xs[1:], lab[1:]):
        _text(cv, (kx, y + 246), l, A.F("label", 13), (235, 230, 210, 255))
    _text(cv, (lx + 6, ly + 14), "BYPASS" if not lit else "ACTIVE", A.F("label", 11), scr + (255,), "lm")
    _text(cv, (x + w / 2, y + 304), name, A.F("title", 22 if len(name) < 11 else 16), (245, 240, 230, 255))
    dark = (20, 20, 22, 255)
    _text(cv, (x + w / 2, y + 362), "ERAs " + code + "  ·  " + A.T["pedal_tag"], A.F("label", 14), dark)
    A.led(cv, x + w - 40, y + 362, (255, 220, 60), lit, 7)


def pedal_worn(cv, colour, code, name, knobs, lit):
    """2010s: worn pastel paint, VU meter, patch jacks, neon-pink label."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    seed = 7 + len(name)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    _jacks(c, x, y, w, h)
    c.rgba((0, 0, 0, 200)); A.rr(cr, x + 6, y + 10, w, h, 24); cr.fill()
    cv.alpha_composite(c.image())
    base = A.mixc(colour, (220, 120, 140), 0.3)
    _noise_paint(cv, (x, y, w, h), base, (80, 60, 50), seed, 0.3, 24)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    # Patch jacks (2x2).
    for i in range(2):
        for j in range(2):
            jx, jy = x + 50 + i * 52, y + 52 + j * 52
            c.rgba((30, 30, 34, 255)); cr.arc(jx, jy, 18, 0, 2 * math.pi); cr.fill()
            c.rgba((170, 170, 176, 255)); cr.set_line_width(3); cr.arc(jx, jy, 18, 0, 2 * math.pi); cr.stroke()
            c.rgba((5, 5, 5, 255)); cr.arc(jx, jy, 7, 0, 2 * math.pi); cr.fill()
    # VU meter.
    vx, vy, vw, vh = x + 160, y + 30, 140, 96
    c.rgba((25, 25, 28, 255)); A.rr(cr, vx - 5, vy - 5, vw + 10, vh + 10, 6); cr.fill()
    c.rgba((245, 230, 190, 255) if lit else (160, 150, 120, 255)); A.rr(cr, vx, vy, vw, vh, 4); cr.fill()
    pcx, pcy = vx + vw / 2, vy + vh + 30
    c.rgba((40, 30, 25, 255)); cr.set_line_width(1.8); cr.arc(pcx, pcy, 92, math.radians(-135), math.radians(-45)); cr.stroke()
    c.rgba((200, 40, 30, 255)); cr.set_line_width(4); cr.arc(pcx, pcy, 92, math.radians(-62), math.radians(-45)); cr.stroke()
    a = math.radians(-75 if lit else -128)
    c.rgba((20, 16, 14, 255)); cr.set_line_width(2)
    cr.move_to(pcx, pcy - 20); cr.line_to(pcx + math.cos(a) * 100, pcy + math.sin(a) * 100); cr.stroke()
    # Knobs.
    xs = _knobs_row(c, x + 20, y, w - 40, knobs, y + 196, 22, (30, 30, 32), (120, 120, 126))
    # Slider rail decoration.
    for k in range(6):
        sx_ = x + 170 + k * 22
        c.rgba((40, 30, 34, 255)); cr.rectangle(sx_, y + 268, 3, 40); cr.fill()
        c.rgba((240, 230, 230, 255)); cr.rectangle(sx_ - 6, y + 278 + (k * 7) % 22, 15, 7); cr.fill()
    c.rgba((40, 30, 34, 200)); cr.set_line_width(2)
    for k in range(5):
        cr.move_to(x + 34 + k * 14, y + 306); cr.line_to(x + 48 + k * 14, y + 270); cr.stroke()
    _footswitch(c, x + w / 2, y + 470, 32)
    cv.alpha_composite(c.image())
    for kx, lab in zip(xs, knobs):
        _text(cv, (kx, y + 236), lab, A.F("label", 13), (40, 26, 34, 255))
    pink = (255, 90, 170)
    _neon_text(cv, (x + w / 2, y + 362), name, A.F("title", 26 if len(name) < 11 else 19), pink, lit)
    _text(cv, (x + w / 2, y + 400), "ERAs " + code + "  ·  " + A.T["pedal_tag"], A.F("label", 13), (40, 26, 34, 255))
    A.led(cv, x + w / 2, y + 424, (255, 80, 150), lit, 7)


def pedal_cyber(cv, colour, code, name, knobs, lit):
    """2020s: dark composite body, neon circuit traces, scope screen, glowing label and cables."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    neon = A.mixc(colour, (60, 240, 230), 0.4)
    alt = (240, 90, 220)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    # Cables leaving the top jacks.
    for i, jx in enumerate((x + 70, x + w - 70)):
        col = neon if i == 0 else alt
        c.rgba(col + (255 if lit else 120,)); cr.set_line_width(7)
        cr.move_to(jx, y + 2); cr.curve_to(jx, y - 30, jx + (-60 if i == 0 else 60), y - 20, jx + (-110 if i == 0 else 110), y - 30); cr.stroke()
        c.rgba((140, 140, 150, 255)); A.rr(cr, jx - 12, y - 20, 24, 28, 4); cr.fill()
    _body(c, x, y, w, h, (44, 48, 64), (18, 20, 30), 24)
    c.rgba(neon + (255 if lit else 110,)); cr.set_line_width(3); A.rr(cr, x + 8, y + 8, w - 16, h - 16, 20); cr.stroke()
    # Circuit traces.
    rnd = random.Random(len(name) * 3)
    for k in range(14):
        sx_ = x + 22 + rnd.uniform(0, w - 44); sy_ = y + 340 + rnd.uniform(0, 70)
        col = neon if k % 2 else alt
        c.rgba(col + (220 if lit else 70,)); cr.set_line_width(2)
        sx_ = min(max(sx_, x + 40), x + w - 40)
        dx = (1 if sx_ < x + w / 2 else -1) * rnd.uniform(15, 50)
        cr.move_to(sx_, sy_)
        cr.line_to(sx_, sy_ + 24); cr.line_to(sx_ + dx, sy_ + 24 + abs(dx) * 0.6); cr.stroke()
        cr.arc(sx_ + dx, sy_ + 24 + abs(dx) * 0.6, 3.5, 0, 2 * math.pi); cr.fill()
    # Scope screen.
    sx_, sy_, sw, sh = x + 40, y + 120, w - 80, 86
    c.rgba((70, 76, 96, 255)); A.rr(cr, sx_ - 5, sy_ - 5, sw + 10, sh + 10, 8); cr.fill()
    c.rgba((6, 12, 18, 255)); A.rr(cr, sx_, sy_, sw, sh, 6); cr.fill()
    c.rgba(neon + (60,)); cr.set_line_width(1)
    for gx in range(1, 8):
        cr.move_to(sx_ + gx * sw / 8, sy_); cr.line_to(sx_ + gx * sw / 8, sy_ + sh); cr.stroke()
    c.rgba(neon + (255 if lit else 120,)); cr.set_line_width(3)
    for k in range(0, int(sw) - 10, 2):
        px = sx_ + 5 + k
        amp = 28 if lit else 3
        py = sy_ + sh / 2 + amp * math.sin(k / sw * 5 * math.pi) * (0.6 + 0.4 * math.sin(k / sw * 13))
        (cr.move_to if k == 0 else cr.line_to)(px, py)
    cr.stroke()
    xs = _knobs_row(c, x + 14, y, w - 28, knobs, y + 58, 22, (24, 26, 34), (110, 116, 130), ring=neon, lit=lit)
    # Label bar.
    c.rgba((10, 12, 20, 255)); A.rr(cr, x + 30, y + 236, w - 60, 62, 10); cr.fill()
    c.rgba(alt + (255 if lit else 110,)); cr.set_line_width(2.5); A.rr(cr, x + 30, y + 236, w - 60, 62, 10); cr.stroke()
    _footswitch(c, x + w / 2, y + 488, 30)
    c.rgba(neon + (255 if lit else 110,)); cr.set_line_width(3); cr.arc(x + w / 2, y + 488, 44, 0, 2 * math.pi); cr.stroke()
    lay = c.image()
    if lit:
        cv.alpha_composite(A.glow(lay, 12, 0.45))
    cv.alpha_composite(lay)
    for kx, lab in zip(xs, knobs):
        _text(cv, (kx, y + 100), lab, A.F("label", 12), (190, 210, 230, 255))
    _neon_text(cv, (x + w / 2, y + 267), name, A.F("logo", 22 if len(name) < 11 else 16), neon, lit)
    _text(cv, (x + w / 2, y + 318), "ERAs " + code + "  ·  " + A.T["pedal_tag"], A.F("label", 13), (170, 180, 210, 255))
    A.led(cv, x + w / 2, y + 220, alt, lit, 6)


PEDALS = {"neon": pedal_neon, "grunge": pedal_grunge, "lcd": pedal_lcd, "worn": pedal_worn, "cyber": pedal_cyber}


# ================================================================================================ tape machines
def tape_stencil(cv, colour, lit, spin=0.0):
    """1990s: white distressed stencil-print reel-to-reel."""
    x, y, w, h = A.MX, A.MY, A.MW, A.MH
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((0, 0, 0, 210)); A.rr(cr, x + 8, y + 12, w, h, 10); cr.fill()
    cv.alpha_composite(c.image())
    _noise_paint(cv, (x, y, w, h), (236, 232, 222), (150, 145, 135), 41, 0.25, 10)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    ink = (18, 18, 18)
    c.rgba(ink + (255,)); cr.set_line_width(5); A.rr(cr, x + 14, y + 14, w - 28, h - 28, 6); cr.stroke()
    for k in range(9):                                     # vent slots
        c.rgba(ink + (255,)); cr.rectangle(x + 34 + k * 12, y + 30, 6, 50); cr.fill()
    c.rgba(ink + (255,)); cr.rectangle(x + 170, y + 30, w - 204, 50); cr.fill()
    for i, rx in enumerate((x + 150, x + w - 150)):
        ry = y + 210
        c.rgba(ink + (255,)); cr.arc(rx, ry, 104, 0, 2 * math.pi); cr.fill()
        c.rgba((236, 232, 222, 255)); cr.arc(rx, ry, 96, 0, 2 * math.pi); cr.fill()
        c.rgba(ink + (255,))
        for k in range(3):
            a = spin + i + k * 2 * math.pi / 3
            cr.move_to(rx + math.cos(a) * 26, ry + math.sin(a) * 26); cr.arc(rx, ry, 80, a - 0.32, a + 0.32); cr.close_path(); cr.fill()
        cr.arc(rx, ry, 14, 0, 2 * math.pi); cr.fill()
    c.rgba(ink + (255,)); cr.set_line_width(3)
    cr.move_to(x + 54, y + 220); cr.line_to(x + 140, y + 340); cr.line_to(x + w - 140, y + 340); cr.line_to(x + w - 54, y + 220); cr.stroke()
    c.rgba(ink + (255,)); A.rr(cr, A.CX - 70, y + 322, 140, 36, 4); cr.fill()
    # Meters (stencil boxes) and transport keys.
    for i, vx in enumerate((x + 50, x + w - 230)):
        vy = y + 378
        c.rgba(ink + (255,)); A.rr(cr, vx, vy, 180, 80, 4); cr.fill()
        c.rgba((245, 230, 170, 255) if lit else (140, 135, 120, 255)); A.rr(cr, vx + 6, vy + 6, 168, 68, 3); cr.fill()
        a = math.radians(-72 + 8 * i if lit else -126)
        c.rgba(ink + (255,)); cr.set_line_width(2.2)
        cr.move_to(vx + 90, vy + 110); cr.line_to(vx + 90 + math.cos(a) * 100, vy + 110 + math.sin(a) * 100); cr.stroke()
    for k in range(5):
        col = (190, 30, 30) if k == 2 else (236, 232, 222)
        c.rgba(ink + (255,)); A.rr(cr, x + 110 + k * 70, y + h - 72, 56, 38, 4); cr.fill()
        c.rgba(col + (255,)); A.rr(cr, x + 115 + k * 70, y + h - 67, 46, 28, 3); cr.fill()
    cv.alpha_composite(c.image())
    _grime(cv, (x + 14, y + 14, w - 28, h - 28), 77)
    _text(cv, (x + 34, y + 366), "ERAs " + A.T["tape_name"], A.F("title", 18), ink + (255,), "lm")
    A.led(cv, x + w - 44, y + 366, (255, 50, 40), lit, 7)


def tape_neonline(cv, colour, lit, spin=0.0):
    """2020s: dark glass deck drawn in neon lines."""
    x, y, w, h = A.MX, A.MY, A.MW, A.MH
    neon = (90, 240, 230); pink = (240, 90, 220)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((0, 0, 0, 210)); A.rr(cr, x + 8, y + 12, w, h, 18); cr.fill()
    g = A.cairo.LinearGradient(0, y, 0, y + h); g.add_color_stop_rgb(0, *_g((30, 32, 52))); g.add_color_stop_rgb(1, *_g((12, 12, 24)))
    cr.set_source(g); A.rr(cr, x, y, w, h, 18); cr.fill()
    al = 255 if lit else 110
    c.rgba(neon + (al,)); cr.set_line_width(3); A.rr(cr, x + 12, y + 12, w - 24, h - 24, 14); cr.stroke()
    for i, rx in enumerate((x + 150, x + w - 150)):
        ry = y + 180
        col = neon if i == 0 else pink
        c.rgba(col + (al,)); cr.set_line_width(4); cr.arc(rx, ry, 110, 0, 2 * math.pi); cr.stroke()
        cr.set_line_width(2.5)
        for k in range(3):
            a = spin + i + k * 2 * math.pi / 3
            cr.move_to(rx + math.cos(a) * 24, ry + math.sin(a) * 24); cr.arc(rx, ry, 86, a - 0.35, a + 0.35); cr.close_path(); cr.stroke()
        cr.arc(rx, ry, 14, 0, 2 * math.pi); cr.stroke()
    c.rgba(neon + (al,)); cr.set_line_width(2.5)
    cr.move_to(x + 40, y + 190); cr.line_to(x + 130, y + 320); cr.line_to(x + w - 130, y + 320); cr.line_to(x + w - 40, y + 190); cr.stroke()
    A.rr(cr, A.CX - 70, y + 304, 140, 34, 6); cr.stroke()
    # Waveform meters.
    for i, vx in enumerate((x + 50, x + w - 230)):
        vy = y + 370
        c.rgba(pink + (al,)); cr.set_line_width(2.5); A.rr(cr, vx, vy, 180, 80, 8); cr.stroke()
        c.rgba(neon + (al,)); cr.set_line_width(2)
        for k in range(0, 168, 2):
            amp = 24 if lit else 2
            py = vy + 40 + amp * math.sin(k * 0.17 + i) * math.sin(k * 0.03)
            (cr.move_to if k == 0 else cr.line_to)(vx + 6 + k, py)
        cr.stroke()
    for k in range(5):
        c.rgba((pink if k == 2 else neon) + (al,)); cr.set_line_width(2.5); A.rr(cr, x + 110 + k * 70, y + h - 72, 56, 38, 8); cr.stroke()
    lay = c.image()
    if lit:
        cv.alpha_composite(A.glow(lay, 10, 0.6))
    cv.alpha_composite(lay)
    _neon_text(cv, (A.CX, y + 356), "ERAs " + A.T["tape_name"], A.F("label", 18), neon, lit)
    A.led(cv, x + w - 44, y + 356, pink, lit, 7)


TAPES = {"stencil": tape_stencil, "neonline": tape_neonline}


# ================================================================================================ second batch
def _kind(name):
    n = name.upper()
    for k in ("DIST", "ECHO", "MOD", "REVERB", "DYN", "PITCH"):
        if k in n:
            return k
    return "DIST"


def _scallop(c, x, y, r, col, angle):
    """Cartoon scalloped knob with a cream skirt and a pointer line."""
    cr = c.ctx
    c.rgba((20, 14, 10, 150)); cr.arc(x + 2, y + 5, r + 9, 0, 2 * math.pi); cr.fill()
    c.rgba((236, 226, 200, 255)); cr.arc(x, y, r + 8, 0, 2 * math.pi); cr.fill()
    c.rgba((30, 24, 20, 255)); cr.set_line_width(2.5); cr.arc(x, y, r + 8, 0, 2 * math.pi); cr.stroke()
    for k in range(9):
        a = k * 2 * math.pi / 9
        px, py = x + math.cos(a) * r * 0.88, y + math.sin(a) * r * 0.88
        (cr.move_to if k == 0 else cr.line_to)(px, py)
        a2 = a + math.pi / 9
        cr.curve_to(x + math.cos(a + 0.12) * r * 1.12, y + math.sin(a + 0.12) * r * 1.12,
                    x + math.cos(a2 - 0.12) * r * 1.12, y + math.sin(a2 - 0.12) * r * 1.12,
                    x + math.cos(a2 + math.pi / 9) * r * 0.88, y + math.sin(a2 + math.pi / 9) * r * 0.88)
    cr.close_path()
    g = A.cairo.RadialGradient(x - r * 0.4, y - r * 0.4, 1, x, y, r * 1.1)
    g.add_color_stop_rgb(0, *_g(A.shade(col, 1.45))); g.add_color_stop_rgb(1, *_g(A.shade(col, 0.8)))
    cr.set_source(g); cr.fill_preserve()
    c.rgba((30, 24, 20, 255)); cr.set_line_width(2.5); cr.stroke()
    c.rgba((250, 245, 230, 255)); cr.set_line_width(4)
    cr.move_to(x + math.cos(angle) * r * 0.2, y + math.sin(angle) * r * 0.2); cr.line_to(x + math.cos(angle) * r * 0.8, y + math.sin(angle) * r * 0.8); cr.stroke()


def _halftone(cv, rect, col, seed, radius=22):
    x, y, w, h = rect
    lay = Image.new("RGBA", (A.W, A.H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    for yy in range(int(y), int(y + h), 9):
        for xx in range(int(x) + (yy // 9 % 2) * 4, int(x + w), 9):
            t = (yy - y) / h
            rr_ = 1.0 + 2.2 * t
            d.ellipse([xx - rr_, yy - rr_, xx + rr_, yy + rr_], fill=col + (60,))
    m = A.rounded_mask(A.W, A.H, (x, y, w, h), radius)
    lay.putalpha(Image.fromarray((np.asarray(lay)[..., 3] * (np.asarray(m) / 255.0)).astype(np.uint8)))
    cv.alpha_composite(lay)


def _cartoon_art(c, kind, cx, cy, lit):
    """A small original cartoon illustration per effect: burst, echo rings, waves, stars, gauge, notes."""
    cr = c.ctx
    ink = (30, 24, 20); cream = (250, 240, 210); hot = (255, 200, 60) if lit else (210, 170, 90)
    cr.set_line_join(1)
    if kind == "DIST":
        c.rgba(hot + (255,))
        for k in range(16):
            a = k * math.pi / 8; r = 78 if k % 2 == 0 else 44
            (cr.move_to if k == 0 else cr.line_to)(cx + math.cos(a) * r, cy + math.sin(a) * r)
        cr.close_path(); cr.fill_preserve(); c.rgba(ink + (255,)); cr.set_line_width(3); cr.stroke()
        for sx in (-1, 1):                                   # lightning bolts
            c.rgba((255, 240, 120, 255)); cr.move_to(cx + sx * 70, cy - 70); cr.line_to(cx + sx * 50, cy - 40)
            cr.line_to(cx + sx * 64, cy - 42); cr.line_to(cx + sx * 44, cy - 10); cr.line_to(cx + sx * 58, cy - 46)
            cr.line_to(cx + sx * 44, cy - 44); cr.close_path(); cr.fill_preserve(); c.rgba(ink + (255,)); cr.set_line_width(2); cr.stroke()
        face_c = (240, 140, 60)
    elif kind == "ECHO":
        for k in range(4):
            c.rgba(ink + (255 - k * 50,)); cr.set_line_width(5 - k)
            cr.arc(cx - 30 + k * 26, cy, 40 + k * 10, -0.9, 0.9); cr.stroke()
        face_c = cream
    elif kind == "MOD":
        for k, col in enumerate(((80, 200, 220), (240, 100, 120))):
            c.rgba(col + (255,)); cr.set_line_width(6)
            for i in range(0, 221, 4):
                px = cx - 110 + i; py = cy + 30 * math.sin(i / 220 * 4 * math.pi + k * 1.2)
                (cr.move_to if i == 0 else cr.line_to)(px, py)
            cr.stroke()
        face_c = None
    elif kind == "REVERB":
        for (sx, sy, r) in ((0, 0, 46), (-74, -40, 16), (70, -46, 12), (82, 30, 18), (-70, 40, 10)):
            c.rgba(hot + (255,))
            for k in range(10):
                a = -math.pi / 2 + k * math.pi / 5; rr_ = r if k % 2 == 0 else r * 0.45
                (cr.move_to if k == 0 else cr.line_to)(cx + sx + math.cos(a) * rr_, cy + sy + math.sin(a) * rr_)
            cr.close_path(); cr.fill_preserve(); c.rgba(ink + (255,)); cr.set_line_width(2.5); cr.stroke()
        c.rgba(cream + (255,))                               # cloud under the star
        for (ox, oy, r) in ((-30, 50, 24), (0, 44, 30), (32, 50, 24)):
            cr.arc(cx + ox, cy + oy, r, 0, 2 * math.pi); cr.fill()
        face_c = None
    elif kind == "DYN":
        c.rgba(cream + (255,)); cr.arc(cx, cy + 30, 80, math.pi, 2 * math.pi); cr.close_path(); cr.fill_preserve()
        c.rgba(ink + (255,)); cr.set_line_width(3); cr.stroke()
        for k in range(9):
            a = math.pi + k * math.pi / 8
            cr.move_to(cx + math.cos(a) * 64, cy + 30 + math.sin(a) * 64); cr.line_to(cx + math.cos(a) * 76, cy + 30 + math.sin(a) * 76); cr.stroke()
        a = math.radians(-60 if lit else -150)
        c.rgba((200, 40, 30, 255)); cr.set_line_width(4); cr.move_to(cx, cy + 30); cr.line_to(cx + math.cos(a) * 70, cy + 30 + math.sin(a) * 70); cr.stroke()
        face_c = None
    else:  # PITCH: atom orbit
        c.rgba(ink + (255,)); cr.set_line_width(3)
        for k in range(3):
            cr.save(); cr.translate(cx, cy); cr.rotate(k * math.pi / 3); cr.scale(1, 0.38); cr.arc(0, 0, 80, 0, 2 * math.pi); cr.restore(); cr.stroke()
        for k, col in enumerate(((240, 90, 90), (80, 200, 220), (250, 210, 60))):
            a = k * 2.1
            c.rgba(col + (255,)); cr.arc(cx + math.cos(a) * 80, cy + math.sin(a) * 30, 9, 0, 2 * math.pi); cr.fill()
        face_c = (240, 140, 60)
    if face_c:                                               # little cartoon face
        c.rgba(face_c + (255,)); cr.arc(cx, cy, 30, 0, 2 * math.pi); cr.fill_preserve()
        c.rgba(ink + (255,)); cr.set_line_width(3); cr.stroke()
        for ex in (-10, 10):
            c.rgba((255, 255, 255, 255)); cr.arc(cx + ex, cy - 6, 7, 0, 2 * math.pi); cr.fill()
            c.rgba(ink + (255,)); cr.arc(cx + ex + 1, cy - 5, 3.5, 0, 2 * math.pi); cr.fill()
        c.rgba(ink + (255,)); cr.set_line_width(3); cr.arc(cx, cy + 6, 12, 0.3, math.pi - 0.3); cr.stroke()


def pedal_cartoon(cv, colour, code, name, knobs, lit):
    """1960s: cartoon retro print - distressed enamel, halftone, scalloped cream knobs, a mascot illustration."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    kind = _kind(name)
    body = A.mixc(colour, (236, 226, 200), 0.18)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    for jx in (x + 70, x + w - 70):                          # top jacks
        c.rgba((170, 166, 160, 255)); A.rr(cr, jx - 16, y - 16, 32, 22, 5); cr.fill()
    _jacks(c, x, y, w, h)
    c.rgba((0, 0, 0, 200)); A.rr(cr, x + 6, y + 10, w, h, 24); cr.fill()
    cv.alpha_composite(c.image())
    _noise_paint(cv, (x, y, w, h), body, A.shade(body, 0.72), sum(map(ord, name)), 0.3, 24)
    _halftone(cv, (x, y, w, h), A.shade(body, 0.55), 1)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((30, 24, 20, 255)); cr.set_line_width(4); A.rr(cr, x + 2, y + 2, w - 4, h - 4, 22); cr.stroke()
    cols = [(210, 60, 50), (70, 160, 160), (230, 130, 50), (236, 226, 200)]
    knobs3 = list(knobs)
    xs = []
    for i, lab in enumerate(knobs3):
        kx = x + 20 + (w - 40) * (i + 0.5) / len(knobs3); xs.append(kx)
        _scallop(c, kx, y + 130, 22, cols[i % 4], -2.2 + i * 0.8)
    _cartoon_art(c, kind, x + w / 2, y + 300, lit)
    # Footswitch with a coloured ring, and a toggle beside it.
    fx, fy = x + w / 2 - 20, y + 482
    c.rgba(A.shade(colour, 0.7) + (255,)); cr.arc(fx, fy, 46, 0, 2 * math.pi); cr.fill()
    c.rgba((30, 24, 20, 255)); cr.set_line_width(3); cr.arc(fx, fy, 46, 0, 2 * math.pi); cr.stroke()
    _footswitch(c, fx, fy, 30)
    c.rgba((30, 30, 32, 255)); cr.arc(x + w - 56, fy + 4, 15, 0, 2 * math.pi); cr.fill()
    c.rgba((210, 210, 214, 255)); cr.set_line_width(6); cr.move_to(x + w - 56, fy + 4); cr.line_to(x + w - 50, fy - 18); cr.stroke()
    cv.alpha_composite(c.image())
    ink = (30, 24, 20, 255)
    _text(cv, (x + w / 2, y + 24), "9V   ·   ECHOSCAPE ERAs   ·   IN", A.F("label", 11), ink)
    cv.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 62), name, A.F("logo", 30 if len(name) < 11 else 22),
                                    (250, 240, 210, 255), "mm", stroke=3, stroke_fill=(30, 24, 20, 255)))
    for kx, lab in zip(xs, knobs3):
        _text(cv, (kx, y + 176), lab, A.F("title", 14), ink)
    cv.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 412), code, A.F("title", 30), (250, 240, 210, 255), "mm",
                                    stroke=3, stroke_fill=(30, 24, 20, 255)))
    _text(cv, (x + w - 56, y + 524), "ON/OFF", A.F("label", 11), ink)
    A.led(cv, x + w - 56, y + 432, (255, 70, 40), lit, 6)


def _galaxy(cv, rect, seed, lit, radius=22):
    x, y, w, h = rect
    yy, xx = np.mgrid[0:A.H, 0:A.W].astype(np.float32)
    cx, cy = x + w / 2, y + h * 0.42
    dx, dy = xx - cx, yy - cy
    r = np.sqrt(dx * dx + dy * dy) + 1
    th = np.arctan2(dy, dx)
    n = A.fbm(A.W, A.H, 40, 4, seed)
    band = 0.5 + 0.5 * np.sin(2 * th + np.log(r) * 5.0 + n * 3)
    band2 = 0.5 + 0.5 * np.sin(2 * th + np.log(r) * 5.0 + 1.9 + n * 2)
    base = np.zeros((A.H, A.W, 3), np.float32); base[...] = (24, 26, 64)
    orange = np.array((240, 130, 60), np.float32); purple = np.array((130, 70, 190), np.float32); teal = np.array((50, 120, 170), np.float32)
    fade = np.clip(1.4 - r / (w * 0.9), 0, 1)[..., None]
    k1 = (band ** 6)[..., None] * fade; k2 = (band2 ** 6)[..., None] * fade
    rgb = base * (0.8 + 0.4 * n[..., None]) + orange * k1 * 0.9 + purple * k2 * 0.9 + teal * (band ** 2)[..., None] * 0.2
    rnd = np.random.RandomState(seed)
    st = rnd.rand(A.H, A.W) > 0.9975
    rgb[st] = (255, 250, 230)
    m = A.rounded_mask(A.W, A.H, (x, y, w, h), radius)
    cv.alpha_composite(A.to_img(np.clip(rgb, 0, 255), np.asarray(m)))


def pedal_cosmic(cv, colour, code, name, knobs, lit):
    """1970s: cosmic psychedelic - galaxy swirl enamel, ringed knobs, big centre dial, gem footswitches."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    c = A.Cairo(A.W, A.H); cr = c.ctx
    for jx in (x + 80, x + w / 2, x + w - 80):
        c.rgba((150, 150, 156, 255)); A.rr(cr, jx - 14, y - 12, 28, 16, 4); cr.fill()
    _jacks(c, x, y, w, h)
    c.rgba((0, 0, 0, 200)); A.rr(cr, x + 6, y + 10, w, h, 20); cr.fill()
    cv.alpha_composite(c.image())
    _galaxy(cv, (x, y, w, h), 11 + len(name), lit, 20)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((200, 200, 210, 255)); cr.set_line_width(5); A.rr(cr, x + 2, y + 2, w - 4, h - 4, 18); cr.stroke()
    ring_cols = [(240, 130, 60), (230, 80, 140), (60, 190, 170), (220, 180, 80)]
    pos = [(x + 70, y + 80), (x + w - 70, y + 80), (x + 70, y + 330), (x + w - 70, y + 330)]
    for (kx, ky), rc in zip(pos, ring_cols):
        c.rgba((0, 0, 0, 160)); cr.arc(kx + 2, ky + 5, 34, 0, 2 * math.pi); cr.fill()
        c.rgba((30, 26, 30, 255)); cr.arc(kx, ky, 32, 0, 2 * math.pi); cr.fill()
        c.rgba(rc + (255,)); cr.arc(kx, ky, 20, 0, 2 * math.pi); cr.fill()
        c.rgba(A.shade(rc, 1.5) + (255,)); cr.arc(kx - 4, ky - 4, 8, 0, 2 * math.pi); cr.fill()
    # Big centre dial with a star ring.
    cx, cy = x + w / 2, y + 205
    for k in range(16):
        a = k * math.pi / 8
        c.rgba((250, 236, 200, 255 if k % 4 == 0 else 160)); cr.arc(cx + math.cos(a) * 92, cy + math.sin(a) * 92, 3.5 if k % 4 == 0 else 2, 0, 2 * math.pi); cr.fill()
    A.knob_cap(c, cx, cy, 58, cap=(70, 40, 30), skirt=(40, 30, 30), angle=-2.0)
    for k in range(24):                                      # knurling
        a = k * math.pi / 12
        c.rgba((40, 22, 16, 200)); cr.set_line_width(2)
        cr.move_to(cx + math.cos(a) * 46, cy + math.sin(a) * 46); cr.line_to(cx + math.cos(a) * 58, cy + math.sin(a) * 58); cr.stroke()
    # Constellation.
    rnd = random.Random(len(name))
    pts = [(x + 60 + rnd.uniform(0, w - 120), y + 380 + rnd.uniform(0, 50)) for _ in range(6)]
    c.rgba((250, 240, 220, 200)); cr.set_line_width(1.5)
    for i, p in enumerate(pts):
        (cr.move_to if i == 0 else cr.line_to)(*p)
    cr.stroke()
    for p in pts:
        cr.arc(p[0], p[1], 3, 0, 2 * math.pi); cr.fill()
    cv.alpha_composite(c.image())
    # Gem footswitches.
    for gx, gc in ((x + 74, (170, 90, 240)), (x + w - 74, (250, 130, 60))):
        h_ = Image.new("RGBA", (A.W, A.H), (0, 0, 0, 0))
        if lit:
            ImageDraw.Draw(h_).ellipse([gx - 50, y + 480 - 50, gx + 50, y + 480 + 50], fill=gc + (150,))
            cv.alpha_composite(h_.filter(ImageFilter.GaussianBlur(16)))
        c = A.Cairo(A.W, A.H); cr = c.ctx
        c.rgba((170, 170, 176, 255)); cr.arc(gx, y + 480, 30, 0, 2 * math.pi); cr.fill()
        g = A.cairo.RadialGradient(gx - 8, y + 472, 2, gx, y + 480, 24)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.35, *_g(gc if lit else A.shade(gc, 0.55))); g.add_color_stop_rgb(1, *_g(A.shade(gc, 0.3)))
        cr.set_source(g); cr.arc(gx, y + 480, 24, 0, 2 * math.pi); cr.fill()
        cv.alpha_composite(c.image())
    cream = (250, 236, 200, 255)
    for (kx, ky), lab in zip(pos, knobs):
        _text(cv, (kx, ky + 50), lab, A.F("label", 15), cream)
    _text(cv, (cx, cy + 76), "ERAs " + code, A.F("label", 14), cream)
    cv.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 440), name, A.F("title", 24 if len(name) < 11 else 18), cream, "mm",
                                    stroke=2, stroke_fill=(20, 16, 40, 255)))
    _text(cv, (x + w / 2, y + 530), A.T["pedal_tag"], A.F("label", 12), (220, 210, 190, 255))
    A.led(cv, x + w / 2, y + 488, (255, 70, 120), lit, 7)


def _brushed(cv, rect, tint, seed, radius=20):
    x, y, w, h = rect
    rnd = np.random.RandomState(seed)
    streak = rnd.rand(A.H, 1).astype(np.float32) * 0.6 + rnd.rand(A.H, A.W).astype(np.float32) * 0.15
    streak = A.motion_blur_x(streak, 60) if hasattr(A, "motion_blur_x") else streak
    yy = np.mgrid[0:A.H, 0:A.W][0].astype(np.float32)
    shade_v = 1.1 - 0.35 * np.clip((yy - y) / h, 0, 1)
    rgb = np.array(tint, np.float32)[None, None, :] * (0.75 + 0.35 * streak)[..., None] * shade_v[..., None]
    cv.alpha_composite(A.to_img(np.clip(rgb, 0, 255), np.asarray(A.rounded_mask(A.W, A.H, (x, y, w, h), radius))))


def pedal_boutique(cv, colour, code, name, knobs, lit):
    """2010s: boutique brushed-metal enclosure, chrome knobs, glowing tube window, twin footswitches."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    kind = _kind(name)
    tint = A.mixc((70, 74, 82), colour, 0.35)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    for jx in (x + w - 110, x + w - 70):
        c.rgba((120, 120, 126, 255)); A.rr(cr, jx - 12, y - 10, 24, 14, 3); cr.fill()
    c.rgba((0, 0, 0, 210)); A.rr(cr, x + 6, y + 10, w, h, 20); cr.fill()
    cv.alpha_composite(c.image())
    _brushed(cv, (x, y, w, h), tint, 5 + len(name), 20)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((220, 222, 228, 255)); cr.set_line_width(4); A.rr(cr, x + 2, y + 2, w - 4, h - 4, 18); cr.stroke()
    c.rgba((0, 0, 0, 120)); cr.set_line_width(2); A.rr(cr, x + 8, y + 8, w - 16, h - 16, 14); cr.stroke()
    pos = [(x + 70, y + 74), (x + w / 2, y + 74), (x + w - 70, y + 74), (x + 70, y + 190)]
    if len(knobs) > 4:
        pos.append((x + w - 70, y + 190))
    for kx, ky in pos[:len(knobs)]:
        A.knob_cap(c, kx, ky, 28, cap=(150, 152, 158), skirt=(210, 212, 218), pointer=(30, 30, 34), angle=-1.57)
        c.rgba((255, 255, 255, 90)); cr.set_line_width(1)
        for k in range(18):
            a = k * math.pi / 9
            cr.move_to(kx + math.cos(a) * 24, ky + math.sin(a) * 24); cr.line_to(kx + math.cos(a) * 30, ky + math.sin(a) * 30); cr.stroke()
    # Tube / scope window.
    wx, wy, wr = x + w / 2, y + 250, 62
    c.rgba((200, 202, 210, 255)); cr.arc(wx, wy, wr + 10, 0, 2 * math.pi); cr.fill()
    c.rgba((60, 60, 66, 255)); cr.set_line_width(3); cr.arc(wx, wy, wr + 10, 0, 2 * math.pi); cr.stroke()
    g = A.cairo.RadialGradient(wx, wy, 4, wx, wy, wr)
    amber = (255, 150, 40)
    if lit:
        g.add_color_stop_rgb(0, 0.55, 0.3, 0.08); g.add_color_stop_rgb(1, 0.12, 0.06, 0.02)
    else:
        g.add_color_stop_rgb(0, 0.12, 0.1, 0.08); g.add_color_stop_rgb(1, 0.05, 0.05, 0.05)
    cr.set_source(g); cr.arc(wx, wy, wr, 0, 2 * math.pi); cr.fill()
    al = 255 if lit else 70
    c.rgba(amber + (al,)); cr.set_line_width(2.5)
    if kind in ("ECHO", "PITCH"):                            # nixie digits
        for i, dch in enumerate("18"):
            _text_seg(cr, wx - 22 + i * 30, wy, dch)
    elif kind == "MOD":
        for k in range(0, 100, 2):
            px = wx - 50 + k; py = wy + 26 * math.sin(k / 100 * 3 * math.pi)
            (cr.move_to if k == 0 else cr.line_to)(px, py)
        cr.stroke()
    elif kind == "REVERB":
        for k in range(5):
            cr.arc(wx, wy, 10 + k * 9, k * 0.6, k * 0.6 + 4.2); cr.stroke()
    else:
        rnd = random.Random(3)
        for k in range(0, 100, 3):
            amp = rnd.uniform(4, 40) * (1 - abs(k - 50) / 60)
            cr.move_to(wx - 50 + k, wy - amp); cr.line_to(wx - 50 + k, wy + amp); cr.stroke()
    lay = c.image()
    cv.alpha_composite(lay)
    if lit:
        glow_l = Image.new("RGBA", (A.W, A.H), (0, 0, 0, 0))
        ImageDraw.Draw(glow_l).ellipse([wx - wr, wy - wr, wx + wr, wy + wr], fill=amber + (110,))
        cv.alpha_composite(glow_l.filter(ImageFilter.GaussianBlur(14)))
    c = A.Cairo(A.W, A.H); cr = c.ctx
    for fx in (x + 74, x + w - 74):
        _footswitch(c, fx, y + 476, 26)
    cv.alpha_composite(c.image())
    lt = (230, 232, 238, 255)
    for (kx, ky), lab in zip(pos, knobs):
        _text(cv, (kx, ky + 46), lab, A.F("label", 14), lt)
    _text(cv, (x + w / 2, y + 352), name.title(), A.F("label", 26 if len(name) < 11 else 21), lt)
    _text(cv, (x + w / 2, y + 476), "E", A.F("title", 44), (210, 212, 220, 255))
    _text(cv, (x + 74, y + 524), "BYPASS", A.F("label", 13), lt)
    _text(cv, (x + w - 74, y + 524), "TAP", A.F("label", 13), lt)
    _text(cv, (x + w / 2, y + 388), "ERAs " + code, A.F("label", 13), (200, 202, 210, 255))
    A.led(cv, x + 74, y + 430, (90, 255, 120), lit, 6)
    A.led(cv, x + w - 74, y + 430, (255, 70, 40), lit, 6)


def _text_seg(cr, x, y, ch):
    """A tiny seven-segment style digit traced with lines (for the nixie window)."""
    segs = {"1": "bc", "8": "abcdefg", "0": "abcdef"}[ch]
    pts = {"a": ((-9, -22), (9, -22)), "b": ((9, -22), (9, 0)), "c": ((9, 0), (9, 22)), "d": ((-9, 22), (9, 22)),
           "e": ((-9, 0), (-9, 22)), "f": ((-9, -22), (-9, 0)), "g": ((-9, 0), (9, 0))}
    for s in segs:
        (a, b) = pts[s]
        cr.move_to(x + a[0], y + a[1]); cr.line_to(x + b[0], y + b[1]); cr.stroke()


# --- holographic wireframe (2020s) ---------------------------------------------------------------------
DEPTH = (-26, -22)


def _holo_finish(cv, lay, lit, seed, rect):
    """Chromatic offsets, glitch streaks and a glow, then the layer itself."""
    x, y, w, h = rect
    arr = np.asarray(lay).astype(np.float32)
    for (dx, col) in ((-4, (60, 240, 255)), (4, (255, 60, 200))):
        sh = np.zeros_like(arr); sh[..., 3] = np.roll(arr[..., 3], dx, axis=1) * (0.45 if lit else 0.25)
        sh[..., :3] = col
        cv.alpha_composite(Image.fromarray(sh.astype(np.uint8), "RGBA"))
    if lit:
        cv.alpha_composite(A.glow(lay, 16, 0.9))
    cv.alpha_composite(lay)
    c = A.Cairo(A.W, A.H); cr = c.ctx
    rnd = random.Random(seed)
    for k in range(34):
        gy = y + rnd.uniform(0, h); side = rnd.choice([-1, 1])
        gx = (x - rnd.uniform(0, 50)) if side < 0 else (x + w + rnd.uniform(-20, 40))
        col = rnd.choice([(60, 240, 255), (255, 60, 200), (255, 255, 255), (120, 255, 140)])
        c.rgba(col + (rnd.randint(80, 200) if lit else 50,)); cr.rectangle(gx, gy, rnd.uniform(6, 50), rnd.choice([1, 2, 3])); cr.fill()
    cv.alpha_composite(c.image())


def _wire_box(c, x, y, w, h, r=14):
    """Front face, back face offset by DEPTH, and the edges joining their corners."""
    cr = c.ctx
    dx, dy = DEPTH
    A.rr(cr, x + dx, y + dy, w, h, r); cr.stroke()
    A.rr(cr, x, y, w, h, r); cr.stroke()
    for (px, py) in ((x + 4, y + 4), (x + w - 4, y + 4), (x + 4, y + h - 4)):
        cr.move_to(px, py); cr.line_to(px + dx, py + dy); cr.stroke()


def pedal_holo(cv, colour, code, name, knobs, lit):
    """2020s: a holographic wireframe compact pedal with glitch and chromatic fringes."""
    x, y, w, h = A.PX, A.PY, A.PW, A.PH
    col = A.mixc(colour, (255, 255, 255), 0.15)
    al = 255 if lit else 140
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba(A.shade(col, 0.18) + (150,)); A.rr(cr, x, y, w, h, 18); cr.fill()     # faint glass
    c.rgba(col + (al,)); cr.set_line_width(3)
    _wire_box(c, x, y, w, h, 18)
    # Knob deck.
    cr.set_line_width(2.5); A.rr(cr, x + 16, y + 16, w - 32, 190, 12); cr.stroke()
    cr.set_line_width(1.2)
    rnd = random.Random(len(name))
    for k in range(10):                                      # faint circuit traces in the deck
        sx = x + 30 + rnd.uniform(0, w - 60); sy = y + 150 + rnd.uniform(0, 40)
        cr.move_to(sx, sy); cr.line_to(sx, sy - 18); cr.line_to(sx + rnd.uniform(-30, 30), sy - 30); cr.stroke()
    n = len(knobs); xs = []
    for i in range(n):
        kx = x + 16 + (w - 32) * (i + 0.5) / n; ky = y + 84; xs.append(kx)
        cr.set_line_width(2.5)
        cr.arc(kx, ky, 26, 0, 2 * math.pi); cr.stroke()
        cr.arc(kx - 4, ky - 8, 24, 0, 2 * math.pi); cr.stroke()               # cylinder top
        for k in range(12):
            a = k * math.pi / 6
            cr.move_to(kx + math.cos(a) * 26, ky + math.sin(a) * 26); cr.line_to(kx - 4 + math.cos(a) * 24, ky - 8 + math.sin(a) * 24); cr.stroke()
        a = -2.2 + i * 0.9
        cr.set_line_width(3.5); cr.move_to(kx - 4, ky - 8); cr.line_to(kx - 4 + math.cos(a) * 20, ky - 8 + math.sin(a) * 20); cr.stroke()
    # Pedal plate with the X.
    py_ = y + 330; ph = h - 350
    cr.set_line_width(3); A.rr(cr, x + 24, py_, w - 48, ph, 12); cr.stroke()
    cr.set_line_width(1.5)
    cr.move_to(x + 30, py_ + 6); cr.line_to(x + w - 30, py_ + ph - 6); cr.stroke()
    cr.move_to(x + w - 30, py_ + 6); cr.line_to(x + 30, py_ + ph - 6); cr.stroke()
    # Arrows for in/out.
    cr.set_line_width(2.5)
    for ax_, d in ((x + 30, 1), (x + w - 30, -1)):
        cr.move_to(ax_ + d * 20, y + 228); cr.line_to(ax_, y + 238); cr.line_to(ax_ + d * 20, y + 248); cr.stroke()
    lay = c.image()
    # Text goes in the same layer so it fringes and glows too.
    for kx, lab in zip(xs, knobs):
        lay.alpha_composite(A.text_layer(A.W, A.H, (kx, y + 136), lab, A.F("label", 13), col + (al,), "mm"))
    lay.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 270), code, A.F("logo", 40), col + (al,), "mm"))
    lay.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, y + 312), "ERAs  ·  " + A.T["pedal_tag"], A.F("label", 12), col + (al,), "mm"))
    lay.alpha_composite(A.text_layer(A.W, A.H, (x + w / 2, py_ + ph - 30), name, A.F("label", 24 if len(name) < 11 else 18), col + (al,), "mm"))
    _holo_finish(cv, lay, lit, len(name) * 7, (x, y, w, h))
    c = A.Cairo(A.W, A.H)
    _footswitch(c, x + w / 2, py_ + ph / 2 - 10, 26)
    cv.alpha_composite(c.image())
    A.led(cv, x + w / 2, y + 40, (255, 60, 80), lit, 6)


def amp_holo(cv, colour, lit):
    """2020s: a transparent wireframe amp head with glowing tubes."""
    x, y, w, h = A.AX, A.AY, A.AW, A.AH
    base = (120, 230, 255); al = 255 if lit else 130
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((12, 16, 30, 160)); A.rr(cr, x, y, w, h, 22); cr.fill()
    c.rgba(base + (al,)); cr.set_line_width(3); _wire_box(c, x, y, w, h, 22)
    cr.set_line_width(2); A.rr(cr, A.CX - 80, y - 20, 160, 22, 8); cr.stroke()
    cr.set_line_width(1.2)
    for k in range(5):                                       # loose wires
        cr.move_to(x + 30 + k * 40, y + 30); cr.curve_to(x + 120 + k * 60, y + 10, x + 200 + k * 50, y + 90, x + 320 + k * 40, y + 40); cr.stroke()
    cr.set_line_width(2.5); cr.move_to(x + 10, y + h - 80); cr.line_to(x + w - 10, y + h - 80); cr.stroke()
    for i in range(6):
        kx = x + 70 + i * (w - 140) / 5
        cr.arc(kx, y + h - 40, 15, 0, 2 * math.pi); cr.stroke()
    lay = c.image()
    _holo_finish(cv, lay, lit, 31, (x, y, w, h))
    tube_cols = [(60, 240, 220), (170, 90, 255), (255, 70, 150), (60, 240, 220)]
    for i, tc in enumerate(tube_cols):
        tx = x + 110 + i * (w - 220) / 3; ty = y + 50
        c = A.Cairo(A.W, A.H); cr = c.ctx
        c.rgba(tc + (220 if lit else 110,)); cr.set_line_width(2.5)
        A.rr(cr, tx - 26, ty, 52, 120, 24); cr.stroke()
        for k in (-8, 8):
            c.rgba(tc + (255 if lit else 90,)); cr.set_line_width(5); cr.move_to(tx + k, ty + 30); cr.line_to(tx + k, ty + 100); cr.stroke()
        c.rgba(tc + (200 if lit else 90,)); cr.set_line_width(2); A.rr(cr, tx - 30, ty + 120, 60, 30, 4); cr.stroke()
        tl = c.image()
        if lit:
            cv.alpha_composite(A.glow(tl, 20, 1.4))
        cv.alpha_composite(tl)
        _text(cv, (tx, ty + 136), "V%d" % (1 + i % 2), A.F("label", 15), tc + (al,))
    _neon_text(cv, (A.CX, y + h - 64), "ERAs NEON HEAD", A.F("label", 13), base, lit)


def cab_holo(cv, colour, lit):
    """2020s: a wireframe cabinet with a diamond-mesh grille and a neon nameplate."""
    x, y, w, h = A.KX, A.KY, A.KW, A.KH
    edge = (120, 230, 255); pink = (255, 90, 210); al = 255 if lit else 130
    c = A.Cairo(A.W, A.H); cr = c.ctx
    c.rgba((14, 12, 30, 160)); A.rr(cr, x, y, w, h, 18); cr.fill()
    c.rgba(edge + (al,)); cr.set_line_width(3); _wire_box(c, x, y, w, h, 18)
    cr.set_line_width(2); A.rr(cr, A.CX - 70, y - 18, 140, 22, 8); cr.stroke()
    gx, gy, gw, gh = x + 30, y + 30, w - 60, h - 60
    c.rgba(pink + (al,)); cr.set_line_width(3); A.rr(cr, gx, gy, gw, gh, 10); cr.stroke()
    cr.save(); A.rr(cr, gx, gy, gw, gh, 10); cr.clip()
    c.rgba((200, 190, 255, 120 if lit else 60)); cr.set_line_width(1)
    for k in range(-30, 60):
        cr.move_to(gx + k * 16, gy); cr.line_to(gx + k * 16 + gh, gy + gh); cr.stroke()
        cr.move_to(gx + k * 16, gy + gh); cr.line_to(gx + k * 16 + gh, gy); cr.stroke()
    cr.restore()
    c.rgba((10, 10, 24, 255)); A.rr(cr, A.CX - 110, y + h / 2 - 34, 220, 68, 10); cr.fill()
    c.rgba(edge + (al,)); cr.set_line_width(2.5); A.rr(cr, A.CX - 110, y + h / 2 - 34, 220, 68, 10); cr.stroke()
    lay = c.image()
    lay.alpha_composite(A.text_layer(A.W, A.H, (A.CX, y + h / 2), "GLITCH CAB", A.F("label", 30), (240, 240, 255, al), "mm"))
    _holo_finish(cv, lay, lit, 53, (x, y, w, h))


PEDALS.update({"cartoon": pedal_cartoon, "cosmic": pedal_cosmic, "boutique": pedal_boutique, "holo": pedal_holo})
AMPS = {"holo": amp_holo}
CABS = {"holo": cab_holo}
