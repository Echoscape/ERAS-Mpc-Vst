#!/bin/sh
# Build one ERAs decade end to end: engine sync, ui, art, native build, preset levels, desktop layout, full build.
set -e
P="plugins/ERAs $1"
./tools_eras_sync.sh "$P"
python3 eras_engine/make_ui.py "$P" >/dev/null
python3 tools/apply_knob_styles.py "$P" >/dev/null
python3 eras_engine/art.py "$P" >/dev/null
python3 tools/build.py "$P" 2>&1 | grep -E "errors|ERROR|error:" || true
if [ "$2" = "level" ]; then python3 eras_engine/level_presets.py "$P" | tail -1; ./tools_eras_sync.sh "$P"; python3 tools/build.py "$P" 2>&1 | grep -E "errors" ; fi
python3 eras_engine/gui_layout.py "$P" >/dev/null
python3 tools/build.py "$P" --desktop 2>&1 | grep -E "errors|Build finished"
