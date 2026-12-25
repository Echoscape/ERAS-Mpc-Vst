"""level_presets.py <plugin dir> - render every preset through host_sim and set its Volume so the decade's
presets sit at matched loudness (guitar / bass on a plucked part, the rest on drums at about the dry level)."""
import os, re, subprocess, sys, wave
import numpy as np

P = os.path.abspath(sys.argv[1])
SDK = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
so = [f for f in os.listdir(os.path.join(P, "build", "native")) if f.endswith(".so")][0]
SO = os.path.join(P, "build", "native", so)
ERA = os.path.join(P, "src", "era.h")
txt = open(ERA).read()
names = re.findall(r'prog\("([^"]+)"', txt)

def rms(path):
    w = wave.open(path); a = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(float) / 32768
    return 20 * np.log10(np.sqrt((a ** 2).mean()) + 1e-9)

def render(args, inp):
    out = "/tmp/lvl.wav"
    subprocess.run([os.path.join(SDK, ".sdk-tools", "host_sim"), SO, "render", "--out", out, "--seconds", "8", "--input", inp] + args,
                   check=True, capture_output=True, env=dict(os.environ, MPC_PLUGIN_FOLDER="/nonexistent"))
    return rms(out)

dry = {i: render(["--set", "Mix=0"], i) for i in ("pluck", "drums")}
target = {"GTR": dry["pluck"] + 4.0, "BAS": dry["pluck"] + 4.0, "DRM": dry["drums"] + 1.0, "VOX": dry["pluck"] + 1.5,
          "BUS": dry["drums"] + 1.0, "MST": dry["drums"] + 2.0}
changes = {}
for i, n in enumerate(names):
    kind = n.split()[0]
    inp = "pluck" if kind in ("GTR", "BAS", "VOX") else "drums"
    lev = render(["--program", str(i)], inp)
    changes[n] = target.get(kind, lev) - lev
    print("%-26s %6.1f dB -> adjust %+5.1f" % (n, lev, changes[n]))

def patch(m):
    name, body = m.group(1), m.group(2)
    d = changes.get(name, 0.0)
    mv = re.search(r"\{kVolume, (-?[0-9.]+)f?\}", body)
    cur = float(mv.group(1)) if mv else 0.0
    new = max(-24.0, min(12.0, round(cur + d, 1)))
    if mv:
        body = body.replace(mv.group(0), "{kVolume, %.1ff}" % new)
    elif abs(new) >= 0.3:
        body = "{kVolume, %.1ff}, " % new + body
    return 'prog("%s", { %s' % (name, body)

txt = re.sub(r'prog\("([^"]+)", \{ ((?:.|\n)*?)\}\);', lambda m: patch(m) + "});", txt)
open(ERA, "w").write(txt)
print("patched", ERA)
