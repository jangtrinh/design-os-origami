"""Self-contained light viewer of actual dielines and their rigid hinge tree."""
import html
import json
import math
from pathlib import Path

from origami_cad.geometry import OrigamiCreasePattern
from origami_cad.preview_model import build_preview_model
from origami_cad.viewer_camera_script import VIEWER_CAMERA_SCRIPT
from origami_cad.viewer_controls import VIEWER_CONTROLS
from origami_cad.viewer_scene import VIEWER_SCENE
from origami_cad.viewer_style import VIEWER_STYLE


def _in_poly(x, y, ring):
    inside = False
    for (x1, y1), (x2, y2) in zip(ring, ring[1:] + ring[:1]):
        if (y1 > y) != (y2 > y):
            xcross = (x2 - x1) * (y - y1) / (y2 - y1) + x1
            if x < xcross:
                inside = not inside
    return inside


def _glue_hatch_polygons(cp, faces):
    glues = [c for c in cp.creases if c.crease_type.value == 'GLUE']
    if not glues:
        return []
    hatched_faces, strips = set(), []
    for g in glues:
        mx, my = (g.p1.x + g.p2.x) / 2, (g.p1.y + g.p2.y) / 2
        host = next((f for f in faces if _in_poly(mx, my, f['vertices'])), None)
        if host is not None:
            hatched_faces.add(host['id'])
        else:
            dx, dy = g.p2.x - g.p1.x, g.p2.y - g.p1.y
            length = math.hypot(dx, dy)
            if length > 1e-6:
                nx, ny = -dy / length * 3.0, dx / length * 3.0
                strips.append([(g.p1.x - nx, g.p1.y - ny), (g.p2.x - nx, g.p2.y - ny),
                               (g.p2.x + nx, g.p2.y + ny), (g.p1.x + nx, g.p1.y + ny)])
    polys = [f['vertices'] for f in faces if f['id'] in hatched_faces] + strips
    return ['<polygon class="glue-hatch-shape" fill="url(#glue-hatch)" '
            f'points="{" ".join(f"{p[0]:.17g},{p[1]:.17g}" for p in ring)}"/>' for ring in polys]


def _dieline(cp, model):
    """Presentation only: preserve original source coordinates and CAD layers."""
    x0, y0, x1, y1 = cp.bounding_box()
    margin = max(x1 - x0, y1 - y0, 1) * 0.05
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" role="img" aria-label="2D dieline" '
        f'viewBox="{x0 - margin:.17g} {y0 - margin:.17g} {x1 - x0 + 2 * margin:.17g} {y1 - y0 + 2 * margin:.17g}">',
        '<defs><pattern id="glue-hatch" width="6" height="6" patternUnits="userSpaceOnUse" '
        'patternTransform="rotate(45)"><path d="M 0 0 V 6" stroke="#FF00FF" stroke-width="1" '
        'stroke-opacity="0.4" vector-effect="non-scaling-stroke"/></pattern></defs>',
    ]
    faces = model.get('faces', [])
    parts.extend(_glue_hatch_polygons(cp, faces))
    if faces:
        parts.append('<g class="dieline-faces">')
        for face in faces:
            pts = ' '.join(f'{p[0]:.17g},{p[1]:.17g}' for p in face['vertices'])
            parts.append(f'<polygon class="dieline-face" data-face-idx="{face["id"]}" points="{pts}"/>')
        parts.append('</g>')
    colors = {'CUT': '#FF0000', 'CREASE': '#00FF00', 'MOUNTAIN': '#00FF00',
              'VALLEY': '#00FF00', 'PERFORATE': '#0000FF', 'GLUE': '#FF00FF'}
    dashes = {'CUT': '', 'MOUNTAIN': ' stroke-dasharray="7 3"', 'VALLEY': ' stroke-dasharray="5 2 1.5 2"',
              'CREASE': ' stroke-dasharray="4 3"', 'PERFORATE': ' stroke-dasharray="2 2"', 'GLUE': ' stroke-dasharray="2 2"'}
    backing = {'MOUNTAIN': '#B91C1C', 'VALLEY': '#1E40AF', 'CREASE': '#55555E'}
    for crease in cp.creases:
        kind = crease.crease_type.value
        dash = dashes[kind]
        if kind in backing:
            parts.append(f'<line x1="{crease.p1.x:.17g}" y1="{crease.p1.y:.17g}" '
                         f'x2="{crease.p2.x:.17g}" y2="{crease.p2.y:.17g}" '
                         f'stroke="{backing[kind]}" stroke-width="2.4" data-presentation="contrast" '
                         f'data-fold-ref="{kind.lower()}" aria-hidden="true" vector-effect="non-scaling-stroke"{dash}/>')
        parts.append(f'<line x1="{crease.p1.x:.17g}" y1="{crease.p1.y:.17g}" '
                     f'x2="{crease.p2.x:.17g}" y2="{crease.p2.y:.17g}" '
                     f'stroke="{colors[kind]}" data-fold="{kind.lower()}" '
                     f'vector-effect="non-scaling-stroke"{dash}/>')
    return '\n'.join(parts + ['</svg>'])


def _script_json(value):
    """JSON raw text cannot terminate its script element or inject HTML."""
    encoded = json.dumps(value, ensure_ascii=True, allow_nan=False)
    for char, replacement in (('<', '\\u003c'), ('>', '\\u003e'), ('&', '\\u0026')):
        encoded = encoded.replace(char, replacement)
    return encoded


