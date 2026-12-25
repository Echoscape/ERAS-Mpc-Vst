#!/usr/bin/env python3
"""art.py <plugin dir> [page ...] - paints the ERAs skin for one decade into <plugin dir>/assets.

Layout (same in every decade):
  MAIN     a large logo across the top; rows 2-4 hold the on/off switch of every page, each beside a small
           icon of its device (pedals, a channel strip, an amp head, a cabinet and a tape machine) that lights
           up when the page is on.
  pages    settings in the left half (dark wells under the controls on a decade-styled panel), the right half
           black with one large device drawn in the decade's style and outlined in a glow that lights up
           with the page's On switch.
The decade's look (fonts, panel finish, colours) comes from <plugin dir>/era_theme.py. Original artwork only:
no real brand names, logos or trade dress beyond the generic shapes of a compact pedal, amp, cab and tape deck.
"""
import importlib.util
import json
import math
import os
import random
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from art_lib import *  # noqa: F401,F403

PLUG = os.path.abspath(sys.argv[1])
spec = importlib.util.spec_from_file_location("era_theme", os.path.join(PLUG, "era_theme.py"))
TH = importlib.util.module_from_spec(spec); spec.loader.exec_module(TH)
T = TH.THEME
ASSETS = os.path.join(PLUG, "assets")
os.makedirs(ASSETS, exist_ok=True)
UI = json.load(open(os.path.join(PLUG, "ui.json")))
ART = {}

# Q-Link rectangles (rows): y from SLOT_Y - 10 to SLOT_Y + 117, x 13 .. 1271.
RECTS = [(y - 10, y + 117) for y in SLOT_Y]
CUTS = sorted({0, H} | {a for a, b in RECTS} | {b for a, b in RECTS})


def glow(layer, radius, strength=1.0):
    """Colour-preserving blur (premultiplied), for glows and halos."""
    a = np.asarray(layer, np.float32)
    al = a[..., 3:4] / 255.0
    pre = np.concatenate([a[..., :3] * al, al * 255.0], axis=2)
    from scipy.ndimage import gaussian_filter
    for ch in range(4):
        pre[..., ch] = gaussian_filter(pre[..., ch], radius / 2.0)
    out_a = np.clip(pre[..., 3] * strength, 0, 255)
    rgb = pre[..., :3] / np.maximum(pre[..., 3:4] / 255.0, 1e-4)
    return Image.fromarray(np.dstack([np.clip(rgb, 0, 255), out_a]).astype(np.uint8), "RGBA")


def F(key, size):
    return font(T["fonts"][key], size)


def save(img, name):
    img.save(os.path.join(ASSETS, name))


def add_art(page, image, x, y, w, h, param=None, frames=1, **kw):
    e = {"image": image, "x": int(x), "y": int(y), "w": int(w), "h": int(h)}
    if param:
        e.update({"param": param, "frames": frames})
    e.update(kw)
    ART.setdefault(page, []).append(e)


