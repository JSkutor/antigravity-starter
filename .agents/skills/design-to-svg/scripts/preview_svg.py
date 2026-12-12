#!/usr/bin/env python3
"""Zero-dependency local live SVG dieline preview server with zoom, dieline toggle, mm readout & 50% ref overlay."""

from __future__ import annotations

import argparse
import json
import mimetypes
import socket
import sys
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from _browser_util import parse_svg_dimensions, strip_xml_decl  # noqa: E402

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")


def pick_port(preferred: int) -> int:
    for port in range(preferred, preferred + 20):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return port
            except OSError:
                continue
    return 0


def build_html(svg_path: Path, dieline_layer: str, has_ref: bool) -> str:
    dims = parse_svg_dimensions(svg_path)
    w_mm = dims["width_mm"] or 100.0
    h_mm = dims["height_mm"] or 100.0
    svg_inline = strip_xml_decl(svg_path.read_text(encoding="utf-8"))
    ref_controls = (
        '<label class="ctrl">시안 겹쳐보기 <input id="ref-alpha" type="range" min="0" max="100" value="0"> <span id="ref-pct">0%</span></label>'
        if has_ref
        else ""
    )
    ref_img = '<img id="ref-overlay" src="/__ref" alt="reference overlay">' if has_ref else ""

    return f"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<title>SVG Dieline Live Preview — {svg_path.name}</title>
