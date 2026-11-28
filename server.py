#!/usr/bin/env python3
"""
Zoth Reality Shader & Theme Forge Server (Port :8134)
Engineered by 1nc0gn30 (@1nc0gn30) • NullAI Platform
"""

import argparse
import http.server
import json
import os
import socketserver
import urllib.parse

SCRIPT_DIR = os.path.dirname(os.path.abspath(__file__))
PUBLIC_DIR = os.path.join(SCRIPT_DIR, "public")

_TRUSTED_HOSTS = ("127.0.0.1", "localhost", "::1")


def _is_trusted_host(value) -> bool:
    """True only for loopback Host headers (DNS-rebinding guard)."""
    if not value:
        return False
    host = str(value).split("@")[-1].split(",")[0].strip()
    if host.startswith("["):
        hostname = host[1:].split("]")[0]
    else:
        try:
            import ipaddress as _ip
            if _ip.ip_address(host).is_loopback:
                return True
        except ValueError:
            hostname = host.split(":")[0].strip().lower()
    return hostname in _TRUSTED_HOSTS


def _cors_origin(handler) -> str:
    """Echo the Origin only when it is local; never '*'."""
    origin = handler.headers.get("Origin", "")
    if not origin:
        return "http://127.0.0.1"
    try:
        from urllib.parse import urlparse
        u = urlparse(origin)
    except Exception:
        return "http://127.0.0.1"
    if u.scheme in ("http", "https") and (u.hostname or "") in _TRUSTED_HOSTS:
        return origin
    return "http://127.0.0.1"

REALITIES = [
    {
        "id": "gold",
        "name": "Aurum Gold",
        "primary": "#D4AF37",
        "secondary": "#F59E0B",
        "bgVoid": "#05060A",
        "surface": "#0E121D",
        "text": "#F5E6AB",
    },
    {
        "id": "emerald",
        "name": "Sovereign Emerald",
        "primary": "#10B981",
        "secondary": "#059669",
        "bgVoid": "#040806",
        "surface": "#07160E",
        "text": "#A7F3D0",
    },
    {
        "id": "cyan",
        "name": "Cyber Cyan",
        "primary": "#38BDF8",
        "secondary": "#0284C7",
        "bgVoid": "#04070B",
        "surface": "#0A1322",
        "text": "#BAE6FD",
    },
    {
        "id": "crimson",
        "name": "Ghost Crimson",
        "primary": "#F43F5E",
        "secondary": "#BE123C",
        "bgVoid": "#0A0406",
        "surface": "#1A080E",
        "text": "#FECDD3",
    },
    {
        "id": "purple",
        "name": "Void Obsidian",
        "primary": "#8B5CF6",
        "secondary": "#6D28D9",
        "bgVoid": "#06040A",
        "surface": "#12091F",
        "text": "#DDD6FE",
    },
]


def hex_to_rgb(hex_str: str) -> dict:
    clean = hex_str.lstrip("#")
    num = int(clean, 16)
    return {"r": (num >> 16) & 255, "g": (num >> 8) & 255, "b": num & 255}


