#!/usr/bin/env python3
"""Deterministically rebuild docs/ assets, demos, catalog.json, and source-manifest.json."""

from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

THREE_URL = "https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"
THREE_SHA256 = "9274bbcec8d96168626c732b5d31c775aa8cfb7eaa0599bec0c175908a2c1ce2"
CANONICAL_BASE = "https://jangtrinh.github.io/design-os-origami"

DEMO_INDEX_STYLE = """
:root{--paper:#FFFFFF;--ink:#232327;--secondary:#55555E;--surface:#F4F4F6;--border:#E0E0E4;--line:#898992}
*{box-sizing:border-box}body{margin:0;background:var(--paper);color:var(--ink);font:16px/1.5 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1120px;margin:auto;padding:24px 20px}
body.embed main{max-width:none;padding:18px 20px}
body.embed .back,body.embed h1,body.embed .intro-copy{display:none}
h1{font-size:24px;line-height:1.3;margin:12px 0 8px}p{max-width:60ch;color:var(--secondary);font-size:14px}
.back{display:inline-flex;min-height:44px;align-items:center;color:var(--ink)}.chips{display:flex;flex-wrap:wrap;margin:16px -4px 0}
body.embed .chips{margin-top:0}
.chips a{display:flex;min-height:44px;align-items:center;margin:4px;padding:8px 12px;border:1px solid var(--border);border-radius:6px;color:var(--ink);text-decoration:none;font:12px/1.5 ui-monospace,SFMono-Regular,Consolas,monospace}
.chips a[aria-current="page"]{background:var(--ink);color:var(--paper);border-color:var(--ink)}a:focus-visible{outline:2px solid var(--ink);outline-offset:3px}
iframe{display:block;width:100%;height:620px;border:0}iframe[hidden]{display:none}#selection-status{margin:12px 0 8px}
@media(hover:hover){.chips a:hover:not([aria-current]){background:var(--surface)}}
@media(max-width:640px){body.embed main{padding:14px 12px}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
""".strip()

DEMO_INDEX_SCRIPT = """
if (new URLSearchParams(location.search).get('embed') === '1') document.body.classList.add('embed');
const choices = JSON.parse(document.getElementById('blank-choices').textContent);
const frame = document.getElementById('blank-viewer'), status = document.getElementById('selection-status');
const links = [...document.querySelectorAll('[data-model]')];
function choose(slug, updateURL) {
  const entry = choices.find(row => row.slug === slug);
  for (const link of links) {
    if (entry && link.dataset.model === slug) link.setAttribute('aria-current','page');
    else link.removeAttribute('aria-current');
  }
  if (!entry) {
    frame.hidden = true; frame.removeAttribute('src'); frame.setAttribute('aria-busy','false');
    status.textContent = 'Unknown blank. Choose a model above.'; return;
  }
  frame.hidden = false; frame.setAttribute('aria-busy','true');
  frame.style.height = '540px';
  frame.title = entry.label + ': actual 2D dieline and fold preview';
  frame.src = entry.file + '?embed=1';
  status.textContent = entry.label + (entry.available ? ' · 3D preview available' : ' · 2D available; 3D preview unavailable');
  if (updateURL) history.pushState(null,'',entry.deep_link);
}
for (const link of links) link.addEventListener('click', event => {
  if (event.button !== 0 || event.ctrlKey || event.metaKey || event.shiftKey || event.altKey) return;
  event.preventDefault(); choose(link.dataset.model,true);
});
frame.addEventListener('load', () => frame.setAttribute('aria-busy','false'));
addEventListener('message',event => {
  if (event.source !== frame.contentWindow || event.data?.type !== 'origami-viewer-height') return;
  const height = event.data.height;
  if (Number.isFinite(height) && height >= 200 && height <= 5000) frame.style.height = Math.ceil(height) + 'px';
});
const selected = () => new URLSearchParams(location.search).get('model') || choices[0].slug;
addEventListener('popstate',()=>choose(selected(),false));
choose(selected(),false);
if (window.parent !== window) {
  const mainEl = document.querySelector('main');
  const notify = () => {
    const rectHeight = mainEl ? Math.ceil(mainEl.getBoundingClientRect().height) : document.body.scrollHeight;
    parent.postMessage({type:'origami-catalog-height',height:Math.max(200, rectHeight)}, '*');
  };
  new ResizeObserver(notify).observe(document.body); addEventListener('load',notify);
}
""".strip()

