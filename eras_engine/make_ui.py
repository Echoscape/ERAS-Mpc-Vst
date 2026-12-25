"""make_ui.py <plugin dir> - writes the ERAs ui.json (same layout in every decade).
Pages: MAIN (logo + on/off for every page) and ten device pages, settings in the left half,
the big glowing device in the right half. art.py adds pictures afterwards."""
import json, sys, os

def K(p, **kw): d = {"param": p, "widget": "knob"}; d.update(kw); return d
def S(p, **kw): d = {"param": p, "widget": "switch"}; d.update(kw); return d
E = "empty"

def left(rows):
    """rows: 4 pairs -> 16 slots with the right half empty."""
    out = []
    for a, b in rows: out += [a, b, E, E]
    return out

PAGES = [
    ("MAIN", ["empty"] * 4 + [S("Input On"), S("Pitch On"), S("Dist On"), S("Delay On"),
                              S("Mod On"), S("Amp On"), S("Cab On"), S("Dyn On"),
                              S("Reverb On"), S("Master On"), K("Mix"), K("Volume")]),
    ("INPUT", left([(K("Preamp"), K("Mic")), (K("In Gain"), K("Warmth")), (K("Low Cut"), K("Air")), (S("Input On"), S("NAM HQ"))])),
    ("PITCH", left([(K("Pitch Mode", overlay="menu"), K("Semis")), (K("Fine"), K("Key", overlay="menu")),
                    (K("Scale", overlay="menu"), K("Speed")), (S("Pitch On"), K("Pitch Mix"))])),
    ("DIST", left([(K("Dist Model"), K("Drive")), (K("Dist Tone", polarity="bipolar"), K("Dist Level")),
                   (K("Character", polarity="bipolar"), K("Dist Mix")), (S("Dist On"), E)])),
    ("DELAY", left([(K("Dly Model"), K("Dly Div", overlay="menu")), (K("Dly Time"), K("Feedback")),
                    (K("Dly Tone"), K("Wobble")), (S("Delay On"), K("Dly Mix"))])),
    ("MOD", left([(K("Mod Model"), K("Mod Div", overlay="menu")), (K("Rate"), K("Depth")),
                  (K("Tweak"), K("Mod Mix")), (S("Mod On"), K("Spread"))])),
    ("AMP", left([(K("Amp Model"), K("Amp Gain")), (K("Bass"), K("Middle")), (K("Treble"), K("Presence")),
                  (S("Amp On"), K("Amp Master"))])),
    ("CAB", left([(K("Cab Model"), S("Mic Type")), (K("Mic Pos"), K("Room")), (K("Cab Low Cut"), K("Cab High Cut")),
                  (S("Cab On"), E)])),
    ("DYN", left([(K("Dyn Model"), S("Dyn Position")), (K("Threshold"), K("Ratio")), (K("Attack"), K("Release")),
                  (S("Dyn On"), K("Gate"))])),
    ("REVERB", left([(K("Rev Model"), K("Decay")), (K("Pre-Delay"), K("Rev Tone")), (K("Size"), K("Rev Mod")),
                     (S("Reverb On"), K("Rev Mix"))])),
    ("MASTER", left([(K("Machine"), K("M Drive")), (K("M Low Cut"), K("M Low")), (K("M Mid"), K("M High")),
                     (S("Master On"), K("M High Cut"))])),
]

def build(accent="ffffb347", bg="ff0d0b0a", text="fff6efe2", muted="ffd9cdb8"):
    pages = []
    for name, ctrls in PAGES:
        pages.append({"name": name, "background": "bg_%s.png" % name.lower(), "controls": ctrls})
    return {"kit": {"theme": "mono", "accent": accent}, "qlinkGroups": "rows",
            "style": {"background": bg, "text": text, "muted": muted}, "pages": pages}

if __name__ == "__main__":
    d = sys.argv[1]
    old = {}
    p = os.path.join(d, "ui.json")
    if os.path.exists(p):
        old = json.load(open(p))
    u = build(*(sys.argv[2:6]))
    # keep art already written by art.py
    for pg in u["pages"]:
        for op in old.get("pages", []):
            if op.get("name") == pg["name"] and "art" in op: pg["art"] = op["art"]
    json.dump(u, open(p, "w"), indent=1)
    print("wrote", p)