def compile_theme(reality_id: str, format_type: str) -> str:
    r = next((item for item in REALITIES if item["id"] == reality_id), REALITIES[0])
    rgb_p = hex_to_rgb(r["primary"])
    rgb_v = hex_to_rgb(r["bgVoid"])
    rgb_t = hex_to_rgb(r["text"])

    if format_type == "kde":
        return f"""[General]
Name=ZothOS {r['name']}
ColorScheme=ZothOS-{r['id']}

[Colors:Window]
BackgroundNormal={rgb_v['r']},{rgb_v['g']},{rgb_v['b']}
ForegroundNormal={rgb_t['r']},{rgb_t['g']},{rgb_t['b']}

[Colors:Selection]
BackgroundNormal={rgb_p['r']},{rgb_p['g']},{rgb_p['b']}
ForegroundNormal=5,6,10

[Colors:Button]
BackgroundNormal={rgb_v['r'] + 12},{rgb_v['g'] + 12},{rgb_v['b'] + 12}
ForegroundNormal={rgb_t['r']},{rgb_t['g']},{rgb_t['b']}"""

    if format_type == "alacritty":
        return f"""[colors.primary]
background = "{r['bgVoid']}"
foreground = "{r['text']}"

[colors.cursor]
text = "{r['bgVoid']}"
cursor = "{r['primary']}"

[colors.selection]
text = "{r['bgVoid']}"
background = "{r['primary']}"

[colors.normal]
black   = "{r['bgVoid']}"
red     = "#F43F5E"
green   = "#10B981"
yellow  = "{r['primary']}"
blue    = "#38BDF8"
magenta = "#8B5CF6"
cyan    = "#06B6D4"
white   = "{r['text']}" """.strip()

    if format_type == "css":
        return f""":root {{
  --zoth-reality-name: "{r['name']}";
  --zoth-reality-primary: {r['primary']};
  --zoth-reality-secondary: {r['secondary']};
  --zoth-reality-void: {r['bgVoid']};
  --zoth-reality-surface: {r['surface']};
  --zoth-reality-text: {r['text']};
  --zoth-border-accent: {r['primary']}3D;
  --zoth-shadow-glow: 0 0 24px {r['primary']}33;
}}"""

    if format_type == "frag":
        rgb_s = hex_to_rgb(r["secondary"])
        return f"""// Zoth Reality Kinetic Shader Fragment: {r['name']}
#ifdef GL_ES
precision mediump float;
#endif

uniform vec2 u_resolution;
uniform float u_time;

const vec3 c_primary = vec3({rgb_p['r']/255:.4f}, {rgb_p['g']/255:.4f}, {rgb_p['b']/255:.4f});
const vec3 c_secondary = vec3({rgb_s['r']/255:.4f}, {rgb_s['g']/255:.4f}, {rgb_s['b']/255:.4f});
const vec3 c_void = vec3({rgb_v['r']/255:.4f}, {rgb_v['g']/255:.4f}, {rgb_v['b']/255:.4f});

void main() {{
    vec2 st = gl_FragCoord.xy / u_resolution.xy;
    st.x *= u_resolution.x / u_resolution.y;
    vec2 pos = st * 3.0;
    float wave = sin(pos.x + u_time) * cos(pos.y + u_time * 0.8) * 0.5 + 0.5;
    vec3 col = mix(c_void, mix(c_primary, c_secondary, wave), pow(wave, 2.0));
    gl_FragColor = vec4(col, 1.0);
}}"""

    if format_type == "vert":
        return """// Zoth Standard Screen Quad Vertex Shader
attribute vec2 a_position;
void main() {
    gl_Position = vec4(a_position, 0.0, 1.0);
}"""

    return json.dumps(
        {
            "schema": "zothos/reality/v3",
            "id": r["id"],
            "name": r["name"],
            "palette": r,
        },
        indent=2,
    )