def rr(cr, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    cr.new_sub_path()
    cr.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    cr.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    cr.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    cr.arc(x + r, y + r, r, math.pi, 1.5 * math.pi)
    cr.close_path()


def used_slots(page_name):
    pg = next(p for p in UI["pages"] if p["name"] == page_name)
    return [(k % 4, k // 4) for k, c in enumerate(pg["controls"]) if c != "empty"]


def wells(img, slots, fill, rim, line=None, radius=14, pad=6):
    c = Cairo(W, H); cr = c.ctx
    for (col, row) in slots:
        x, y, w, h = slot_rect(col, row, pad)
        c.rgba((0, 0, 0, 150)); rr(cr, x - 2, y - 1, w + 4, h + 4, radius); cr.fill()
        c.rgba(rim); rr(cr, x + 1, y + 2, w, h, radius); cr.fill()
        c.rgba(fill); rr(cr, x, y, w, h, radius); cr.fill()
        if line:
            c.rgba(line); cr.set_line_width(1.6); rr(cr, x + 0.8, y + 0.8, w - 1.6, h - 1.6, radius - 1); cr.stroke()
    img.alpha_composite(c.image())


def glow_text(img, xy, text, fnt, colour, lit=True, anchor="mm", blur_r=10):
    w, h = img.size
    if lit:
        g = text_layer(w, h, xy, text, fnt, colour + (255,), anchor)
        img.alpha_composite(glow(g, blur_r * 1.8, 1.4))
        img.alpha_composite(glow(g, blur_r * 0.6, 1.8))
        core = tuple(min(255, int(v * 0.35 + 255 * 0.65)) for v in colour)
        img.alpha_composite(text_layer(w, h, xy, text, fnt, core + (255,), anchor))
    else:
        dull = tuple(int(v * 0.3 + 30) for v in colour)
        img.alpha_composite(text_layer(w, h, xy, text, fnt, dull + (235,), anchor))


def shade(c, k):
    return tuple(int(max(0, min(255, v * k))) for v in c)


def mixc(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


# ================================================================================================ panels
# The left half (x 0..640): a decade-styled panel. Each painter returns an RGBA page-sized image whose right
# half is black.

def base_page():
    img = Image.new("RGBA", (W, H), (0, 0, 0, 255))
    return img


def panel_texture(style, seed=1):
    """An RGB array for the panel (full page size; only the left half is used)."""
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    P = T["panel"]
    base = np.array(P["base"], np.float32)
    if style == "tolex":            # vinyl amp covering: fine pebble grain
        g = fbm(W, H, 2.2, 3, seed)
        rgb = base[None, None, :] * (0.82 + 0.3 * g)[..., None]
    elif style == "wood":           # walnut veneer
        n = fbm(W, H, 90, 4, seed)
        t = (yy * 0.06 + n * 9.0 + 0.6 * np.sin(xx * 0.004 + n * 3)) % 1.0
        rgb = colorize(np.abs(np.sin(t * math.pi * 2)) ** 0.6, [(0, shade(P["base"], 0.55)), (1, P["base"])])
        rgb *= (0.9 + 0.15 * fbm(W, H, 3, 2, seed + 1))[..., None]
    elif style == "brushed":        # brushed aluminium
        b = normalise(motion_blur_x(rng(seed).random((H, W)).astype(np.float32), 60))
        rgb = base[None, None, :] * (0.85 + 0.22 * b)[..., None]
    elif style == "carpet":         # 90s rehearsal room: grungy speckled felt
        g = fbm(W, H, 1.6, 2, seed); s = fbm(W, H, 40, 4, seed + 2)
        rgb = base[None, None, :] * (0.7 + 0.45 * g)[..., None] * (0.85 + 0.3 * s)[..., None]
    elif style == "matte":
        rgb = base[None, None, :] * (0.92 + 0.1 * fbm(W, H, 3, 2, seed))[..., None]
    else:                           # gradient
        t = yy / H
        rgb = colorize(t, [(0, P["base"]), (1, P.get("base2", shade(P["base"], 0.5)))])
    light = 1.08 - 0.22 * (yy / H)
    return rgb * light[..., None]


def left_panel(page_title, page_name):
    img = base_page()
    P = T["panel"]
    rgb = panel_texture(P["style"], seed=hash(page_name) % 1000)
    pan = to_img(rgb)
    mask = rounded_mask(W, H, (6, 6, 628, H - 12), 18)
    img.paste(pan, (0, 0), mask)
    # Decade motif over the panel.
    TH.panel_motif(img, page_name, sys.modules[__name__])
    c = Cairo(W, H); cr = c.ctx
    c.rgba(P["trim"] + (255,)); cr.set_line_width(4); rr(cr, 8, 8, 624, H - 16, 17); cr.stroke()
    c.rgba((0, 0, 0, 120)); cr.set_line_width(2); rr(cr, 12, 12, 616, H - 24, 14); cr.stroke()
    img.alpha_composite(c.image())
    # Header in the gap above row 1.
    hdr = P["header_text"]
    img.alpha_composite(text_layer(W, H, (26, 21), page_title, F("title", 24), (0, 0, 0, 120), "lm"))
    img.alpha_composite(text_layer(W, H, (24, 19), page_title, F("title", 24), hdr + (255,), "lm"))
    tag = "ERAs " + T["short"]
    if F("title", 24).getlength(page_title) + F("title", 18).getlength(tag) < 560:
        img.alpha_composite(text_layer(W, H, (616, 19), tag, F("title", 18), hdr + (210,), "rm"))
    wells(img, [s for s in used_slots(page_name) if s[0] < 2], P["well"], P["well_rim"], P.get("well_line"))
    return img


# ================================================================================================ devices
# Every device is drawn on a transparent page-sized canvas, centred in the right half (x 640..1280).

CX = 960


def outline_glow(cv, path_fn, colour, lit):
    """The glowing outline around a device. path_fn(cr) traces the outline."""
    c = Cairo(W, H); cr = c.ctx
    c.rgba(colour + (255 if lit else 90,)); cr.set_line_width(4 if lit else 2.5)
    path_fn(cr); cr.stroke()
    lay = c.image()
    if lit:
        cv.alpha_composite(glow(lay, 22, 2.2)); cv.alpha_composite(glow(lay, 8, 2.0))
    cv.alpha_composite(lay)


def knob_cap(c, x, y, r, cap=(25, 25, 28), skirt=None, pointer=(240, 240, 240), angle=-2.3):
    cr = c.ctx
    c.rgba((0, 0, 0, 130)); cr.arc(x + 2, y + 4, r + 2, 0, 2 * math.pi); cr.fill()
    if skirt:
        g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 1, x, y, r * 1.15)
        g.add_color_stop_rgb(0, *(v / 255 for v in shade(skirt, 1.4))); g.add_color_stop_rgb(1, *(v / 255 for v in shade(skirt, 0.6)))
        cr.set_source(g); cr.arc(x, y, r * 1.15, 0, 2 * math.pi); cr.fill()
    g = cairo.RadialGradient(x - r * 0.35, y - r * 0.4, 1, x, y, r)
    g.add_color_stop_rgb(0, *(v / 255 for v in shade(cap, 2.2))); g.add_color_stop_rgb(1, *(v / 255 for v in cap))
    cr.set_source(g); cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    c.rgba(pointer + (255,)); cr.set_line_width(max(2.0, r * 0.14))
    cr.move_to(x + math.cos(angle) * r * 0.25, y + math.sin(angle) * r * 0.25)
    cr.line_to(x + math.cos(angle) * r * 0.85, y + math.sin(angle) * r * 0.85); cr.stroke()


def led(cv, x, y, colour, lit, r=7):
    c = Cairo(W, H); cr = c.ctx
    c.rgba((12, 12, 12, 255)); cr.arc(x, y, r + 3, 0, 2 * math.pi); cr.fill()
    if lit:
        h = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(h).ellipse([x - r * 3, y - r * 3, x + r * 3, y + r * 3], fill=colour + (210,))
        cv.alpha_composite(h.filter(ImageFilter.GaussianBlur(r * 1.3)))
        g = cairo.RadialGradient(x - r * 0.3, y - r * 0.3, 0.5, x, y, r)
        g.add_color_stop_rgb(0, 1, 1, 1); g.add_color_stop_rgb(0.4, *(v / 255 for v in colour)); g.add_color_stop_rgb(1, *(v / 400 for v in colour))
        cr.set_source(g)
    else:
        c.rgba(shade(colour, 0.25) + (255,))
    cr.arc(x, y, r, 0, 2 * math.pi); cr.fill()
    cv.alpha_composite(c.image())


# --- compact pedal -------------------------------------------------------------------------------------
PW, PH = 330, 560
PX, PY = CX - PW / 2, 34


def pedal_path(cr, grow=0):
    rr(cr, PX - grow, PY - grow, PW + 2 * grow, PH + 2 * grow, 26 + grow)


def draw_pedal(cv, colour, code, name, knobs, lit, scale=1.0, ox=0, oy=0):
    """A compact stomp box seen from above: knob row, label plate, big rocker pedal over the switch."""
    c = Cairo(W, H); cr = c.ctx
    cr.translate(ox, oy); cr.scale(scale, scale)
    x, y, w, h = PX, PY, PW, PH
    fin = T.get("pedal_finish", "gloss")
    # Drop shadow and body.
    c.rgba((0, 0, 0, 200)); rr(cr, x + 6, y + 10, w, h, 26); cr.fill()
    g = cairo.LinearGradient(x, y, x + w, y + h)
    g.add_color_stop_rgb(0, *(v / 255 for v in shade(colour, 1.18)))
    g.add_color_stop_rgb(0.55, *(v / 255 for v in colour))
    g.add_color_stop_rgb(1, *(v / 255 for v in shade(colour, 0.72)))
    cr.set_source(g); rr(cr, x, y, w, h, 26); cr.fill()
    # Upper section (knobs) is a separate casting.
    top_h = 190
    c.rgba(shade(colour, 0.9) + (255,)); rr(cr, x + 14, y + 14, w - 28, top_h, 16); cr.fill()
    c.rgba((255, 255, 255, 70)); cr.set_line_width(2); rr(cr, x + 14, y + 14, w - 28, top_h, 16); cr.stroke()
    # Knobs.
    n = len(knobs)
    for i, lab in enumerate(knobs):
        kx = x + 14 + (w - 28) * (i + 0.5) / n
        knob_cap(c, kx, y + 78, 26, cap=(28, 28, 30), skirt=(170, 170, 176), angle=-2.2 + i * 0.9)
    # Knob labels.
    lay = c.image()
    for i, lab in enumerate(knobs):
        kx = (x + 14 + (w - 28) * (i + 0.5) / n) * scale + ox
        lay.alpha_composite(text_layer(W, H, (kx, (y + 132) * scale + oy), lab, F("label", int(15 * scale)), (20, 20, 22, 255), "mm"))
    cv.alpha_composite(lay)
    c = Cairo(W, H); cr = c.ctx
    cr.translate(ox, oy); cr.scale(scale, scale)
    # Label plate.
    ly = y + top_h + 26
    c.rgba((18, 18, 20, 255)); rr(cr, x + 22, ly, w - 44, 92, 8); cr.fill()
    c.rgba(colour + (255,)); cr.rectangle(x + 22, ly + 66, w - 44, 4); cr.fill()
    # Pedal plate with ridges.
    py = ly + 112
    ph = y + h - 20 - py
    g = cairo.LinearGradient(0, py, 0, py + ph)
    g.add_color_stop_rgb(0, *(v / 255 for v in shade(colour, 1.08))); g.add_color_stop_rgb(1, *(v / 255 for v in shade(colour, 0.78)))
    c.rgba((0, 0, 0, 170)); rr(cr, x + 20, py - 2, w - 40, ph + 6, 14); cr.fill()
    cr.set_source(g); rr(cr, x + 22, py, w - 44, ph, 12); cr.fill()
    c.rgba((0, 0, 0, 255)); rr(cr, x + 50, py + ph - 70, w - 100, 52, 8); cr.fill()
    for k in range(9):
        yy = py + ph - 64 + k * 5.2
        c.rgba((60, 60, 64, 255)); cr.rectangle(x + 56, yy, w - 112, 2.4); cr.fill()
    if fin == "hammertone":
        pass
    cv.alpha_composite(c.image())
    # Text on the plate.
    sx = lambda v: v * scale + ox
    sy = lambda v: v * scale + oy
    cv.alpha_composite(text_layer(W, H, (sx(x + 38), sy(ly + 24)), "ERAs", F("brand", int(24 * scale)), (245, 245, 245, 255), "lm"))
    cv.alpha_composite(text_layer(W, H, (sx(x + w - 38), sy(ly + 24)), code, F("label", int(22 * scale)), (245, 245, 245, 255), "rm"))
    cv.alpha_composite(text_layer(W, H, (sx(x + w / 2), sy(ly + 50)), name, F("label", int(20 * scale)), colour + (255,), "mm"))
    cv.alpha_composite(text_layer(W, H, (sx(x + w / 2), sy(ly + 84)), T["pedal_tag"], F("label", int(13 * scale)), (180, 180, 186, 255), "mm"))
    # Check LED.
    led(cv, sx(x + w / 2), sy(y + top_h + 12), (255, 40, 30), lit, int(7 * scale))


# --- channel strip (INPUT) -----------------------------------------------------------------------------
def draw_strip(cv, colour, lit):
    x, y, w, h = CX - 150, 30, 300, 568
    c = Cairo(W, H); cr = c.ctx
    c.rgba((0, 0, 0, 200)); rr(cr, x + 6, y + 10, w, h, 10); cr.fill()
    face = T["strip_face"]
    g = cairo.LinearGradient(x, 0, x + w, 0)
    g.add_color_stop_rgb(0, *(v / 255 for v in shade(face, 0.8))); g.add_color_stop_rgb(0.5, *(v / 255 for v in shade(face, 1.1)))
    g.add_color_stop_rgb(1, *(v / 255 for v in shade(face, 0.75)))
    cr.set_source(g); rr(cr, x, y, w, h, 10); cr.fill()
    for sy_ in (y + 14, y + h - 14):
        for sx_ in (x + 16, x + w - 16):
            c.rgba((60, 60, 64, 255)); cr.arc(sx_, sy_, 6, 0, 2 * math.pi); cr.fill()
    # VU meter.
    mx, my, mw, mh = x + 36, y + 40, w - 72, 120
    c.rgba((20, 20, 20, 255)); rr(cr, mx - 6, my - 6, mw + 12, mh + 12, 8); cr.fill()
    c.rgba((245, 228, 180, 255) if lit else (150, 140, 112, 255)); rr(cr, mx, my, mw, mh, 6); cr.fill()
    pcx, pcy = mx + mw / 2, my + mh + 40
    c.rgba((40, 30, 25, 255)); cr.set_line_width(2)
    cr.arc(pcx, pcy, 118, math.radians(-140), math.radians(-40)); cr.stroke()
    c.rgba((200, 40, 30, 255)); cr.set_line_width(5); cr.arc(pcx, pcy, 118, math.radians(-62), math.radians(-40)); cr.stroke()
    for k in range(11):
        a = math.radians(-140 + k * 10)
        c.rgba((40, 30, 25, 255)); cr.set_line_width(2)
        cr.move_to(pcx + math.cos(a) * 110, pcy + math.sin(a) * 110); cr.line_to(pcx + math.cos(a) * 124, pcy + math.sin(a) * 124); cr.stroke()
    a = math.radians(-70 if lit else -128)
    c.rgba((20, 16, 14, 255)); cr.set_line_width(2.5)
    cr.move_to(pcx, pcy - 30); cr.line_to(pcx + math.cos(a) * 128, pcy + math.sin(a) * 128); cr.stroke()
    # Knobs down the strip.
    for i, ky in enumerate((y + 230, y + 320, y + 410)):
        knob_cap(c, x + w / 2, ky, 30, cap=T["strip_knob"], skirt=(200, 200, 204), angle=-2.0 + i * 1.1)
    # XLR socket.
    c.rgba((30, 30, 32, 255)); cr.arc(x + w / 2, y + h - 70, 30, 0, 2 * math.pi); cr.fill()
    c.rgba((150, 150, 156, 255)); cr.set_line_width(3); cr.arc(x + w / 2, y + h - 70, 30, 0, 2 * math.pi); cr.stroke()
    for a in (-2.4, -0.7, 1.6):
        c.rgba((10, 10, 10, 255)); cr.arc(x + w / 2 + math.cos(a) * 14, y + h - 70 + math.sin(a) * 14, 4, 0, 2 * math.pi); cr.fill()
    cv.alpha_composite(c.image())
    tc = T["strip_text"]
    cv.alpha_composite(text_layer(W, H, (x + w / 2, y + 190), "ERAs " + T["strip_name"], F("label", 22), tc + (255,), "mm"))
    for i, (lab, ky) in enumerate((("GAIN", 230), ("WARMTH", 320), ("AIR", 410))):
        cv.alpha_composite(text_layer(W, H, (x + w / 2, y + ky + 46), lab, F("label", 14), tc + (230,), "mm"))
    cv.alpha_composite(text_layer(W, H, (x + w / 2, y + h - 26), "MIC / LINE", F("label", 13), tc + (200,), "mm"))
    led(cv, x + w - 40, y + 190, (90, 255, 120), lit, 6)


def strip_path(cr):
    rr(cr, CX - 150, 30, 300, 568, 10)


# --- amp head -------------------------------------------------------------------------------------------
AX, AY, AW, AH = CX - 300, 150, 600, 300


def amp_path(cr):
    rr(cr, AX, AY, AW, AH, 22)


def draw_amp(cv, colour, lit):
    x, y, w, h = AX, AY, AW, AH
    c = Cairo(W, H); cr = c.ctx
    c.rgba((0, 0, 0, 210)); rr(cr, x + 8, y + 12, w, h, 22); cr.fill()
    cv.alpha_composite(c.image())
    tol = to_img(panel_texture("tolex", 77) * (np.array(T["amp_tolex"], np.float32) / np.array(T["panel"]["base"], np.float32))[None, None, :])
    m = rounded_mask(W, H, (x, y, w, h), 22)
    cv.paste(tol, (0, 0), Image.composite(m, Image.new("L", (W, H), 0), m))
    c = Cairo(W, H); cr = c.ctx
    # Handle.
    c.rgba((20, 20, 20, 255)); rr(cr, CX - 80, y - 26, 160, 34, 14); cr.fill()
    c.rgba((70, 70, 72, 255)); cr.set_line_width(2); rr(cr, CX - 80, y - 26, 160, 34, 14); cr.stroke()
    # Front grille / logo panel.
    gx, gy, gw, gh = x + 26, y + 26, w - 52, 130
    c.rgba(T["amp_grille"] + (255,)); rr(cr, gx, gy, gw, gh, 8); cr.fill()
    rnd = random.Random(3)
    for k in range(0, int(gw), 6):
        c.rgba(shade(T["amp_grille"], 0.75) + (255,)); cr.set_line_width(1.2)
        cr.move_to(gx + k, gy); cr.line_to(gx + k + 40, gy + gh); cr.stroke()
    c.rgba(T["amp_piping"] + (255,)); cr.set_line_width(3); rr(cr, gx, gy, gw, gh, 8); cr.stroke()
    # Control panel.
    px_, py_, pw_, ph_ = x + 26, y + 172, w - 52, 104
    g = cairo.LinearGradient(0, py_, 0, py_ + ph_)
    pc = T["amp_panel"]
    g.add_color_stop_rgb(0, *(v / 255 for v in shade(pc, 1.15))); g.add_color_stop_rgb(1, *(v / 255 for v in shade(pc, 0.8)))
    cr.set_source(g); rr(cr, px_, py_, pw_, ph_, 6); cr.fill()
    for i in range(7):
        knob_cap(c, px_ + 60 + i * 66, py_ + 46, 19, cap=T["amp_knob"], angle=-2.0 + i * 0.5)
    # Jewel lamp.
    cv.alpha_composite(c.image())
    lab = ["GAIN", "BASS", "MID", "TREBLE", "PRES", "MASTER", "POWER"]
    for i, l in enumerate(lab):
        cv.alpha_composite(text_layer(W, H, (px_ + 60 + i * 66, py_ + 86), l, F("label", 12), T["amp_label"] + (255,), "mm"))
    glow_text(cv, (CX, gy + gh / 2), "ERAs", F("brand", 64), T["amp_logo"], True, blur_r=3)
    led(cv, x + w - 60, gy + gh / 2, (255, 60, 40), lit, 11)


# --- speaker cabinet ------------------------------------------------------------------------------------
KX, KY, KW, KH = CX - 240, 60, 480, 520


def cab_path(cr):
    rr(cr, KX, KY, KW, KH, 18)


def draw_cab(cv, colour, lit):
    x, y, w, h = KX, KY, KW, KH
    c = Cairo(W, H); cr = c.ctx
    c.rgba((0, 0, 0, 210)); rr(cr, x + 8, y + 12, w, h, 18); cr.fill()
    cv.alpha_composite(c.image())
    tol = to_img(panel_texture("tolex", 91) * (np.array(T["amp_tolex"], np.float32) / np.array(T["panel"]["base"], np.float32))[None, None, :])
    m = rounded_mask(W, H, (x, y, w, h), 18)
    cv.paste(tol, (0, 0), m)
    # Grille cloth: woven pattern.
    gx, gy, gw, gh = x + 30, y + 30, w - 60, h - 60
    gm = rounded_mask(W, H, (gx, gy, gw, gh), 10)
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    weave = 0.5 + 0.25 * np.sin(xx * 1.4) * np.sin(yy * 1.4) + 0.25 * np.sin((xx + yy) * 0.35)
    base = np.array(T["cab_cloth"], np.float32)
    cloth = to_img(base[None, None, :] * (0.7 + 0.45 * weave)[..., None] * (0.9 + 0.2 * fbm(W, H, 30, 3, 5))[..., None])
    cv.paste(cloth, (0, 0), gm)
    # Speaker shadows behind the cloth.
    sh = Image.new("RGBA", (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(sh)
    n = T.get("cab_speakers", 2)
    pos = [(CX, y + h * 0.3), (CX, y + h * 0.7)] if n == 2 else [(CX - 105, y + h * 0.3), (CX + 105, y + h * 0.3), (CX - 105, y + h * 0.7), (CX + 105, y + h * 0.7)]
    rad = 140 if n == 2 else 95
    for (sx_, sy_) in pos:
        d.ellipse([sx_ - rad, sy_ - rad, sx_ + rad, sy_ + rad], fill=(0, 0, 0, 90))
        d.ellipse([sx_ - rad * 0.3, sy_ - rad * 0.3, sx_ + rad * 0.3, sy_ + rad * 0.3], fill=(0, 0, 0, 70))
    sh = sh.filter(ImageFilter.GaussianBlur(10))
    sh.putalpha(Image.fromarray((np.asarray(sh)[..., 3] * (np.asarray(gm) / 255.0)).astype(np.uint8)))
    cv.alpha_composite(sh)
    c = Cairo(W, H); cr = c.ctx
    c.rgba(T["amp_piping"] + (255,)); cr.set_line_width(4); rr(cr, gx, gy, gw, gh, 10); cr.stroke()
    for (sx_, sy_) in ((x + 12, y + 12), (x + w - 12, y + 12), (x + 12, y + h - 12), (x + w - 12, y + h - 12)):
        c.rgba((190, 190, 196, 255)); cr.arc(sx_, sy_, 9, 0, 2 * math.pi); cr.fill()
    cv.alpha_composite(c.image())
    glow_text(cv, (CX, y + 70), "ERAs", F("brand", 40), T["amp_logo"], True, blur_r=3)


# --- tape machine (MASTER) ------------------------------------------------------------------------------
MX, MY, MW, MH = CX - 280, 40, 560, 548


def tape_path(cr):
    rr(cr, MX, MY, MW, MH, 16)


def draw_tape(cv, colour, lit, spin=0.0):
    x, y, w, h = MX, MY, MW, MH
    c = Cairo(W, H); cr = c.ctx
    c.rgba((0, 0, 0, 210)); rr(cr, x + 8, y + 12, w, h, 16); cr.fill()
    face = T["tape_face"]
    g = cairo.LinearGradient(0, y, 0, y + h)
    g.add_color_stop_rgb(0, *(v / 255 for v in shade(face, 1.12))); g.add_color_stop_rgb(1, *(v / 255 for v in shade(face, 0.78)))
    cr.set_source(g); rr(cr, x, y, w, h, 16); cr.fill()
    # Reels.
    for i, rx in enumerate((x + 140, x + w - 140)):
        ry = y + 150
        c.rgba((25, 25, 28, 255)); cr.arc(rx, ry, 118, 0, 2 * math.pi); cr.fill()
        c.rgba(T["tape_reel"] + (255,)); cr.arc(rx, ry, 112, 0, 2 * math.pi); cr.fill()
        c.rgba((60, 40, 30, 255)); cr.arc(rx, ry, 78 if i == 0 else 56, 0, 2 * math.pi); cr.fill()   # tape pack
        for k in range(3):
            a = spin + i + k * 2 * math.pi / 3
            c.rgba((15, 15, 18, 255)); cr.move_to(rx, ry); cr.arc(rx, ry, 102, a, a + 0.7); cr.close_path(); cr.fill()
        c.rgba((210, 210, 214, 255)); cr.arc(rx, ry, 16, 0, 2 * math.pi); cr.fill()
    # Tape path.
    c.rgba((60, 40, 30, 255)); cr.set_line_width(3)
    cr.move_to(x + 140 - 78, y + 150); cr.line_to(x + 120, y + 300); cr.line_to(x + w - 120, y + 300); cr.line_to(x + w - 140 + 56, y + 150); cr.stroke()
    c.rgba((170, 170, 176, 255)); rr(cr, CX - 70, y + 282, 140, 40, 6); cr.fill()      # head block
    for k in range(3):
        c.rgba((40, 40, 44, 255)); rr(cr, CX - 56 + k * 42, y + 290, 28, 24, 4); cr.fill()
    # VU meters.
    for i, vx in enumerate((x + 70, x + w - 250)):
        vy = y + 350
        c.rgba((20, 20, 20, 255)); rr(cr, vx - 6, vy - 6, 192, 106, 8); cr.fill()
        c.rgba((245, 225, 170, 255) if lit else (150, 140, 110, 255)); rr(cr, vx, vy, 180, 94, 6); cr.fill()
        pcx, pcy = vx + 90, vy + 130
        a = math.radians(-72 + 8 * i if lit else -128)
        c.rgba((30, 22, 18, 255)); cr.set_line_width(2.2)
        cr.move_to(pcx, pcy - 40); cr.line_to(pcx + math.cos(a) * 118, pcy + math.sin(a) * 118); cr.stroke()
        c.rgba((190, 40, 30, 255)); cr.set_line_width(4); cr.arc(pcx, pcy, 104, math.radians(-62), math.radians(-42)); cr.stroke()
    # Transport keys.
    for k in range(5):
        c.rgba((30, 30, 34, 255)); rr(cr, x + 120 + k * 66, y + h - 80, 52, 40, 6); cr.fill()
        c.rgba((200, 200, 206, 255)); rr(cr, x + 123 + k * 66, y + h - 78, 46, 32, 5); cr.fill()
    cv.alpha_composite(c.image())
    cv.alpha_composite(text_layer(W, H, (x + 30, y + 330), "ERAs " + T["tape_name"], F("label", 20), T["tape_text"] + (255,), "lm"))
    led(cv, x + w - 40, y + 330, (255, 50, 40), lit, 7)


# ================================================================================================ glow strips
def split_strips(page, base_name, draw_fn, param, x0=640, x1=1270):
    """draw_fn(canvas, lit) paints the lit-dependent layer. Cuts it into horizontal bands that never cross a
    Q-Link rectangle edge; bands that are empty in both frames are skipped."""
    frames = []
    for lit in (False, True):
        cv = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw_fn(cv, lit)
        frames.append(cv)
    k = 0
    for a, b in zip(CUTS[:-1], CUTS[1:]):
        if b - a < 2:
            continue
        crops = [f.crop((x0, a, x1, b)) for f in frames]
        if all(np.asarray(cp)[..., 3].max() < 3 for cp in crops):
            continue
        # Trim empty columns.
        al = np.maximum(np.asarray(crops[0])[..., 3], np.asarray(crops[1])[..., 3])
        cols = np.where(al.max(axis=0) > 2)[0]
        if len(cols) == 0:
            continue
        cx0, cx1 = int(cols[0]), int(cols[-1]) + 1
        crops = [cp.crop((cx0, 0, cx1, b - a)) for cp in crops]
        name = "%s_%d.png" % (base_name, k); k += 1
        save(film_strip(crops), name)
        add_art(page, name, x0 + cx0, a, cx1 - cx0, b - a, param=param, frames=2)


# ================================================================================================ pages
PAGE_INFO = {
    # page: (title, device kind, on param, colour key, pedal code letter, pedal name, knob labels)
    "INPUT":  ("INPUT  ·  PREAMP & MIC", "strip", "Input On", "input"),
    "PITCH":  ("PITCH", "pedal", "Pitch On", "pitch", "PX", "PITCH SHIFTER", ["BAL", "SHIFT", "FINE", "MODE"]),
    "DIST":   ("DISTORTION", "pedal", "Dist On", "dist", "DX", "DISTORTION", ["LEVEL", "TONE", "DRIVE", "MIX"]),
    "DELAY":  ("DELAY  ·  ECHO", "pedal", "Delay On", "delay", "EX", "ECHO / DELAY", ["LEVEL", "F.BACK", "TIME", "MODE"]),
    "MOD":    ("MODULATION", "pedal", "Mod On", "mod", "MX", "MODULATION", ["RATE", "DEPTH", "TWEAK", "MIX"]),
    "AMP":    ("AMPLIFIER", "amp", "Amp On", "amp"),
    "CAB":    ("CABINET", "cab", "Cab On", "cab"),
    "DYN":    ("DYNAMICS", "pedal", "Dyn On", "dyn", "CX", "DYNAMICS", ["LEVEL", "TONE", "ATTACK", "SUSTAIN"]),
    "REVERB": ("REVERB", "pedal", "Reverb On", "reverb", "RX", "REVERB", ["LEVEL", "TONE", "TIME", "MODE"]),
    "MASTER": ("MASTER  ·  OUTBOARD & EQ", "tape", "Master On", "master"),
}


import art_styles  # noqa: E402
art_styles.bind(sys.modules[__name__])


def device(kind, info, colour):
    if kind == "pedal" and T.get("pedal_style") in art_styles.PEDALS:
        code = info[4] + "-" + T["code_digit"]
        fn = art_styles.PEDALS[T["pedal_style"]]
        return (lambda cv, lit: fn(cv, colour, code, info[5], info[6], lit)), pedal_path
    if kind == "tape" and T.get("tape_style") in art_styles.TAPES:
        fn = art_styles.TAPES[T["tape_style"]]
        return (lambda cv, lit: fn(cv, colour, lit)), tape_path
    if kind == "amp" and T.get("amp_style") in art_styles.AMPS:
        fn = art_styles.AMPS[T["amp_style"]]
        return (lambda cv, lit: fn(cv, colour, lit)), amp_path
    if kind == "cab" and T.get("cab_style") in art_styles.CABS:
        fn = art_styles.CABS[T["cab_style"]]
        return (lambda cv, lit: fn(cv, colour, lit)), cab_path
    if kind == "pedal":
        code = info[4] + "-" + T["code_digit"]
        return (lambda cv, lit: draw_pedal(cv, colour, code, info[5], info[6], lit)), pedal_path
    if kind == "strip":
        return (lambda cv, lit: draw_strip(cv, colour, lit)), strip_path
    if kind == "amp":
        return (lambda cv, lit: draw_amp(cv, colour, lit)), amp_path
    if kind == "cab":
        return (lambda cv, lit: draw_cab(cv, colour, lit)), cab_path
    return (lambda cv, lit: draw_tape(cv, colour, lit)), tape_path


def device_page(name):
    info = PAGE_INFO[name]
    title, kind, param, ckey = info[0], info[1], info[2], info[3]
    colour = T["colours"][ckey]
    img = left_panel(title, name)
    TH.right_motif(img, name, sys.modules[__name__])
    draw, path = device(kind, info, colour)
    # Static device (unlit) in the background, dim outline.
    dev = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    draw(dev, False)
    img.alpha_composite(dev)
    outline_glow(img, path, shade(colour, 0.55), False)
    save(img.convert("RGB"), "bg_%s.png" % name.lower())
    # Lit layer: device lights (LED, meters) + glowing outline.
    def lit_layer(cv, lit):
        if not lit:
            return
        d = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        draw(d, True)
        # Only keep pixels that changed vs the unlit device (lights, meters): keeps the strips light.
        a = np.asarray(d).astype(np.int16); b = np.asarray(dev).astype(np.int16)
        diff = np.abs(a - b).max(axis=2) > 6
        out = np.asarray(d).copy(); out[~diff] = 0
        cv.alpha_composite(Image.fromarray(out, "RGBA"))
        outline_glow(cv, path, colour, True)
    split_strips(name, "glow_" + name.lower(), lit_layer, param)


# --- MAIN ------------------------------------------------------------------------------------------------
MAIN_ICONS = [  # (slot index, page)
    (4, "INPUT"), (5, "PITCH"), (6, "DIST"), (7, "DELAY"), (8, "MOD"), (9, "AMP"), (10, "CAB"), (11, "DYN"),
    (12, "REVERB"), (13, "MASTER")]


def icon(kind, colour, lit, size=88):
    """A small icon of a page's device (drawn large and scaled down for clean edges)."""
    S = 4
    big = Image.new("RGBA", (size * S, size * S), (0, 0, 0, 0))
    c = Cairo(size * S, size * S); cr = c.ctx
    s = size * S
    cr.scale(S, S)
    z = size
    col = colour if lit else shade(colour, 0.45)
    if kind == "pedal":
        c.rgba(col + (255,)); rr(cr, z * 0.24, z * 0.06, z * 0.52, z * 0.88, 6); cr.fill()
        c.rgba((20, 20, 20, 255)); rr(cr, z * 0.29, z * 0.38, z * 0.42, z * 0.12, 2); cr.fill()
        for i in range(3):
            c.rgba((30, 30, 30, 255)); cr.arc(z * (0.34 + i * 0.16), z * 0.2, z * 0.055, 0, 2 * math.pi); cr.fill()
        c.rgba(shade(col, 0.8) + (255,)); rr(cr, z * 0.29, z * 0.56, z * 0.42, z * 0.32, 3); cr.fill()
        c.rgba((255, 50, 40, 255) if lit else (70, 20, 20, 255)); cr.arc(z * 0.5, z * 0.31, z * 0.025, 0, 2 * math.pi); cr.fill()
    elif kind == "amp":
        c.rgba(shade(T["amp_tolex"], 1.6 if lit else 1.0) + (255,)); rr(cr, z * 0.08, z * 0.28, z * 0.84, z * 0.46, 5); cr.fill()
        c.rgba(col + (255,)); rr(cr, z * 0.14, z * 0.34, z * 0.72, z * 0.18, 2); cr.fill()
        for i in range(5):
            c.rgba((240, 240, 240, 255)); cr.arc(z * (0.2 + i * 0.15), z * 0.63, z * 0.035, 0, 2 * math.pi); cr.fill()
        c.rgba((20, 20, 20, 255)); rr(cr, z * 0.38, z * 0.2, z * 0.24, z * 0.08, 3); cr.fill()
    elif kind == "cab":
        c.rgba(shade(T["amp_tolex"], 1.6 if lit else 1.0) + (255,)); rr(cr, z * 0.14, z * 0.06, z * 0.72, z * 0.88, 5); cr.fill()
        c.rgba(col + (255,)); rr(cr, z * 0.2, z * 0.12, z * 0.6, z * 0.76, 3); cr.fill()
        for yy in (0.3, 0.7):
            c.rgba((0, 0, 0, 120)); cr.arc(z * 0.5, z * yy, z * 0.16, 0, 2 * math.pi); cr.fill()
    elif kind == "strip":
        c.rgba(col + (255,)); rr(cr, z * 0.32, z * 0.04, z * 0.36, z * 0.92, 4); cr.fill()
        c.rgba((245, 230, 180, 255) if lit else (120, 110, 90, 255)); rr(cr, z * 0.36, z * 0.1, z * 0.28, z * 0.16, 2); cr.fill()
        for yy in (0.4, 0.56, 0.72):
            c.rgba((25, 25, 25, 255)); cr.arc(z * 0.5, z * yy, z * 0.06, 0, 2 * math.pi); cr.fill()
    else:  # tape
        c.rgba(col + (255,)); rr(cr, z * 0.06, z * 0.12, z * 0.88, z * 0.76, 6); cr.fill()
        for xx in (0.3, 0.7):
            c.rgba((25, 25, 25, 255)); cr.arc(z * xx, z * 0.4, z * 0.17, 0, 2 * math.pi); cr.fill()
            c.rgba((200, 200, 205, 255)); cr.arc(z * xx, z * 0.4, z * 0.04, 0, 2 * math.pi); cr.fill()
        c.rgba((25, 25, 25, 255)); rr(cr, z * 0.2, z * 0.68, z * 0.6, z * 0.1, 2); cr.fill()
    big.alpha_composite(c.image())
    out = big.resize((size, size), Image.LANCZOS)
    if lit:
        g = Image.new("RGBA", (size + 40, size + 40), (0, 0, 0, 0))
        g.alpha_composite(out, (20, 20))
        halo = glow(g, 8, 1.6)
        res = Image.new("RGBA", (size + 40, size + 40), (0, 0, 0, 0))
        res.alpha_composite(halo); res.alpha_composite(g)
        return res.crop((20 - 8, 20 - 8, 20 + size + 8, 20 + size + 8))
    g = Image.new("RGBA", (size + 16, size + 16), (0, 0, 0, 0)); g.alpha_composite(out, (8, 8))
    return g


def main_page():
    img = base_page()
    TH.main_background(img, sys.modules[__name__])
    P = T["panel"]
    slots = [(k % 4, k // 4) for k in range(4, 16)]
    wells(img, slots, P["well"], P["well_rim"], P.get("well_line"))
    TH.main_logo(img, sys.modules[__name__])
    kinds = {k: PAGE_INFO[k][1] for k in PAGE_INFO}
    for slot, pg in MAIN_ICONS:
        col_, row_ = slot % 4, slot // 4
        info = PAGE_INFO[pg]
        colour = T["colours"][info[3]]
        frames = [icon(kinds[pg], colour, lit) for lit in (False, True)]
        fw, fh = frames[0].size
        x = SLOT_X[col_] + 122 - (fw - 88) // 2
        y = SLOT_Y[row_] + SLOT_H // 2 - fh // 2
        # keep inside the row's Q-Link rectangle
        y = max(SLOT_Y[row_] - 9, min(y, SLOT_Y[row_] + 116 - fh))
        name = "icon_%s.png" % pg.lower()
        save(film_strip(frames), name)
        add_art("MAIN", name, x, y, fw, fh, param=info[2], frames=2)
    save(img.convert("RGB"), "bg_main.png")


def write_ui():
    p = os.path.join(PLUG, "ui.json")
    ui = json.load(open(p))
    for pg in ui["pages"]:
        if pg["name"] in ART:
            pg["art"] = ART[pg["name"]]
    k = T["kit"]
    ui["kit"]["accent"] = k["accent"]
    ui["style"] = {"background": k["background"], "text": k["text"], "muted": k["muted"]}
    json.dump(ui, open(p, "w"), indent=1)


if __name__ == "__main__":
    want = [a.upper() for a in sys.argv[2:]]
    if not want or "MAIN" in want:
        main_page()
    for name in PAGE_INFO:
        if not want or name in want:
            device_page(name)
            print("painted", name)
    if not want:
        write_ui()
    else:
        # merge: keep existing art for pages not repainted
        p = os.path.join(PLUG, "ui.json"); ui = json.load(open(p))
        for pg in ui["pages"]:
            if pg["name"] in ART:
                pg["art"] = ART[pg["name"]]
        json.dump(ui, open(p, "w"), indent=1)
