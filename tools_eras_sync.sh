#!/bin/sh
# Copy the shared ERAs engine into one decade's plugin source folder.
set -e
P="$1"
SRC="$P/src"
for f in eras_engine/*.h; do cp "$f" "$SRC/"; done
main=$(ls "$SRC"/*.cpp | head -1)
cp eras_engine/ERAs.cpp "$main"
