<div align="center">

# Zoth Reality Shader & Theme Forge

<p>WebGL/Canvas shader synthesizer and ZothOS desktop theme compiler (v3.4.0) with zero Python runtime dependencies.</p>

![version](https://img.shields.io/badge/version-3.4.0-blue?style=flat-square)
![license](https://img.shields.io/badge/license-MIT-green?style=flat-square)
![port](https://img.shields.io/badge/port-8134-lightgrey?style=flat-square)
![tests](https://img.shields.io/badge/tests-pytest-yellow?style=flat-square)

<br/>

![Reality Shader Forge preview](public/og-banner.jpg)

</div>

| Realities | Output formats | Default port | Python dependencies |
| :---: | :---: | :---: | :---: |
| 5 | 6 (`kde`, `alacritty`, `css`, `json`, `frag`, `vert`) | `8134` | 0 (stdlib only) |

## What It Does

Compiles one of five color palettes ("Zoth Realities") into deterministic desktop and web theme files, served with an interactive browser workstation (`public/index.html`) and a zero-dependency Python HTTP/CLI compiler (`server.py`, `bin/reality-shader-forge`).

| ID | Name | Primary | Void |
| :--- | :--- | :--- | :--- |
| `gold` | Aurum Gold | `#D4AF37` | `#05060A` |
| `emerald` | Sovereign Emerald | `#10B981` | `#040806` |
| `cyan` | Cyber Cyan | `#38BDF8` | `#04070B` |
| `crimson` | Ghost Crimson | `#F43F5E` | `#0A0406` |
| `purple` | Void Obsidian | `#8B5CF6` | `#06040A` |

Output formats:

- `kde` — KDE Plasma 6 `[General]`, `[Colors:Window]`, `[Colors:Selection]`, `[Colors:Button]` RGB `.colors` scheme (`ZothOS-<reality>`).
- `alacritty` — Alacritty TOML `[colors.primary]`, `[colors.cursor]`, `[colors.selection]`, `[colors.normal]`.
- `css` — CSS `:root` custom properties (`--zoth-reality-primary`, `--zoth-reality-secondary`, `--zoth-reality-void`, `--zoth-reality-surface`, `--zoth-reality-text`, `--zoth-border-accent`, `--zoth-shadow-glow`).
- `frag` — GLSL fragment shader (`.frag`) for procedural kinetic particle / reality waves.
- `vert` — GLSL standard screen quad vertex shader (`.vert`).
- `json` — Structured `zothos/reality/v3` palette descriptor.

Also included: Unicode Braille TUI (`bin/reality-shader-forge-tui`) with terminal sparkline (`U+2800`) telemetry and benchmark harness, and an optional desktop shell wrapper (`electron/main.cjs`, port `8134`).

## 30-Second Quickstart

```bash
git clone https://github.com/1nc0gn30/reality-shader-forge.git
cd reality-shader-forge
python3 server.py --port 8134
```

Verify service health:

```bash
curl -s http://127.0.0.1:8134/health
```

On ZothOS v3.4.0 workstations, `reality-shader-forge` and `reality-shader-forge-tui` are installed on the system `PATH` and connect to the Zoth Studio v2 dossier (`https://zoth.nullai.tech/tools/reality-shader-forge`) over loopback `127.0.0.1:8134`.

## Architecture

```mermaid
flowchart LR
    UI["Browser workstation<br/>public/index.html"] --> API["server.py :8134<br/>ThreadingTCPServer"]
    CLI["bin/reality-shader-forge<br/>--reality --format"] --> API
    TUI["bin/reality-shader-forge-tui<br/>--json --benchmark"] --> API
    API --> C["compile_theme()"]
    C --> KDE["KDE .colors"]
    C --> TOML["Alacritty .toml"]
    C --> CSS["CSS :root tokens"]
    C --> GLSL["GLSL frag + vert"]
    C --> JSON["zothos/reality/v3 JSON"]
```

<details>
<summary>Repository layout</summary>

```text
reality-shader-forge/
├── bin/
│   ├── reality-shader-forge                # Theme compiler & status CLI
│   └── reality-shader-forge-tui            # Unicode U+2800 Braille TUI & benchmark
├── electron/main.cjs                       # Optional desktop shell wrapper (:8134)
├── public/index.html                       # Interactive shader & theme preview workstation
├── server.py                               # ThreadingTCPServer REST API & static host (:8134)
└── tests/test_reality_shader_forge.py      # Pytest compiler, CLI, & HTTP API suite
```

</details>

## CLI & API

| Interface | Command / Route | Purpose |
| :--- | :--- | :--- |
| CLI | `./bin/reality-shader-forge --help` | Show help |
| CLI | `./bin/reality-shader-forge --version` | Show version (`3.4.0`) |
| CLI | `./bin/reality-shader-forge --status --json` | Daemon and install status as JSON |
| CLI | `./bin/reality-shader-forge --list [--json]` | List all five Zoth Realities |
| CLI | `./bin/reality-shader-forge --reality <id> --format <fmt>` | Compile a theme to stdout (`kde`, `alacritty`, `css`, `json`) |
| CLI | `./bin/reality-shader-forge --serve 8134` | Serve the HTTP workstation on port `8134` |
| CLI | `./bin/reality-shader-forge-tui --json` | TUI telemetry and benchmark as JSON |
| API | `GET /health`, `GET /api/health` | Service status, version, bound port, reality IDs |
| API | `GET /api/status` | Online status, supported formats, reality names |
| API | `GET /api/realities` | Full hex palette definitions for all five realities |
| API | `GET /api/compile?reality=<id>&format=<fmt>` | Compile a theme (`reality=gold\|emerald\|cyan\|crimson\|purple`, `format=kde\|alacritty\|css\|json`) |

```bash
# Compile a reality into KDE Plasma, Alacritty, CSS, or JSON
./bin/reality-shader-forge --reality emerald --format kde > ~/.local/share/color-schemes/ZothOS-emerald.colors
./bin/reality-shader-forge --reality gold --format alacritty > alacritty-gold.toml
./bin/reality-shader-forge --reality cyan --format css > reality-cyan.css
./bin/reality-shader-forge --reality crimson --format json

# Run the Unicode Braille TUI benchmark
./bin/reality-shader-forge-tui --json
```

## Testing & Verification

```bash
python3 -m pytest -q
./bin/reality-shader-forge --status --json
gitleaks detect --source . --no-banner --redact
```

## Support

Zoth Reality Shader & Theme Forge is 100% free and open-source with zero paywalls. Optional community support:

- [Buy Us a Coffee via Stripe](https://buy.stripe.com/3cIfZg27PdKo2D64Ocfw40X)
- **Solana Tip Address**: `GG2eQbVh8ut1BK6j1A2tz7pSySdLpD38BgyEhGcxdXoK`

## License & Attribution

Engineered by **Neal Frazier Tech (`@1nc0gn30`) • NullAI Platform** ([https://nullai.tech](https://nullai.tech)) • [GitHub Repository](https://github.com/1nc0gn30/reality-shader-forge). Released under the [MIT License](LICENSE).