NODE_CAPTURE_SCRIPT = r"""
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { pathToFileURL } = require('url');

const payload = JSON.parse(fs.readFileSync(0, 'utf8'));
const cache = path.resolve(payload.browser_cache);
const threePath = path.join(cache, 'three-r128.min.js');
const three = fs.readFileSync(threePath);
const sha = crypto.createHash('sha256').update(three).digest('hex');
if (sha !== payload.three_sha256) {
  throw new Error(`Three.js checksum mismatch: ${sha}`);
}
const { chromium } = require(path.join(cache, 'node_modules/playwright'));
const configPath = path.join(cache, 'browser.json');
let executable = null;
const suffix = chromium.executablePath().match(/[\\/](chromium-\d+[\\/].*)$/);
if (suffix) executable = path.join(cache, 'browsers', suffix[1]);
if (fs.existsSync(configPath)) {
  const cfg = JSON.parse(fs.readFileSync(configPath, 'utf8'));
  if (typeof cfg.executable_path === 'string' && path.isAbsolute(cfg.executable_path)) {
    executable = cfg.executable_path;
  }
}
if (!executable || !fs.existsSync(executable)) {
  throw new Error('Cached Chromium executable unavailable');
}

(async () => {
  const browser = await chromium.launch({
    headless: true,
    executablePath: executable,
    args: ['--disable-background-networking', '--disable-component-update', '--disable-sync'],
  });
  try {
    const page = await browser.newPage({
      viewport: { width: 1440, height: 1100 },
      deviceScaleFactor: 2,
      reducedMotion: 'reduce',
      serviceWorkers: 'block',
    });
    const viewerUrl = pathToFileURL(payload.viewer).href;
    await page.route('**/*', async route => {
      const url = route.request().url();
      if (url === payload.three_url) {
        await route.fulfill({ body: three, contentType: 'application/javascript' });
      } else if (url === viewerUrl || url.startsWith('data:')) {
        await route.continue();
      } else {
        await route.abort('blockedbyclient');
      }
    });
    await page.goto(viewerUrl, { waitUntil: 'networkidle' });
    await page.waitForFunction(() => document.querySelector('#three-viewport')?.getAttribute('aria-busy') === 'false');
    const slider = page.locator('#fold-slider');
    for (const item of payload.targets) {
      await slider.focus();
      await slider.press('Home');
      for (let i = 0; i < item.progress; i++) await slider.press('ArrowRight');
      await page.evaluate(() => new Promise(resolve => requestAnimationFrame(() => requestAnimationFrame(resolve))));
      const dataUrl = await page.locator('#three-viewport canvas').evaluate(canvas => {
        const gl = canvas.getContext('webgl2') || canvas.getContext('webgl');
        if (!gl || !canvas.width || !canvas.height) throw new Error('WebGL canvas missing');
        const pixels = new Uint8Array(canvas.width * canvas.height * 4);
        gl.readPixels(0, 0, canvas.width, canvas.height, gl.RGBA, gl.UNSIGNED_BYTE, pixels);
        let distinct = false;
        for (let i = 4; i < pixels.length; i += 4) {
          if (pixels[i] !== pixels[0] || pixels[i + 1] !== pixels[1] || pixels[i + 2] !== pixels[2]) {
            distinct = true;
            break;
          }
        }
        if (!distinct) throw new Error('WebGL canvas is blank');
        return canvas.toDataURL('image/png');
      });
      const b64 = dataUrl.split(',')[1];
      fs.writeFileSync(item.path, Buffer.from(b64, 'base64'));
    }
  } finally {
    await browser.close();
  }
})();
""".strip()


def _product_default_parameters(packaging_mod, products) -> dict[str, dict[str, float]]:
    params_by_product: dict[str, dict[str, float]] = {}
    for slug, _, fn_name in products:
        fn = getattr(packaging_mod, fn_name)
        defaults: dict[str, float] = {}
        for key, param in inspect.signature(fn).parameters.items():
            if key in {"width", "depth", "height", "wall_height", "radius", "thickness"}:
                out_key = "height" if key == "wall_height" else key
                defaults[out_key] = float(param.default)
        params_by_product[slug] = defaults
    return params_by_product


