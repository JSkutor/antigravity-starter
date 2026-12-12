#!/usr/bin/env python3
"""
Pet Detail Page — Zero-Dependency Live Preview Dev Server

Serves a detail-page project directory over HTTP with:
  - Automatic live reload (preserving scroll position) whenever HTML/CSS/SVG/assets change
  - Non-developer Korean floating QA toolbar:
      * PC 1000px / PC 860px / Mobile 375px realistic scale preview
      * Slice cut-line overlay toggle ([data-cut-after] boundaries + section heights)
      * Total vertical height readout
  - Completely untouched clean DOM when requested with `?export=1` (for Playwright capture)
"""

import argparse
import json
import mimetypes
import socket
import sys
from http import HTTPStatus
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import parse_qs, urlparse

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

WATCH_EXTENSIONS = {".html", ".htm", ".css", ".js", ".svg", ".png", ".jpg", ".jpeg", ".webp", ".woff", ".woff2"}

PREVIEW_INJECTION = """
<!-- Detail Page Live Preview Toolbar (auto-omitted when ?export=1) -->
<style id="dp-preview-style">
  html {
    background: #1c1f24 !important;
  }
  body {
    margin: 0 !important;
    padding: 72px 24px 64px !important;
    min-height: 100vh;
    display: flex;
    flex-direction: column;
    align-items: center;
    background: #1c1f24 !important;
  }
  #dp-preview-bar {
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    height: 54px;
    background: #111317;
    color: #f3f4f6;
    border-bottom: 1px solid #2a2f38;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 20px;
    font-family: Pretendard, "Malgun Gothic", "Apple SD Gothic Neo", sans-serif;
    font-size: 13px;
    z-index: 999999;
    box-sizing: border-box;
    user-select: none;
  }
  #dp-preview-bar .dp-group {
    display: flex;
    align-items: center;
    gap: 8px;
  }
  #dp-preview-bar .dp-title {
    font-weight: 700;
    color: #ffffff;
    margin-right: 8px;
    letter-spacing: -0.02em;
  }
  #dp-preview-bar button {
    background: #232730;
    color: #d1d5db;
    border: 1px solid #353b47;
    border-radius: 6px;
    padding: 6px 12px;
    font-size: 12px;
    font-weight: 600;
    cursor: pointer;
    font-family: inherit;
    transition: background 0.15s, color 0.15s, border-color 0.15s;
  }
  #dp-preview-bar button:hover {
    background: #2e3440;
    color: #ffffff;
  }
  #dp-preview-bar button.active {
    background: #e87a1e;
    border-color: #e87a1e;
    color: #ffffff;
  }
  #dp-preview-bar .dp-meta {
    color: #9ca3af;
    font-size: 12px;
    font-variant-numeric: tabular-nums;
  }
  #dp-preview-bar .dp-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #22c55e;
    margin-right: 6px;
  }
  #dp-stage-outer {
    position: relative;
    box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
    background: #ffffff;
    overflow: hidden;
  }
  #dp-stage-inner {
    transform-origin: top left;
  }
  body.dp-show-cuts [data-cut-after],
  body.dp-show-cuts .dp-section {
    position: relative;
  }
  body.dp-show-cuts [data-cut-after]::after,
  body.dp-show-cuts .dp-section::after {
    content: attr(data-dp-cut-label);
    position: absolute;
    left: 0;
    right: 0;
    bottom: 0;
    border-bottom: 3px dashed #ef4444;
    background: linear-gradient(to top, rgba(239, 68, 68, 0.14), transparent);
    color: #b91c1c;
    font-family: Pretendard, "Malgun Gothic", sans-serif;
    font-size: 14px;
    font-weight: 700;
    text-align: right;
    padding: 4px 12px;
    pointer-events: none;
    z-index: 9999;
  }
</style>
<script id="dp-preview-script">
(function () {
  function initPreview() {
    var root = document.querySelector(".dp-canvas, #dp-canvas, main");
    if (!root) return;

    // Wrap canvas for clean mobile scaling
    var outer = document.createElement("div");
    outer.id = "dp-stage-outer";
    var inner = document.createElement("div");
    inner.id = "dp-stage-inner";
    root.parentNode.insertBefore(outer, root);
    inner.appendChild(root);
    outer.appendChild(inner);

    // Build Korean QA toolbar
    var bar = document.createElement("div");
    bar.id = "dp-preview-bar";
    bar.innerHTML =
      '<div class="dp-group">' +
        '<span class="dp-title">상세페이지 라이브 미리보기</span>' +
        '<button type="button" data-mode="pc1000">PC 1000px</button>' +
        '<button type="button" data-mode="pc860">PC 860px</button>' +
        '<button type="button" data-mode="mobile375">모바일 375px 축소</button>' +
        '<button type="button" id="dp-cut-toggle">슬라이스 경계 보기</button>' +
      '</div>' +
      '<div class="dp-group">' +
        '<span class="dp-meta" id="dp-height-readout">높이 계산 중...</span>' +
        '<span class="dp-meta"><span class="dp-dot"></span>자동 새로고침</span>' +
      '</div>';
    document.body.insertBefore(bar, document.body.firstChild);

    var mode = sessionStorage.getItem("dp_preview_mode") || "pc1000";
    var showCuts = sessionStorage.getItem("dp_show_cuts") === "1";

    function updateMetrics() {
      var sections = root.querySelectorAll("[data-cut-after], .dp-section");
      var idx = 1;
      sections.forEach(function (sec) {
        var h = Math.round(sec.getBoundingClientRect().height / currentScale());
        sec.setAttribute("data-dp-cut-label", "절단 경계 #" + idx + " (섹션 높이 " + h + "px)");
        idx += 1;
      });
      var rawH = Math.round(root.scrollHeight);
      var rawW = Math.round(root.offsetWidth);
      var readout = document.getElementById("dp-height-readout");
      if (readout) {
        readout.textContent = "캔버스 " + rawW + " × " + rawH.toLocaleString() + "px";
      }
      var scale = currentScale();
      outer.style.width = Math.round(rawW * scale) + "px";
      outer.style.height = Math.round(rawH * scale) + "px";
    }

    function currentScale() {
      if (mode === "mobile375") {
        var baseW = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--canvas-w")) || 1000;
        return 375 / baseW;
      }
      return 1;
    }

    function applyMode(nextMode) {
      mode = nextMode;
      sessionStorage.setItem("dp_preview_mode", mode);
      if (mode === "pc860") {
        document.documentElement.style.setProperty("--canvas-w", "860px");
        root.style.width = "860px";
      } else if (mode === "pc1000") {
        document.documentElement.style.setProperty("--canvas-w", "1000px");
        root.style.width = "1000px";
      } else {
        var baseW = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--canvas-w")) || 1000;
        root.style.width = baseW + "px";
      }
      var scale = currentScale();
      inner.style.transform = scale === 1 ? "none" : "scale(" + scale + ")";
      bar.querySelectorAll("button[data-mode]").forEach(function (btn) {
        btn.classList.toggle("active", btn.getAttribute("data-mode") === mode);
      });
      requestAnimationFrame(updateMetrics);
    }

    bar.querySelectorAll("button[data-mode]").forEach(function (btn) {
      btn.addEventListener("click", function () {
        applyMode(btn.getAttribute("data-mode"));
      });
    });

    var cutBtn = document.getElementById("dp-cut-toggle");
    function applyCuts(val) {
      showCuts = val;
      sessionStorage.setItem("dp_show_cuts", val ? "1" : "0");
      document.body.classList.toggle("dp-show-cuts", val);
      cutBtn.classList.toggle("active", val);
      requestAnimationFrame(updateMetrics);
    }
    cutBtn.addEventListener("click", function () {
      applyCuts(!showCuts);
    });

    applyMode(mode);
    applyCuts(showCuts);

    // Restore scroll position after live reload
    var savedY = sessionStorage.getItem("dp_scroll_y");
    if (savedY) {
      window.scrollTo(0, parseInt(savedY, 10) || 0);
      sessionStorage.removeItem("dp_scroll_y");
    }

    // Recalculate once images/fonts settle
    window.addEventListener("load", updateMetrics);
    if (document.fonts && document.fonts.ready) {
      document.fonts.ready.then(updateMetrics);
    }

    // Poll file mtime for live auto-reload
    var lastMtime = null;
    setInterval(function () {
      fetch("/__dp_mtime", { cache: "no-store" })
        .then(function (r) { return r.json(); })
        .then(function (data) {
          if (lastMtime !== null && data.mtime !== lastMtime) {
            sessionStorage.setItem("dp_scroll_y", String(window.scrollY));
            window.location.reload();
          }
          lastMtime = data.mtime;
        })
        .catch(function () {});
    }, 900);
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initPreview);
  } else {
    initPreview();
  }
})();
</script>
"""