class RealityForgeHandler(http.server.SimpleHTTPRequestHandler):
    server_version = "RealityForge"
    sys_version = ""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, directory=PUBLIC_DIR, **kwargs)

    def _deny_non_loopback_host(self) -> bool:
        """Reject DNS-rebinding style Host headers with 403. True when denied."""
        if not _is_trusted_host(self.headers.get("Host", "")):
            body = b'{"error": "Forbidden: non-loopback Host header"}'
            self.send_response(403)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return True
        return False

    def _send_security_headers(self) -> None:
        """Loopback-hardened security headers on every response.

        No X-Frame-Options on purpose: it cannot express an allowlist and
        SAMEORIGIN would break the first-party Studio embed on :3000. The
        CSP frame-ancestors allowlist below is the enforced policy.
        NOTE: script/style 'unsafe-inline' covers this page's own first-party
        realities data + init scripts + presentational attributes (audited: no
        eval, no remote code, no external fetches — all scripts same-origin).
        Google Fonts allowlisted for the JetBrains Mono / Space Grotesk / Syne
        webfonts.
        """
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Referrer-Policy", "strict-origin-when-cross-origin")
        self.send_header(
            "Content-Security-Policy",
            "default-src 'self'; "
            "script-src 'self' 'unsafe-inline'; "
            "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; "
            "img-src 'self' data: blob:; "
            "font-src 'self' data: https://fonts.gstatic.com; "
            "connect-src 'self' http://127.0.0.1:* http://localhost:*; "
            "frame-ancestors 'self' http://127.0.0.1:3000 http://localhost:3000 http://127.0.0.1:* http://localhost:*; "
            "base-uri 'self'; "
            "object-src 'none'"
        )

    def end_headers(self) -> None:
        self._send_security_headers()
        super().end_headers()

    def do_OPTIONS(self) -> None:
        """Handle CORS preflight requests."""
        if self._deny_non_loopback_host():
            return
        self.send_response(204)
        self.send_header("Access-Control-Allow-Origin", _cors_origin(self))
        self.send_header("Vary", "Origin")
        self.send_header("Access-Control-Allow-Methods", "GET, OPTIONS")
        self.send_header("Access-Control-Allow-Headers", "Content-Type")
        self.end_headers()

    def do_GET(self):
        if self._deny_non_loopback_host():
            return
        parsed = urllib.parse.urlparse(self.path)
        path = parsed.path
        query = urllib.parse.parse_qs(parsed.query)

        if path in ("/health", "/api/health"):
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", _cors_origin(self))
            self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "status": "ok",
                        "service": "reality-shader-forge",
                        "version": "3.4.0",
                        "port": getattr(self.server, "port", 8134),
                        "mode": "standalone-sovereign",
                        "realities": [r["id"] for r in REALITIES],
                    }
                ).encode("utf-8")
            )
            return

        if path == "/api/status":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", _cors_origin(self))
            self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(
                json.dumps(
                    {
                        "status": "online",
                        "service": "reality-shader-forge",
                        "formats": ["kde", "alacritty", "css", "json", "frag", "vert"],
                        "realities": [r["name"] for r in REALITIES],
                        "free_open_access": True,
                    }
                ).encode("utf-8")
            )
            return

        if path == "/api/realities":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.send_header("Access-Control-Allow-Origin", _cors_origin(self))
            self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(json.dumps({"realities": REALITIES}).encode("utf-8"))
            return

        if path == "/api/compile":
            reality_id = query.get("reality", ["gold"])[0]
            fmt = query.get("format", ["kde"])[0]
            compiled = compile_theme(reality_id, fmt)

            self.send_response(200)
            if fmt == "json":
                self.send_header("Content-Type", "application/json")
            elif fmt == "css":
                self.send_header("Content-Type", "text/css")
            else:
                self.send_header("Content-Type", "text/plain")
            self.send_header("Access-Control-Allow-Origin", _cors_origin(self))
            self.send_header("Vary", "Origin")
            self.end_headers()
            self.wfile.write(compiled.encode("utf-8"))
            return

        return super().do_GET()


class ThreadingTCPServer(socketserver.ThreadingMixIn, socketserver.TCPServer):
    allow_reuse_address = True


def main():
    parser = argparse.ArgumentParser(description="Zoth Reality Shader & Theme Forge Daemon")
    parser.add_argument("--version", action="version", version="reality-shader-forge 3.4.0")
    parser.add_argument("--port", type=int, default=8134, help="Port to bind (default: 8134)")
    parser.add_argument("--status", action="store_true", help="Print service status and exit")
    parser.add_argument("--json", action="store_true", help="Output status as JSON")
    args = parser.parse_args()

    if args.status or args.json:
        payload = {
            "service": "reality-shader-forge",
            "version": "3.4.0",
            "port": args.port,
            "realities": [r["id"] for r in REALITIES],
            "formats": ["kde", "alacritty", "css", "json", "frag", "vert"],
            "status": "ready",
        }
        print(json.dumps(payload, indent=2))
        return

    server = ThreadingTCPServer(("127.0.0.1", args.port), RealityForgeHandler)
    server.port = args.port
    print(f"⚡ Reality Shader & Theme Forge running on http://127.0.0.1:{args.port} (serving {PUBLIC_DIR})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStopping Reality Shader Forge...")
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