def _generate_models_and_catalog(repo_root: Path, docs_dir: Path) -> tuple[list[dict], list]:
    from origami_cad import packaging
    from origami_cad.dieline_export import export_svg
    from origami_cad.preview_model import build_preview_model
    from origami_cad.printer_profile_export import (
        DEFAULT_SPOTS,
        export_printer_dxf,
        export_printer_pdf,
    )
    from origami_cad.product_registry import PRODUCTS, catalog_blanks

    models_dir = docs_dir / "assets" / "models"
    models_dir.mkdir(parents=True, exist_ok=True)

    entries = catalog_blanks()
    params_by_product = _product_default_parameters(packaging, PRODUCTS)
    expected_files: set[str] = set()
    catalog_rows: list[dict] = []

    for entry in entries:
        slug = entry["slug"]
        cp = entry["cp"]
        model = build_preview_model(cp)
        x0, y0, x1, y1 = cp.bounding_box()

        svg_name = f"{slug}.svg"
        pdf_name = f"{slug}.pdf"
        dxf_name = f"{slug}.dxf"
        json_name = f"{slug}.json"
        expected_files.update({svg_name, pdf_name, dxf_name, json_name})

        export_svg(cp, str(models_dir / svg_name))
        export_printer_pdf(cp, models_dir / pdf_name, bleed_mm=3.0, spot_names=DEFAULT_SPOTS)
        export_printer_dxf(cp, models_dir / dxf_name, bleed_mm=3.0, spot_names=DEFAULT_SPOTS)
        (models_dir / json_name).write_text(
            json.dumps(model, indent=2, ensure_ascii=True, allow_nan=False) + "\n",
            encoding="utf-8",
        )

        row = {
            "slug": slug,
            "label": entry["label"],
            "product": entry["product"],
            "part": entry["part"],
            "source_name": cp.name,
            "blank_mm": [x1 - x0, y1 - y0],
            "caliper_mm": cp.thickness_mm,
            "substrate": getattr(cp, "substrate", "folding-boxboard-fbb"),
            "preview_available": model["available"],
            "fold_mode": model.get("fold_mode", "unavailable"),
            "locked_hinges": model.get("locked_hinges", 0),
            "continuity": model.get("continuity"),
            "dense_continuity": None,
            "files": {
                "svg": f"assets/models/{svg_name}",
                "pdf": f"assets/models/{pdf_name}",
                "dxf": f"assets/models/{dxf_name}",
            },
            "demo": f"demo/index.html?model={slug}",
            "inputs": {
                "schema_version": 1,
                "type": entry["product"],
                "parameters": params_by_product[entry["product"]],
                "profiles": ["presentation", "printer"],
                "preview_requirement": "allow-unavailable",
                "printer": {
                    "bleed_mm": 3.0,
                    "spots": dict(DEFAULT_SPOTS),
                },
            },
        }
        catalog_rows.append(row)

    for existing in sorted(models_dir.iterdir()):
        if existing.is_file() and existing.name not in expected_files:
            existing.unlink()

    (docs_dir / "assets" / "catalog.json").write_text(
        json.dumps(catalog_rows, indent=2, ensure_ascii=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return catalog_rows, entries


def _generate_demos(docs_dir: Path, entries: list) -> None:
    import html as html_lib
    from origami_cad.preview_model import build_preview_model
    from origami_cad.viewer_html import _script_json, generate_viewer_html
    from origami_cad.viewer_navigation import with_navigation

    demo_dir = docs_dir / "demo"
    demo_dir.mkdir(parents=True, exist_ok=True)
    favicon_tags = (
        '<link rel="icon" href="../favicon.ico" sizes="48x48">\n'
        '<link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png">\n'
        '<link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png">\n'
        '<link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">'
    )

    choices: list[dict] = []
    expected_html: set[str] = {"index.html"}

    for entry in entries:
        slug = entry["slug"]
        filename = f"{slug}.html"
        expected_html.add(filename)
        target = demo_dir / filename
        model = build_preview_model(entry["cp"])
        page = with_navigation(generate_viewer_html(entry["cp"], str(target)))
        page = page.replace(
            "<head>",
            f'<head><link rel="canonical" href="{CANONICAL_BASE}/demo/{slug}.html">',
            1,
        )
        page = page.replace(
            "</style>",
            "body.embed .back-link { display: none; }\n</style>",
            1,
        )
        target.write_text(page, encoding="utf-8")
        choices.append(
            {
                "slug": slug,
                "label": entry["label"],
                "file": filename,
                "available": model["available"],
                "deep_link": f"index.html?model={slug}",
            }
        )

    for existing in sorted(demo_dir.iterdir()):
        if existing.is_file() and existing.suffix == ".html" and existing.name not in expected_html:
            existing.unlink()

    links = "".join(
        f'<a href="{row["file"]}" data-model="{row["slug"]}">{html_lib.escape(row["label"])}</a>'
        for row in choices
    )
    available_count = sum(1 for row in choices if row["available"])
    index_html = (
        '<!DOCTYPE html>\n'
        '<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">\n'
        f'<link rel="canonical" href="{CANONICAL_BASE}/demo/index.html">\n'
        f'<title>Choose a blank · DESIGN:OS Origami fold preview</title><style>{DEMO_INDEX_STYLE}</style>\n'
        f'{favicon_tags}\n'
        '</head>\n'
        '<body><main><a class="back" href="../index.html">Back to DESIGN:OS Origami</a>\n'
        f'<h1>Choose a blank.</h1><p class="intro-copy">{len(choices)} blanks · {available_count} with 3D. '
        'Each drawing and preview uses its actual source geometry.</p>\n'
        f'<nav class="chips" aria-label="Choose a blank">{links}</nav>\n'
        '<p id="selection-status" role="status" aria-live="polite">Select a blank to inspect.</p>\n'
        f'<iframe id="blank-viewer" src="{choices[0]["file"]}" title="Actual 2D dieline and fold preview" aria-busy="true"></iframe>\n'
        '<noscript><p>Use the model links to open each standalone 2D drawing. 3D requires JavaScript and WebGL.</p></noscript>\n'
        f'</main><script id="blank-choices" type="application/json">{_script_json(choices)}</script>'
        f'<script>{DEMO_INDEX_SCRIPT}</script></body></html>\n'
    )
    (demo_dir / "index.html").write_text(index_html, encoding="utf-8")


def _generate_source_manifest(repo_root: Path, docs_dir: Path) -> dict[str, str]:
    manifest = {
        path.relative_to(repo_root).as_posix(): hashlib.sha256(path.read_bytes()).hexdigest()
        for path in sorted((repo_root / "src" / "origami_cad").glob("*.py"))
    }
    (docs_dir / "assets" / "source-manifest.json").write_text(
        json.dumps(manifest, indent=2, ensure_ascii=True, allow_nan=False) + "\n",
        encoding="utf-8",
    )
    return manifest


def _render_printer_png(docs_dir: Path) -> None:
    pdf_path = docs_dir / "assets" / "models" / "tuck-box.pdf"
    out_prefix = docs_dir / "assets" / "tuck-printer"
    pdftoppm = shutil.which("pdftoppm")
    if pdftoppm:
        subprocess.run(
            [pdftoppm, "-png", "-singlefile", "-scale-to", "1500", str(pdf_path), str(out_prefix)],
            check=True,
        )
        return
    magick = shutil.which("magick")
    if magick:
        subprocess.run(
            [magick, "-density", "180", str(pdf_path), "-alpha", "remove", str(out_prefix.with_suffix(".png"))],
            check=True,
        )
        return
    sips = shutil.which("sips")
    if sips:
        subprocess.run(
            [sips, "-s", "format", "png", str(pdf_path), "--out", str(out_prefix.with_suffix(".png"))],
            check=True,
        )
        return
    raise RuntimeError("No PDF rasterizer found on PATH (expected pdftoppm, magick, or sips)")


def _capture_fold_pngs(docs_dir: Path, browser_cache: Path) -> None:
    node = shutil.which("node")
    if not node:
        raise RuntimeError("node is required to capture WebGL fold PNGs")
    cache = browser_cache.resolve()
    targets = [
        {"progress": p, "path": str(docs_dir / "assets" / f"tuck-fold-{p}.png")}
        for p in (0, 25, 50, 75, 100)
    ]
    payload = {
        "browser_cache": str(cache),
        "three_url": THREE_URL,
        "three_sha256": THREE_SHA256,
        "viewer": str((docs_dir / "demo" / "tuck-box.html").resolve()),
        "targets": targets,
    }
    subprocess.run(
        [node, "-e", NODE_CAPTURE_SCRIPT],
        input=json.dumps(payload),
        text=True,
        check=True,
    )


def build_docs_assets(repo_root: Path, browser_cache: Path | None = None, skip_pngs: bool = False) -> None:
    repo_root = repo_root.resolve()
    src_path = str(repo_root / "src")
    if src_path not in sys.path:
        sys.path.insert(0, src_path)

    docs_dir = repo_root / "docs"
    catalog_rows, entries = _generate_models_and_catalog(repo_root, docs_dir)
    _generate_demos(docs_dir, entries)
    manifest = _generate_source_manifest(repo_root, docs_dir)

    if not skip_pngs:
        _render_printer_png(docs_dir)
        if browser_cache is not None:
            _capture_fold_pngs(docs_dir, browser_cache)

    print(
        f"Built docs assets: {len(catalog_rows)} catalog blanks "
        f"({sum(1 for r in catalog_rows if r['preview_available'])} with 3D), "
        f"{len(manifest)} source modules."
    )


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parents[1],
        help="Repository root directory",
    )
    parser.add_argument(
        "--browser-cache",
        type=Path,
        default=None,
        help="Offline Playwright + Three r128 cache directory for capturing fold PNGs",
    )
    parser.add_argument(
        "--skip-pngs",
        action="store_true",
        help="Skip regenerating tuck-fold-*.png and tuck-printer.png",
    )
    args = parser.parse_args(argv)
    build_docs_assets(args.repo_root, browser_cache=args.browser_cache, skip_pngs=args.skip_pngs)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