def compute_project_mtime(project_dir: Path) -> float:
    """Return the latest modification timestamp across watched project files."""
    latest = 0.0
    for path in project_dir.rglob("*"):
        if not path.is_file():
            continue
        if path.suffix.lower() not in WATCH_EXTENSIONS:
            continue
        # Ignore exported image folders to avoid reload loops during export
        if any(part.startswith("export") or part == "dist" for part in path.relative_to(project_dir).parts):
            continue
        try:
            mt = path.stat().st_mtime
            if mt > latest:
                latest = mt
        except OSError:
            continue
    return latest


def pick_free_port(preferred: int) -> int:
    """Return preferred port if available on 127.0.0.1, otherwise pick an ephemeral port."""
    for port in (preferred, 0):
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            try:
                s.bind(("127.0.0.1", port))
                return int(s.getsockname()[1])
            except OSError:
                continue
    raise RuntimeError("Could not bind a local preview port on 127.0.0.1.")


def make_handler(project_dir: Path):
    class DetailPreviewHandler(SimpleHTTPRequestHandler):
        def __init__(self, *args, **kwargs):
            super().__init__(*args, directory=str(project_dir), **kwargs)

        def log_message(self, format: str, *args) -> None:
            # Keep terminal output quiet unless debugging
            pass

        def do_GET(self) -> None:
            parsed = urlparse(self.path)
            if parsed.path == "/__dp_mtime":
                payload = json.dumps({"mtime": compute_project_mtime(project_dir)}).encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(payload)))
                self.end_headers()
                self.wfile.write(payload)
                return

            qs = parse_qs(parsed.query)
            export_mode = qs.get("export", ["0"])[0] == "1"

            rel_path = parsed.path.lstrip("/") or "index.html"
            target = (project_dir / rel_path).resolve()
            if target.is_dir():
                target = (target / "index.html").resolve()

            if (
                not export_mode
                and target.is_file()
                and target.is_relative_to(project_dir.resolve())
                and target.suffix.lower() in {".html", ".htm"}
            ):
                html = target.read_text(encoding="utf-8")
                if "</body>" in html:
                    html = html.replace("</body>", f"{PREVIEW_INJECTION}\n</body>", 1)
                else:
                    html = html + PREVIEW_INJECTION
                data = html.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
                return

            super().do_GET()

        def guess_type(self, path: str) -> str:
            ctype = super().guess_type(path)
            if path.endswith(".webp"):
                return "image/webp"
            if path.endswith(".svg"):
                return "image/svg+xml"
            return ctype

    return DetailPreviewHandler


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Run a live-reloading local preview server for a pet detail page HTML project."
    )
    parser.add_argument("project_dir", help="Path to the detail page folder containing index.html")
    parser.add_argument("--port", type=int, default=4173, help="Preferred local port (default: 4173)")
    args = parser.parse_args()

    project_dir = Path(args.project_dir).resolve()
    if not (project_dir / "index.html").is_file():
        print(f"Error: index.html not found inside {project_dir}", file=sys.stderr)
        sys.exit(1)

    mimetypes.init()
    port = pick_free_port(args.port)
    server = ThreadingHTTPServer(("127.0.0.1", port), make_handler(project_dir))
    url = f"http://127.0.0.1:{port}/"
    print(f"Detail Page Live Preview running at: {url}", flush=True)
    print(f"Serving directory: {project_dir}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