<style>
  * {{ box-sizing: border-box; }}
  body {{ margin: 0; background: #181a1f; color: #e5e7eb; font-family: Pretendard, "Apple SD Gothic Neo", "Malgun Gothic", sans-serif; }}
  #bar {{
    position: fixed; top: 0; left: 0; right: 0; height: 52px; background: #111318;
    border-bottom: 1px solid #2b303b; display: flex; align-items: center; justify-content: space-between;
    padding: 0 18px; z-index: 9999; font-size: 13px; gap: 12px;
  }}
  .grp {{ display: flex; align-items: center; gap: 8px; }}
  .title {{ font-weight: 700; color: #fff; margin-right: 6px; }}
  button {{
    background: #232732; color: #e5e7eb; border: 1px solid #353b4a; border-radius: 6px;
    padding: 5px 11px; font-size: 12px; font-weight: 600; cursor: pointer;
  }}
  button:hover {{ background: #2f3545; }}
  button.active {{ background: #e87a1e; border-color: #e87a1e; color: #fff; }}
  .ctrl {{ display: flex; align-items: center; gap: 6px; color: #cbd5e1; font-size: 12px; }}
  .meta {{ color: #9ca3af; font-size: 12px; font-variant-numeric: tabular-nums; }}
  .dot {{ display: inline-block; width: 8px; height: 8px; border-radius: 50%; background: #22c55e; margin-right: 6px; }}
  #viewport {{ padding: 72px 28px 40px; min-height: 100vh; display: flex; justify-content: center; align-items: flex-start; overflow: auto; }}
  #stage {{ position: relative; background: #ffffff; box-shadow: 0 24px 64px rgba(0,0,0,0.48); transform-origin: top center; }}
  #stage svg {{ display: block; width: {w_mm * 2.0:.2f}px; height: {h_mm * 2.0:.2f}px; }}
  #ref-overlay {{ position: absolute; inset: 0; width: 100%; height: 100%; object-fit: fill; opacity: 0; pointer-events: none; }}
</style>
</head>
<body>
<div id="bar">
  <div class="grp">
    <span class="title">SVG 도면 프리뷰</span>
    <button type="button" data-zoom="fit">화면 맞춤</button>
    <button type="button" data-zoom="1">100%</button>
    <button type="button" data-zoom="2">200%</button>
    <button type="button" id="toggle-dieline" class="active">칼선 가이드</button>
    {ref_controls}
  </div>
  <div class="grp">
    <span class="meta" id="coords">좌표: -- mm</span>
    <span class="meta">{w_mm:.2f} × {h_mm:.2f}mm</span>
    <span class="meta"><span class="dot"></span>자동 새로고침</span>
  </div>
</div>
<div id="viewport">
  <div id="stage">
    {svg_inline}
    {ref_img}
  </div>
</div>
<script>
(function() {{
  var stage = document.getElementById('stage');
  var svg = stage.querySelector('svg');
  var wMm = {w_mm:.4f};
  var hMm = {h_mm:.4f};
  var dielineId = {json.dumps(dieline_layer)};

  function setZoom(mode) {{
    var s = 1;
    if (mode === 'fit') {{
      var availW = window.innerWidth - 72;
      var availH = window.innerHeight - 120;
      s = Math.min(availW / (wMm * 2), availH / (hMm * 2), 1.4);
    }} else {{
      s = parseFloat(mode) || 1;
    }}
    stage.style.transform = 'scale(' + s + ')';
    document.querySelectorAll('button[data-zoom]').forEach(function(b) {{
      b.classList.toggle('active', b.getAttribute('data-zoom') === String(mode));
    }});
  }}
  document.querySelectorAll('button[data-zoom]').forEach(function(b) {{
    b.addEventListener('click', function() {{ setZoom(b.getAttribute('data-zoom')); }});
  }});
  setZoom('fit');

  var dBtn = document.getElementById('toggle-dieline');
  dBtn.addEventListener('click', function() {{
    var g = document.getElementById(dielineId);
    if (!g) return;
    var hidden = g.style.display === 'none';
    g.style.display = hidden ? '' : 'none';
    dBtn.classList.toggle('active', hidden);
  }});

  var slider = document.getElementById('ref-alpha');
  var pct = document.getElementById('ref-pct');
  var refImg = document.getElementById('ref-overlay');
  if (slider && refImg) {{
    slider.addEventListener('input', function() {{
      refImg.style.opacity = String(parseInt(slider.value, 10) / 100);
      if (pct) pct.textContent = slider.value + '%';
    }});
  }}

  var coords = document.getElementById('coords');
  if (svg && coords) {{
    svg.addEventListener('mousemove', function(e) {{
      var rect = svg.getBoundingClientRect();
      var x = ((e.clientX - rect.left) / rect.width) * wMm;
      var y = ((e.clientY - rect.top) / rect.height) * hMm;
      coords.textContent = '좌표: ' + x.toFixed(1) + ', ' + y.toFixed(1) + ' mm';
    }});
  }}

  var lastMtime = null;
  setInterval(function() {{
    fetch('/__mtime').then(function(r) {{ return r.json(); }}).then(function(d) {{
      if (lastMtime !== null && d.mtime !== lastMtime) location.reload();
      lastMtime = d.mtime;
    }}).catch(function() {{}});
  }}, 1000);
}})();
</script>
</body>
</html>
"""


def main() -> None:
    parser = argparse.ArgumentParser(description="Start a local live SVG dieline preview server.")
    parser.add_argument("svg", type=Path, help="Path to SVG file to preview.")
    parser.add_argument("--ref", type=Path, default=None, help="Optional reference concept image for 50% overlay slider.")
    parser.add_argument("--dieline-layer", default="Layer_Dieline_Guides", help="Layer ID toggled by Dieline button.")
    parser.add_argument("--port", type=int, default=8766, help="Preferred HTTP port (default: 8766).")
    args = parser.parse_args()

    svg_path = args.svg.resolve()
    ref_path = args.ref.resolve() if args.ref and args.ref.is_file() else None
    if not svg_path.is_file():
        raise SystemExit(f"SVG file not found: {svg_path}")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, fmt: str, *a: object) -> None:
            return

        def do_GET(self) -> None:
            p = urlparse(self.path).path
            if p == "/__mtime":
                mt = svg_path.stat().st_mtime if svg_path.exists() else 0.0
                body = json.dumps({"mtime": mt}).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if p == "/__ref" and ref_path and ref_path.is_file():
                body = ref_path.read_bytes()
                ctype = mimetypes.guess_type(str(ref_path))[0] or "image/png"
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", ctype)
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            if p in ("/", "/index.html"):
                body = build_html(svg_path, args.dieline_layer, ref_path is not None).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return
            self.send_error(HTTPStatus.NOT_FOUND)

    port = pick_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), Handler)
    actual_port = server.server_address[1]
    print(f"SVG Live Preview running at: http://127.0.0.1:{actual_port}/", flush=True)
    print(f"Watching: {svg_path}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
