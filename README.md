# ERAs — seven decades of multi-effects for the MPC

**Version 1.1.0** · by ECHOSCAPE

Seven multi-effect plugins for the Akai MPC (standalone and desktop), one per decade from the 1960s to the 2020s, all built on one engine: input, pitch, drive, delay, modulation, amp, cab, dynamics, reverb and a master section, each decade with its own models, artwork, knobs and presets. Your own NAM captures and IRs load from a Content folder.

## Download all seven

| File | For |
|---|---|
| [`ERAs-all-decades-v1.1.0-MPC-32bit.zip`](https://github.com/Echoscape/ERAS-Mpc-Vst/raw/main/download/ERAs-all-decades-v1.1.0-MPC-32bit.zip) | MPC X, X SE, Live, Live II, One, One+, Key 61, Key 37, Force (standalone) (42 MB) |
| [`ERAs-all-decades-v1.1.0-MPC-64bit.zip`](https://github.com/Echoscape/ERAS-Mpc-Vst/raw/main/download/ERAs-all-decades-v1.1.0-MPC-64bit.zip) | MPC Live III, XL, Sample (standalone) (43 MB) |
| [`ERAs-all-decades-v1.1.0-Windows-VST2.zip`](https://github.com/Echoscape/ERAS-Mpc-Vst/raw/main/download/ERAs-all-decades-v1.1.0-Windows-VST2.zip) | MPC desktop software on Windows (80 MB) |
| [`ERAs-all-decades-v1.1.0-Windows-VST3.zip`](https://github.com/Echoscape/ERAS-Mpc-Vst/raw/main/download/ERAs-all-decades-v1.1.0-Windows-VST3.zip) | Windows DAWs that load VST3 (x64 and ARM64), generic controls, no custom window (3 MB) |
| [`ERAs-all-decades-v1.1.0-Windows-CLAP.zip`](https://github.com/Echoscape/ERAS-Mpc-Vst/raw/main/download/ERAs-all-decades-v1.1.0-Windows-CLAP.zip) | Windows DAWs that load CLAP (x64, ARM64 in a subfolder), generic controls, no custom window (3 MB) |

Each zip holds all seven plugin folders. Standalone MPC: copy them into **VST2 Plugins** on your USB drive or SD card and restart.

## The decades

| Decade | Repo | Look |
|---|---|---|
| ERAs 1960s | [Eras-1960s---Echoscape-MPC-VST](https://github.com/Echoscape/Eras-1960s---Echoscape-MPC-VST) | walnut and psychedelic-poster panels, cartoon retro pedals, a two-track tape deck. |
| ERAs 1970s | [Eras-1970s---Echoscape-MPC-VST](https://github.com/Echoscape/Eras-1970s---Echoscape-MPC-VST) | brown tolex and sunset stripes, cosmic galaxy-swirl pedals, a 24-track tape machine. |
| ERAs 1980s | [Eras-1980s---Echoscape-MPC-VST](https://github.com/Echoscape/Eras-1980s---Echoscape-MPC-VST) | neon synthwave grid, purple neon pedals, a digital master deck. |
| ERAs 1990s | [Eras-1990s---Echoscape-MPC-VST](https://github.com/Echoscape/Eras-1990s---Echoscape-MPC-VST) | xerox and duct tape, rusty grunge pedals with taped stencil labels, a stencil 4-track. |
| ERAs 2000s | [Eras-2000s---Echoscape-MPC-VST](https://github.com/Echoscape/Eras-2000s---Echoscape-MPC-VST) | brushed metal and chrome, LCD glitch pedals, a hard disk and tape master. |
| ERAs 2010s | [Eras-2010s---Echoscape-MPC-VST](https://github.com/Echoscape/Eras-2010s---Echoscape-MPC-VST) | pastel vaporwave, boutique brushed-metal pedals with tube windows, a cassette-and-laptop master. |
| ERAs 2020s | [ERAS-2020-MPC-VSYPT](https://github.com/Echoscape/ERAS-2020-MPC-VSYPT) | aurora glass, holographic wireframe pedals, a neon tube amp head, a glitch cab and a neon tape deck. |

![ERAs 1960s](images/eras-1960s-main.png)
![ERAs 1970s](images/eras-1970s-main.png)
![ERAs 1980s](images/eras-1980s-main.png)
![ERAs 1990s](images/eras-1990s-main.png)
![ERAs 2000s](images/eras-2000s-main.png)
![ERAs 2010s](images/eras-2010s-main.png)
![ERAs 2020s](images/eras-2020s-main.png)

## Source

- `eras_engine/` — the shared DSP engine (C++), the art, UI and preset tools.
- `decades/` — each decade's theme, layout, knob style and factory presets.
- `eras_build_all.sh <decade>` builds one decade inside the [MPC Plugin SDK](https://github.com/Echoscape/mpc-sdk) (it syncs the engine into `plugins/ERAs <decade>/src`).

Model, preset and pedal names are original; no artist, band or brand names are used. MIT licence.