def generate_viewer_html(cp: OrigamiCreasePattern, output_path: str) -> str:
    """Write and return HTML; geometry and signed angles come only from the CP."""
    model = build_preview_model(cp)
    name = html.escape(cp.name, quote=True)
    title_name = html.escape(cp.name if len(cp.name) <= 80 else cp.name[:77] + '…', quote=True)
    x0, y0, x1, y1 = cp.bounding_box()
    dimensions = f'Blank {x1 - x0:g} × {y1 - y0:g} mm · Caliper {cp.thickness_mm:g} mm'
    status = html.escape(model['status'] or 'Loading 3D fold preview…')
    coordinated = model.get('coordination', {}).get('candidate') == 'locked-seams'
    locked_count = model.get('locked_hinges')
    if not isinstance(locked_count, int):
        locked_count = len((model.get('coordination') or {}).get('endpoint', {}).get('locked') or [])
    lock_pill = (f'<span class="pill pill-lock">Partial-lock preview · {locked_count} seams locked</span>'
                 if model.get('available') and locked_count > 0 else '')
    note = ('<p class="dimensions">Coordinated preview: rigidly joined diagonal faces stay flat. Automatic locking, collisions and physical fit are not verified.</p>' if coordinated else '')
    badges = f'<div class="badge-row">{lock_pill}</div>' if lock_pill else ''
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title_name} · Fold preview</title>
  <style>{VIEWER_STYLE}</style>
</head>
<body>
<script>if(new URLSearchParams(location.search).get('embed')==='1')document.body.classList.add('embed');</script>
<main>
  <header><h1>{name}</h1><p class="dimensions">{dimensions}</p>{badges}{note}</header>
  <div class="panes">
    <section class="pane" aria-labelledby="dieline-title">
      <div class="pane-head"><h2 id="dieline-title">2D dieline</h2>
        <button id="rip-toggle" type="button" aria-pressed="false" aria-label="View pure RIP RGB strokes without presentation contrast overlays">Raw RIP RGB</button>
      </div>
      <div class="cad-canvas">{_dieline(cp, model)}</div>
      <div class="dieline-legend" aria-hidden="true">
        <span><i class="swatch" style="border-color:#FF0000"></i>Cut</span>
        <span><i class="swatch" style="border-color:#C81E1E;border-top-style:dashed"></i>Mountain</span>
        <span><i class="swatch" style="border-color:#1E40AF;border-top-style:dotted"></i>Valley</span>
        <span><i class="swatch" style="border-color:#55555E;border-top-style:dashed"></i>Crease</span>
        <span><i class="swatch swatch-glue"></i>Glue</span>
      </div>
    </section>
    <section class="pane" aria-labelledby="fold-title">
      <div class="pane-head"><h2 id="fold-title">3D fold preview</h2>
        <div class="mode-switch" role="group" aria-label="Render mode">
          <button type="button" data-mode="cad" aria-pressed="true" disabled>CAD</button>
          <button type="button" data-mode="studio" aria-pressed="false" disabled>Studio Material</button>
        </div>
      </div>
      <div id="studio-bar" class="studio-bar" hidden>
        <div class="field"><span>Stock</span><div id="stock-preset" class="stock-group" role="group" aria-label="Stock material preset">
          <button type="button" data-stock="fbb" aria-pressed="true">FBB 300g</button>
          <button type="button" data-stock="kraft" aria-pressed="false">Kraft</button>
          <button type="button" data-stock="spot-uv" aria-pressed="false">Spot-UV</button>
          <button type="button" data-stock="greyboard" aria-pressed="false">Greyboard</button>
        </div></div>
        <label class="file-btn"><span>Artwork UV</span><input id="artwork-input" type="file" accept="image/*"></label>
        <button id="clear-art-btn" type="button" hidden>Clear art</button>
        <span id="studio-badge" class="studio-note">STUDIO VISUALIZATION · PHYSICAL_FOLD_FIT: NOT VERIFIED</span>
      </div>
      <div class="viewport-wrap">
        <div id="three-viewport" role="group" aria-label="3D fold preview" aria-busy="true"></div>
        <nav class="cam-hud" aria-label="Camera views">
          <button type="button" data-view="iso" disabled>Iso</button>
          <button type="button" data-view="top" disabled>Top</button>
          <button type="button" data-view="front" disabled>Front</button>
          <button type="button" data-view="reset" disabled>Reset</button>
        </nav>
      </div>
    </section>
  </div>
  <div class="controls" aria-label="Fold controls">
    <span id="fold-label">Fold</span>
    <div id="fold-slider" role="slider" tabindex="-1" aria-labelledby="fold-label"
      aria-valuemin="0" aria-valuemax="100" aria-valuenow="0" aria-valuetext="0 percent"
      aria-disabled="true"><span class="slider-track"><span class="slider-fill"></span>
      <span class="slider-thumb"></span></span></div>
    <output id="fold-percent" aria-hidden="true">0%</output>
    <button id="play-btn" type="button" disabled>Play</button>
    <button id="reset-btn" type="button" disabled>Reset</button>
  </div>
  <p id="fold-status" role="status" aria-live="polite">{status}</p>
  <noscript><p>3D fold preview needs JavaScript. The 2D dieline remains available.</p></noscript>
</main>
<script id="fold-model" type="application/json">{_script_json(model)}</script>
<script src="https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js"></script>
<script>{VIEWER_CAMERA_SCRIPT}\n{VIEWER_SCENE}\n{VIEWER_CONTROLS}</script>
</body>
</html>'''
    target = Path(output_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(page, encoding='utf-8')
    return page
