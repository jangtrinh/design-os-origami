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
body.embed .top-links,body.embed .back,body.embed h1,body.embed .intro-copy{display:none}
h1{font-size:24px;line-height:1.3;margin:12px 0 8px}p{max-width:60ch;color:var(--secondary);font-size:14px}
.top-links{display:flex;flex-wrap:wrap;gap:8px 20px;align-items:center}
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

SPECIMEN_VIEWER_EXTRA_STYLE = """
.top-bar{display:flex;flex-wrap:wrap;gap:4px 18px;align-items:center;margin-bottom:6px}
body.embed .top-bar,body.embed .back-link{display:none}
.pane-actions{display:inline-flex;gap:6px;flex-wrap:wrap}
.geometry-note{margin:8px 0 0;max-width:72ch;color:var(--secondary);font-size:13px}
.cli-export-hint{margin:10px 0 0;padding:8px 10px;border:1px solid var(--border);border-radius:8px;background:var(--surface);display:flex;flex-wrap:wrap;align-items:center;gap:8px;font:12px/1.45 ui-monospace,SFMono-Regular,Consolas,monospace;color:var(--secondary)}
.cli-export-hint code{flex:1 1 240px;min-width:0;color:var(--ink);overflow-wrap:anywhere;user-select:all}
.cli-export-hint button{background:var(--paper);flex-shrink:0}
""".strip()

SPECIMEN_VIEWER_CONTROLLER = r"""
(() => {
  const params = new URLSearchParams(location.search);
  if (params.get('embed') === '1') document.body.classList.add('embed');
  const rawSlug = (params.get('slug') || 'euro-style-shopping-bag').trim();

  const mainEl = document.querySelector('main');
  const notifyHeight = () => {
    if (window.parent === window) return;
    const h = mainEl ? Math.ceil(mainEl.getBoundingClientRect().height) : document.documentElement.scrollHeight;
    parent.postMessage({type: 'origami-specimen-height', height: Math.max(240, h)}, '*');
  };
  if (window.parent !== window) {
    if (mainEl) new ResizeObserver(notifyHeight).observe(mainEl);
    addEventListener('load', notifyHeight);
  }

  const titleEl = document.getElementById('spec-title');
  const dimsEl = document.getElementById('spec-dims');
  const badgesEl = document.getElementById('spec-badges');
  const noteEl = document.getElementById('spec-note');
  const cliCmdEl = document.getElementById('spec-cli-cmd');
  const copyCliBtn = document.getElementById('copy-cli-btn');
  const cadCanvas = document.querySelector('.cad-canvas');
  const viewport = document.getElementById('three-viewport');
  const slider = document.getElementById('fold-slider');
  const percent = document.getElementById('fold-percent');
  const play = document.getElementById('play-btn');
  const reset = document.getElementById('reset-btn');
  const status = document.getElementById('fold-status');
  const ripToggle = document.getElementById('rip-toggle');
  const downloadBtn = document.getElementById('download-svg-btn');
  const modeBtns = Array.from(document.querySelectorAll('[data-mode]'));
  const studioBar = document.getElementById('studio-bar');
  const stockSelect = document.getElementById('stock-preset');
  const artInput = document.getElementById('artwork-input');
  const clearArtBtn = document.getElementById('clear-art-btn');
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');

  let scene = null, value = 0, playing = false, frame = null, previous = null, failed = false;
  let facePolys = [];

  function pause() {
    playing = false; previous = null;
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null;
    play.textContent = 'Play';
    play.setAttribute('aria-pressed', 'false');
  }

  function fail(message) {
    failed = true;
    if (scene) scene.stop();
    pause();
    slider.setAttribute('aria-disabled', 'true');
    slider.tabIndex = -1;
    play.disabled = true;
    reset.disabled = true;
    document.querySelectorAll('[data-view],[data-mode]').forEach(btn => { btn.disabled = true; });
    if (stockSelect) stockSelect.disabled = true;
    if (artInput) artInput.disabled = true;
    if (clearArtBtn) clearArtBtn.disabled = true;
    const canvas = viewport.querySelector('canvas');
    if (canvas) { canvas.tabIndex = -1; canvas.style.pointerEvents = 'none'; }
    viewport.setAttribute('aria-busy', 'false');
    status.setAttribute('aria-live', 'assertive');
    status.textContent = message;
    notifyHeight();
  }

  function sync2DFace(activeIdx) {
    for (const poly of facePolys) {
      poly.classList.toggle('is-active', activeIdx !== null && Number(poly.dataset.faceIdx) === activeIdx);
    }
  }

  function setValue(next) {
    if (slider.getAttribute('aria-disabled') === 'true' || !scene) return;
    value = Math.max(0, Math.min(100, next));
    slider.style.setProperty('--progress', `${value}%`);
    slider.setAttribute('aria-valuenow', String(Math.round(value)));
    slider.setAttribute('aria-valuetext', `${Math.round(value)} percent`);
    percent.textContent = `${Math.round(value)}%`;
    try { scene.setFold(value / 100); }
    catch (_err) { fail('3D fold preview failed. Reload to retry; the 2D dieline remains available.'); }
  }

  function mapPreset(substrate) {
    const sub = String(substrate || '').toLowerCase();
    if (sub.includes('kraft')) return 'kraft';
    if (sub.includes('spot-uv')) return 'spot-uv';
    if (sub.includes('greyboard')) return 'greyboard';
    return 'fbb';
  }

  function addPill(text, cls) {
    const span = document.createElement('span');
    span.className = cls ? `pill ${cls}` : 'pill';
    span.textContent = text;
    badgesEl.appendChild(span);
  }

  function mountSvg(svgText) {
    const doc = new DOMParser().parseFromString(svgText, 'image/svg+xml');
    if (!doc.documentElement || doc.documentElement.nodeName.toLowerCase() !== 'svg') {
      return null;
    }
    const svgNode = document.importNode(doc.documentElement, true);
    cadCanvas.replaceChildren(svgNode);
    return svgNode;
  }

  async function boot() {
    if (!/^[a-z0-9-]+$/i.test(rawSlug)) {
      titleEl.textContent = 'Specimen not found';
      fail('Invalid specimen identifier. Return to the 102-Specimen Gallery to choose a model.');
      return;
    }
    let payload;
    try {
      const resp = await fetch(`../assets/specimens/${encodeURIComponent(rawSlug)}.json`);
      if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
      payload = await resp.json();
    } catch (_err) {
      titleEl.textContent = 'Specimen unavailable';
      fail('Specimen data could not be loaded. Return to the 102-Specimen Gallery to choose a model.');
      return;
    }

    const meta = payload.meta || {};
    const model = payload.model || {};
    const label = String(meta.label || rawSlug);
    document.title = (label.length <= 80 ? label : label.slice(0, 77) + '…') + ' · Fold preview';
    titleEl.textContent = label;
    dimsEl.textContent = `Blank ${meta.width_mm} × ${meta.height_mm} mm · Caliper ${meta.thickness_mm} mm · ${meta.face_count} faces · ${meta.hinge_count} hinges`;
    const cliCommand = `PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen --slug ${rawSlug} --profile printer --output-dir ./output`;
    if (cliCmdEl) cliCmdEl.textContent = cliCommand;
    if (copyCliBtn) {
      copyCliBtn.disabled = false;
      copyCliBtn.addEventListener('click', async () => {
        try {
          if (navigator.clipboard && navigator.clipboard.writeText) {
            await navigator.clipboard.writeText(cliCommand);
          } else if (cliCmdEl) {
            const range = document.createRange();
            range.selectNodeContents(cliCmdEl);
            const sel = window.getSelection();
            if (sel) { sel.removeAllRanges(); sel.addRange(range); }
          }
          copyCliBtn.textContent = 'Copied';
          setTimeout(() => { copyCliBtn.textContent = 'Copy CLI'; }, 1500);
        } catch (_err) {
          copyCliBtn.textContent = 'Select cmd';
        }
      });
    }

    badgesEl.replaceChildren();
    if (meta.series) addPill(meta.series, '');
    if (meta.family_label) addPill(meta.family_label, '');
    if (meta.substrate) addPill(meta.substrate, '');
    if (Number(meta.locked_hinges) > 0) {
      addPill(`Partial-lock preview · ${meta.locked_hinges} seams locked`, 'pill-lock');
    }

    if (meta.geometry_note) {
      noteEl.textContent = meta.geometry_note;
      noteEl.hidden = false;
    } else {
      noteEl.hidden = true;
    }

    const svgEl = mountSvg(payload.svg || '');
    if (ripToggle && svgEl) {
      ripToggle.disabled = false;
      ripToggle.addEventListener('click', () => {
        const active = svgEl.classList.toggle('raw-rgb');
        ripToggle.setAttribute('aria-pressed', active ? 'true' : 'false');
      });
    }
    if (downloadBtn && payload.svg) {
      downloadBtn.disabled = false;
      downloadBtn.addEventListener('click', () => {
        const blob = new Blob([payload.svg], {type: 'image/svg+xml;charset=utf-8'});
        const url = URL.createObjectURL(blob);
        const link = document.createElement('a');
        link.href = url;
        link.download = `${rawSlug}.svg`;
        document.body.appendChild(link);
        link.click();
        link.remove();
        setTimeout(() => URL.revokeObjectURL(url), 1000);
      });
    }

    facePolys = Array.from(cadCanvas.querySelectorAll('.dieline-face[data-face-idx]'));
    for (const poly of facePolys) {
      poly.addEventListener('pointerenter', () => {
        const idx = Number(poly.dataset.faceIdx);
        sync2DFace(idx);
        if (scene && !failed) scene.highlightFace(idx);
      });
      poly.addEventListener('pointerleave', () => {
        sync2DFace(null);
        if (scene && !failed) scene.highlightFace(null);
      });
    }

    if (!model.available) {
      fail(model.status || '3D fold preview not available for this specimen.');
      return;
    }
    if (typeof THREE === 'undefined') {
      fail('3D library could not load. Check your connection and reload; the 2D dieline remains available.');
      return;
    }

    const preset = mapPreset(meta.substrate);
    if (stockSelect) stockSelect.value = preset;

    try {
      scene = createFoldScene(model, viewport, Number(meta.thickness_mm) || 0.5, sync2DFace);
      scene.setPreset(preset);
    } catch (_err) {
      viewport.replaceChildren();
      fail('WebGL fold preview unavailable. Enable WebGL and reload; the 2D dieline remains available.');
      return;
    }

    slider.setAttribute('aria-disabled', 'false');
    slider.tabIndex = 0;
    reset.disabled = false;
    viewport.setAttribute('aria-busy', 'false');
    for (const btn of modeBtns) btn.disabled = false;

    function applyMode(mode) {
      const isStudio = mode === 'studio';
      for (const btn of modeBtns) btn.setAttribute('aria-pressed', String(btn.dataset.mode === mode));
      if (studioBar) studioBar.hidden = !isStudio;
      scene.setMode(mode);
      notifyHeight();
    }
    for (const btn of modeBtns) btn.addEventListener('click', () => applyMode(btn.dataset.mode));
    if (stockSelect) stockSelect.addEventListener('change', () => scene.setPreset(stockSelect.value));
    if (artInput) {
      artInput.addEventListener('change', () => {
        const file = artInput.files && artInput.files[0];
        if (!file) return;
        const reader = new FileReader();
        reader.onload = () => {
          const img = new Image();
          img.onload = () => {
            scene.setArtwork(img);
            applyMode('studio');
            if (clearArtBtn) clearArtBtn.hidden = false;
          };
          img.src = String(reader.result);
        };
        reader.readAsDataURL(file);
      });
    }
    if (clearArtBtn) {
      clearArtBtn.addEventListener('click', () => {
        if (artInput) artInput.value = '';
        clearArtBtn.hidden = true;
        scene.setArtwork(null);
      });
    }

    function motionState() {
      if (failed) return;
      if (motion.matches) pause();
      play.disabled = motion.matches;
      status.textContent = motion.matches ? 'Reduced motion: use the fold slider.' : '';
    }
    motion.addEventListener('change', motionState);
    motionState();

    scene.renderer.domElement.addEventListener('webglcontextlost', event => {
      event.preventDefault();
      fail('WebGL connection lost. Reload to retry; the 2D dieline remains available.');
    });
    slider.addEventListener('keydown', event => {
      const values = {ArrowLeft: value - 1, ArrowDown: value - 1, ArrowRight: value + 1, ArrowUp: value + 1, Home: 0, End: 100};
      if (Object.prototype.hasOwnProperty.call(values, event.key)) {
        event.preventDefault();
        pause();
        setValue(values[event.key]);
      }
    });
    function pointerValue(event) {
      const track = slider.querySelector('.slider-track').getBoundingClientRect();
      setValue((event.clientX - track.left) / track.width * 100);
    }
    slider.addEventListener('pointerdown', event => {
      if (slider.getAttribute('aria-disabled') === 'true' || event.button !== 0) return;
      event.preventDefault();
      pause();
      slider.focus();
      slider.setPointerCapture(event.pointerId);
      pointerValue(event);
    });
    slider.addEventListener('pointermove', event => {
      if (slider.hasPointerCapture(event.pointerId)) pointerValue(event);
    });
    slider.addEventListener('pointerup', event => {
      if (slider.hasPointerCapture(event.pointerId)) slider.releasePointerCapture(event.pointerId);
    });
    function tick(timestamp) {
      frame = null;
      if (!playing || motion.matches) { pause(); return; }
      if (previous !== null) setValue(value + (timestamp - previous) / 60);
      previous = timestamp;
      if (value >= 100) pause();
      if (playing) frame = requestAnimationFrame(tick);
    }
    play.addEventListener('click', () => {
      if (playing) { pause(); return; }
      if (motion.matches || play.disabled) return;
      if (value >= 100) setValue(0);
      playing = true;
      previous = null;
      play.textContent = 'Pause';
      play.setAttribute('aria-pressed', 'true');
      frame = requestAnimationFrame(tick);
    });
    reset.addEventListener('click', () => { pause(); setValue(0); });
    document.addEventListener('keydown', event => {
      if (failed || (event.target && ['INPUT', 'SELECT', 'TEXTAREA'].includes(event.target.tagName))) return;
      if (event.key === 'm' || event.key === 'M') {
        const next = modeBtns.find(b => b.getAttribute('aria-pressed') === 'false')?.dataset.mode || 'cad';
        applyMode(next);
      }
    });
    document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
    window.addEventListener('pagehide', pause);
    notifyHeight();
  }

  boot();
})();
""".strip()

GALLERY_STYLE = r"""
:root{
  --paper:#FFFFFF;--ink:#232327;--secondary:#55555E;--hairline:#A4A4AC;
  --border:#E0E0E4;--surface:#F4F4F6;--line:#898992;
  --badge-live-bg:#ECFDF5;--badge-live-ink:#065F46;--badge-live-border:#A7F3D0;
  --badge-lock-bg:#FFFBEB;--badge-lock-ink:#78350F;--badge-lock-border:#FCD34D;
  --sans:ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;
  --mono:ui-monospace,SFMono-Regular,Consolas,monospace;
  color-scheme:light;font-size:16px;
}
*{box-sizing:border-box}
body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.5 var(--sans);overflow-x:clip}
main{max-width:1280px;margin:0 auto;padding:24px 20px 48px}
.top-links{display:flex;flex-wrap:wrap;gap:6px 20px;align-items:center}
.back{display:inline-flex;min-height:44px;align-items:center;color:var(--ink);font-size:14px;text-underline-offset:4px}
h1{font-size:clamp(24px,3.2vw,34px);line-height:1.2;letter-spacing:-0.03em;margin:10px 0 8px;font-weight:600}
.intro-copy{margin:0;max-width:68ch;color:var(--secondary);font-size:14px}
.toolbar{margin-top:20px;display:grid;gap:10px}
.search-row{display:flex;flex-wrap:wrap;gap:10px 14px;align-items:center}
#q{flex:1 1 260px;min-width:0;max-width:100%;min-height:44px;padding:8px 12px;border:1px solid var(--border);border-radius:8px;background:var(--paper);color:var(--ink);font:16px/1.4 var(--sans)}
#q::placeholder{color:var(--secondary)}
#count-badge{display:inline-flex;align-items:center;min-height:44px;padding:4px 12px;border:1px solid var(--border);border-radius:8px;background:var(--surface);color:var(--ink);font:500 12px/1.4 var(--mono);font-variant-numeric:tabular-nums}
.filter-row,.series-row{display:flex;flex-wrap:wrap;gap:6px}
.tab-btn,.series-btn,.reset-btn{min-height:44px;min-width:44px;padding:6px 12px;border:1px solid var(--border);border-radius:8px;background:var(--paper);color:var(--ink);font:500 12px/1.4 var(--mono);cursor:pointer}
.tab-btn[aria-selected="true"],.series-btn[aria-pressed="true"]{background:var(--ink);color:var(--paper);border-color:var(--ink)}
.workspace{margin-top:18px;display:grid;grid-template-columns:minmax(270px,340px) minmax(0,1fr);gap:20px;align-items:start}
.list-panel,.viewer-panel{min-width:0;border:1px solid var(--border);border-radius:12px;background:var(--paper);overflow:hidden}
#specimen-list{max-height:700px;overflow-y:auto;display:flex;flex-direction:column}
button.spec-item{flex-shrink:0;width:100%;min-height:44px;text-align:left;padding:11px 14px;border:0;border-bottom:1px solid var(--border);background:var(--paper);color:var(--ink);cursor:pointer;display:flex;flex-direction:column;gap:4px;font-family:var(--sans)}
button.spec-item:last-child{border-bottom:0}
button.spec-item[aria-selected="true"]{background:var(--ink);color:var(--paper)}
.spec-row{display:flex;align-items:baseline;justify-content:space-between;gap:8px;width:100%}
.spec-title{font-size:14px;font-weight:600;line-height:1.35;min-width:0;overflow-wrap:anywhere}
.spec-series{flex-shrink:0;font:500 11px/1.3 var(--mono);color:var(--secondary)}
.spec-meta{font:12px/1.4 var(--mono);color:var(--secondary);min-width:0;overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.spec-mode{flex-shrink:0;padding:2px 6px;border-radius:4px;font:600 11px/1.3 var(--mono);border:1px solid transparent}
.spec-mode-tree{background:var(--badge-live-bg);color:var(--badge-live-ink);border-color:var(--badge-live-border)}
.spec-mode-lock{background:var(--badge-lock-bg);color:var(--badge-lock-ink);border-color:var(--badge-lock-border)}
button.spec-item[aria-selected="true"] .spec-series,
button.spec-item[aria-selected="true"] .spec-meta{color:#D4D4D8}
button.spec-item[aria-selected="true"] .spec-mode{background:rgba(255,255,255,0.14);color:#FFFFFF;border-color:rgba(255,255,255,0.35)}
.empty-state{padding:20px 16px;color:var(--secondary);font-size:14px;display:grid;gap:12px;justify-items:start}
.empty-state[hidden]{display:none}
.viewer-bar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 14px;padding:12px 16px;border-bottom:1px solid var(--border);background:var(--surface)}
.viewer-meta{display:grid;gap:2px;min-width:0}
.viewer-meta strong{font-size:15px;font-weight:600;line-height:1.35;overflow-wrap:anywhere}
.viewer-meta span{font:12px/1.4 var(--mono);color:var(--secondary);overflow-wrap:anywhere}
.open-link{display:inline-flex;align-items:center;min-height:44px;padding:6px 12px;border:1px solid var(--border);border-radius:6px;background:var(--paper);color:var(--ink);text-decoration:none;font:500 12px/1.4 var(--mono);flex-shrink:0}
#specimen-frame{display:block;width:100%;height:680px;border:0;background:var(--paper)}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(hover:hover){
  .tab-btn:hover:not([aria-selected="true"]),
  .series-btn:hover:not([aria-pressed="true"]),
  .reset-btn:hover,
  .open-link:hover,
  button.spec-item:hover:not([aria-selected="true"]){background:var(--surface)}
}
a:focus-visible,button:focus-visible,input:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
@media(max-width:860px){
  main{padding:16px 14px 36px}
  .workspace{grid-template-columns:minmax(0,1fr);gap:16px}
  #specimen-list{max-height:260px}
  .viewer-bar{padding:10px 12px}
}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto;transition:none !important}}
""".strip()

GALLERY_SCRIPT = r"""
(() => {
  let items = JSON.parse(document.getElementById('specimen-index-fallback').textContent);
  const qInput = document.getElementById('q');
  const countBadge = document.getElementById('count-badge');
  const familyTabs = Array.from(document.querySelectorAll('[data-family]'));
  const seriesBtns = Array.from(document.querySelectorAll('[data-series]'));
  const listEl = document.getElementById('specimen-list');
  const emptyEl = document.getElementById('empty-state');
  const resetFiltersBtn = document.getElementById('clear-filters-btn');
  const frame = document.getElementById('specimen-frame');
  const viewerTitle = document.getElementById('viewer-title');
  const viewerSub = document.getElementById('viewer-sub');
  const standaloneLink = document.getElementById('standalone-link');

  const params = new URLSearchParams(location.search);
  let activeFamily = 'all';
  let activeSeries = 'all';
  let activeSlug = params.get('slug') || (items[0] && items[0].slug) || 'euro-style-shopping-bag';

  function filtered() {
    const q = qInput.value.trim().toLowerCase();
    return items.filter(item => {
      if (activeFamily !== 'all' && item.family !== activeFamily) return false;
      if (activeSeries !== 'all' && item.series !== activeSeries) return false;
      if (!q) return true;
      const hay = `${item.label} ${item.slug} ${item.family_label} ${item.substrate} ${item.source_name}`.toLowerCase();
      return hay.includes(q);
    });
  }

  function updateViewer(item, syncUrl) {
    if (!item) return;
    activeSlug = item.slug;
    viewerTitle.textContent = item.label;
    viewerSub.textContent = `${item.series} · ${item.family_label} · ${item.width_mm} × ${item.height_mm} mm · Caliper ${item.thickness_mm} mm`;
    standaloneLink.href = `specimen.html?slug=${encodeURIComponent(item.slug)}`;
    const nextSrc = `specimen.html?slug=${encodeURIComponent(item.slug)}&embed=1`;
    if (frame.getAttribute('src') !== nextSrc) {
      frame.setAttribute('aria-busy', 'true');
      frame.style.height = '680px';
      frame.title = `${item.label}: interactive 2D dieline and 3D fold preview`;
      frame.src = nextSrc;
    }
    if (syncUrl) {
      const nextUrl = `?slug=${encodeURIComponent(item.slug)}`;
      history.replaceState(null, '', nextUrl);
    }
    for (const btn of listEl.querySelectorAll('button.spec-item')) {
      btn.setAttribute('aria-selected', String(btn.dataset.slug === activeSlug));
    }
  }

  function renderList(focusSlug) {
    const rows = filtered();
    countBadge.textContent = `${rows.length} of ${items.length} specimens`;
    listEl.replaceChildren();
    emptyEl.hidden = rows.length > 0;
    if (!rows.length) return;

    if (!rows.some(r => r.slug === activeSlug)) {
      updateViewer(rows[0], false);
    }

    const frag = document.createDocumentFragment();
    for (const item of rows) {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'spec-item';
      btn.setAttribute('role', 'option');
      btn.dataset.slug = item.slug;
      btn.setAttribute('aria-selected', String(item.slug === activeSlug));

      const top = document.createElement('div');
      top.className = 'spec-row';
      const title = document.createElement('span');
      title.className = 'spec-title';
      title.textContent = item.label;
      const series = document.createElement('span');
      series.className = 'spec-series';
      series.textContent = item.series;
      top.append(title, series);

      const bottom = document.createElement('div');
      bottom.className = 'spec-row';
      const meta = document.createElement('span');
      meta.className = 'spec-meta';
      meta.textContent = `${item.family_label} · ${item.width_mm} × ${item.height_mm} mm`;
      const mode = document.createElement('span');
      const locked = Number(item.locked_hinges) > 0;
      mode.className = locked ? 'spec-mode spec-mode-lock' : 'spec-mode spec-mode-tree';
      mode.textContent = locked ? `partial-lock · ${item.locked_hinges}` : 'rigid-tree';
      bottom.append(meta, mode);

      btn.append(top, bottom);
      btn.addEventListener('click', () => updateViewer(item, true));
      frag.appendChild(btn);
    }
    listEl.appendChild(frag);
    const chosen = rows.find(r => r.slug === activeSlug) || rows[0];
    updateViewer(chosen, false);

    if (focusSlug) {
      const targetBtn = Array.from(listEl.querySelectorAll('button.spec-item')).find(b => b.dataset.slug === focusSlug);
      if (targetBtn) {
        targetBtn.focus();
        targetBtn.scrollIntoView({block: 'nearest'});
      }
    }
  }

  listEl.addEventListener('keydown', event => {
    if (!['ArrowDown', 'ArrowUp', 'Home', 'End'].includes(event.key)) return;
    const buttons = Array.from(listEl.querySelectorAll('button.spec-item'));
    if (!buttons.length) return;
    event.preventDefault();
    const focusedIdx = buttons.indexOf(document.activeElement);
    const selectedIdx = buttons.findIndex(b => b.getAttribute('aria-selected') === 'true');
    const cur = focusedIdx >= 0 ? focusedIdx : Math.max(0, selectedIdx);
    let nextIdx = cur;
    if (event.key === 'ArrowDown') nextIdx = Math.min(buttons.length - 1, cur + 1);
    else if (event.key === 'ArrowUp') nextIdx = Math.max(0, cur - 1);
    else if (event.key === 'Home') nextIdx = 0;
    else if (event.key === 'End') nextIdx = buttons.length - 1;
    const nextBtn = buttons[nextIdx];
    const item = items.find(r => r.slug === nextBtn.dataset.slug);
    if (item) {
      updateViewer(item, true);
      nextBtn.focus();
      nextBtn.scrollIntoView({block: 'nearest'});
    }
  });

  qInput.addEventListener('input', () => renderList());

  for (const tab of familyTabs) {
    tab.addEventListener('click', () => {
      activeFamily = tab.dataset.family;
      for (const t of familyTabs) t.setAttribute('aria-selected', String(t === tab));
      renderList();
    });
  }

  for (const btn of seriesBtns) {
    btn.addEventListener('click', () => {
      activeSeries = btn.dataset.series;
      for (const b of seriesBtns) b.setAttribute('aria-pressed', String(b === btn));
      renderList();
    });
  }

  if (resetFiltersBtn) {
    resetFiltersBtn.addEventListener('click', () => {
      qInput.value = '';
      activeFamily = 'all';
      activeSeries = 'all';
      for (const t of familyTabs) t.setAttribute('aria-selected', String(t.dataset.family === 'all'));
      for (const b of seriesBtns) b.setAttribute('aria-pressed', String(b.dataset.series === 'all'));
      renderList();
    });
  }

  frame.addEventListener('load', () => frame.setAttribute('aria-busy', 'false'));
  addEventListener('message', event => {
    if (event.source !== frame.contentWindow || event.data?.type !== 'origami-specimen-height') return;
    const height = event.data.height;
    if (Number.isFinite(height) && height >= 240 && height <= 2800) {
      frame.style.height = Math.ceil(height) + 'px';
    }
  });

  addEventListener('popstate', () => {
    const slug = new URLSearchParams(location.search).get('slug');
    const item = items.find(r => r.slug === slug);
    if (item) updateViewer(item, false);
  });

  const initial = items.find(r => r.slug === activeSlug) || items[0];
  if (initial) activeSlug = initial.slug;
  renderList();

  fetch('../assets/specimens/index.json')
    .then(resp => (resp.ok ? resp.json() : null))
    .then(data => {
      if (Array.isArray(data) && data.length) {
        items = data;
        renderList();
      }
    })
    .catch(() => {});
})();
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
    expected_html: set[str] = {"index.html", "gallery.html", "specimen.html"}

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
        '<body><main><div class="top-links"><a class="back" href="../index.html">Back to DESIGN:OS Origami</a>'
        '<a class="back" href="gallery.html">102-Specimen Gallery</a></div>\n'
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


def _generate_specimens(docs_dir: Path) -> list[dict]:
    from origami_cad.preview_model import build_preview_model
    from origami_cad.specimen_catalog import all_specimens, build_specimen, specimen_summary
    from origami_cad.viewer_html import _dieline

    specimens_dir = docs_dir / "assets" / "specimens"
    specimens_dir.mkdir(parents=True, exist_ok=True)

    summaries: list[dict] = []
    expected_files: set[str] = {"index.json"}

    for row in all_specimens():
        slug = row["slug"]
        cp = build_specimen(slug)
        summary = specimen_summary(slug)
        model = build_preview_model(cp)
        dieline_svg_str = _dieline(cp, model)
        summary["data_file"] = f"../assets/specimens/{slug}.json"
        payload = {"meta": summary, "svg": dieline_svg_str, "model": model}
        filename = f"{slug}.json"
        expected_files.add(filename)
        (specimens_dir / filename).write_text(
            json.dumps(payload, separators=(",", ":"), ensure_ascii=True, allow_nan=False),
            encoding="utf-8",
        )
        summaries.append(summary)

    for existing in sorted(specimens_dir.iterdir()):
        if existing.is_file() and existing.suffix == ".json" and existing.name not in expected_files:
            existing.unlink()

    (specimens_dir / "index.json").write_text(
        json.dumps(summaries, separators=(",", ":"), ensure_ascii=True, allow_nan=False),
        encoding="utf-8",
    )
    return summaries


def _generate_gallery_pages(docs_dir: Path, summaries: list[dict]) -> None:
    import html as html_lib
    from origami_cad.viewer_camera_script import VIEWER_CAMERA_SCRIPT
    from origami_cad.viewer_html import _script_json
    from origami_cad.viewer_scene import VIEWER_SCENE
    from origami_cad.viewer_style import VIEWER_STYLE

    demo_dir = docs_dir / "demo"
    demo_dir.mkdir(parents=True, exist_ok=True)
    favicon_tags = (
        '<link rel="icon" href="../favicon.ico" sizes="48x48">\n'
        '<link rel="icon" type="image/png" sizes="32x32" href="../favicon-32x32.png">\n'
        '<link rel="icon" type="image/png" sizes="16x16" href="../favicon-16x16.png">\n'
        '<link rel="apple-touch-icon" sizes="180x180" href="../apple-touch-icon.png">'
    )

    specimen_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="canonical" href="{CANONICAL_BASE}/demo/specimen.html">
  <title>Specimen · Fold preview</title>
  {favicon_tags}
  <style>{VIEWER_STYLE}
{SPECIMEN_VIEWER_EXTRA_STYLE}</style>
</head>
<body>
<script>if(new URLSearchParams(location.search).get('embed')==='1')document.body.classList.add('embed');</script>
<main>
  <nav class="top-bar" aria-label="Breadcrumb navigation">
    <a class="back-link" href="gallery.html">&#8592; 102-Specimen Gallery</a>
    <a class="back-link" href="../index.html">DESIGN:OS Origami</a>
  </nav>
  <header>
    <h1 id="spec-title">Loading specimen…</h1>
    <p class="dimensions" id="spec-dims">Loading specimen geometry…</p>
    <div class="badge-row" id="spec-badges"></div>
    <p class="geometry-note" id="spec-note" hidden></p>
    <div class="cli-export-hint" id="spec-cli-hint">
      <span>CLI export (DXF/PDF/OBJ):</span>
      <code id="spec-cli-cmd">PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen --slug euro-style-shopping-bag --profile printer --output-dir ./output</code>
      <button id="copy-cli-btn" type="button">Copy CLI</button>
    </div>
  </header>
  <div class="panes">
    <section class="pane" aria-labelledby="dieline-title">
      <div class="pane-head"><h2 id="dieline-title">2D dieline</h2>
        <div class="pane-actions">
          <button id="rip-toggle" type="button" aria-pressed="false" disabled title="View pure RIP RGB strokes without presentation contrast overlays">Raw RIP RGB</button>
          <button id="download-svg-btn" type="button" disabled>Download SVG</button>
        </div>
      </div>
      <div class="cad-canvas"></div>
      <div class="dieline-legend" aria-hidden="true">
        <span><i class="swatch" style="border-color:#FF0000"></i>Cut</span>
        <span><i class="swatch" style="border-color:#C81E1E;border-top-style:dashed"></i>Mountain</span>
        <span><i class="swatch" style="border-color:#1E40AF;border-top-style:dotted"></i>Valley</span>
        <span><i class="swatch" style="border-color:#55555E;border-top-style:dashed"></i>Crease</span>
        <span><i class="swatch" style="border-color:#FF00FF;border-top-style:dotted"></i>Glue</span>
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
        <label class="field"><span>Stock</span><select id="stock-preset" aria-label="Stock material preset">
          <option value="fbb">FBB Matte 350g</option>
          <option value="kraft">Uncoated Kraft</option>
          <option value="spot-uv">Spot-UV Gloss</option>
          <option value="greyboard">Greyboard + Wrap</option>
        </select></label>
        <label class="file-btn"><span>Artwork UV</span><input id="artwork-input" type="file" accept="image/*"></label>
        <button id="clear-art-btn" type="button" hidden>Clear art</button>
        <span id="studio-badge" class="pill pill-studio">STUDIO VISUALIZATION · PHYSICAL_FOLD_FIT: NOT VERIFIED</span>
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
  <p id="fold-status" role="status" aria-live="polite">Loading 3D fold preview…</p>
  <noscript><p>3D fold preview needs JavaScript. Visit the 102-Specimen Gallery to inspect specimens.</p></noscript>
</main>
<script src="{THREE_URL}"></script>
<script>{VIEWER_CAMERA_SCRIPT}\n{VIEWER_SCENE}\n{SPECIMEN_VIEWER_CONTROLLER}</script>
</body>
</html>
'''
    (demo_dir / "specimen.html").write_text(specimen_html, encoding="utf-8")

    total = len(summaries)
    family_counts: dict[str, int] = {}
    series_counts: dict[str, int] = {}
    for row in summaries:
        family_counts[row["family"]] = family_counts.get(row["family"], 0) + 1
        series_counts[row["series"]] = series_counts.get(row["series"], 0) + 1

    first = summaries[0]
    first_slug = first["slug"]
    first_label = html_lib.escape(first["label"])
    first_sub = html_lib.escape(
        f'{first["series"]} · {first["family_label"]} · '
        f'{first["width_mm"]} × {first["height_mm"]} mm · Caliper {first["thickness_mm"]} mm'
    )
    series_i = series_counts.get("Series I", 0)
    series_ii = series_counts.get("Series II", 0)

    gallery_html = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <link rel="canonical" href="{CANONICAL_BASE}/demo/gallery.html">
  <title>{total} Clean-Room Packaging Specimens · DESIGN:OS Origami</title>
  {favicon_tags}
  <style>{GALLERY_STYLE}</style>
</head>
<body>
<main>
  <nav class="top-links" aria-label="Primary navigation">
    <a class="back" href="../index.html">DESIGN:OS Origami</a>
    <a class="back" href="index.html">17 Flagship Blanks</a>
  </nav>
  <h1>{total} Clean-Room Packaging Specimens</h1>
  <p class="intro-copy">Series I ({series_i}) and Series II ({series_ii}) parametric dielines across Shopping Bags, Rigid Boxes, Folding Boxes, and Gift Card Carriers. Every specimen exports source-derived CAD layers and an interactive 3D fold preview.</p>
  <section class="toolbar" aria-label="Filter specimens">
    <div class="search-row">
      <label class="sr-only" for="q">Search specimens</label>
      <input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="Search {total} specimens by name…">
      <span id="count-badge" role="status" aria-live="polite">{total} of {total} specimens</span>
    </div>
    <div class="filter-row" role="tablist" aria-label="Filter by packaging family">
      <button type="button" class="tab-btn" role="tab" aria-selected="true" data-family="all">All {total}</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-family="bags">Shopping Bags {family_counts.get("bags", 0)}</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-family="rigid">Rigid Boxes {family_counts.get("rigid", 0)}</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-family="folding">Folding Boxes {family_counts.get("folding", 0)}</button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" data-family="carriers">Gift Card Carriers {family_counts.get("carriers", 0)}</button>
    </div>
    <div class="series-row" role="group" aria-label="Filter by series">
      <button type="button" class="series-btn" aria-pressed="true" data-series="all">All Series</button>
      <button type="button" class="series-btn" aria-pressed="false" data-series="Series I">Series I · {series_i}</button>
      <button type="button" class="series-btn" aria-pressed="false" data-series="Series II">Series II · {series_ii}</button>
    </div>
  </section>
  <div class="workspace">
    <section class="list-panel" aria-label="Specimen catalog list">
      <div id="specimen-list" role="listbox" aria-label="{total} packaging specimens"></div>
      <div id="empty-state" class="empty-state" hidden>
        <span>No specimens match your current filter.</span>
        <button id="clear-filters-btn" type="button" class="reset-btn">Clear filters</button>
      </div>
    </section>
    <section class="viewer-panel" aria-label="Selected specimen viewer">
      <div class="viewer-bar">
        <div class="viewer-meta">
          <strong id="viewer-title">{first_label}</strong>
          <span id="viewer-sub">{first_sub}</span>
        </div>
        <a id="standalone-link" class="open-link" href="specimen.html?slug={first_slug}">Open Standalone</a>
      </div>
      <iframe id="specimen-frame" src="specimen.html?slug={first_slug}&amp;embed=1" title="{first_label}: interactive 2D dieline and 3D fold preview" aria-busy="true"></iframe>
      <noscript><p>JavaScript is required to browse and load specimens interactively.</p></noscript>
    </section>
  </div>
</main>
<script id="specimen-index-fallback" type="application/json">{_script_json(summaries)}</script>
<script>{GALLERY_SCRIPT}</script>
</body>
</html>
'''
    (demo_dir / "gallery.html").write_text(gallery_html, encoding="utf-8")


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
    specimen_summaries = _generate_specimens(docs_dir)
    _generate_gallery_pages(docs_dir, specimen_summaries)
    manifest = _generate_source_manifest(repo_root, docs_dir)

    if not skip_pngs:
        _render_printer_png(docs_dir)
        if browser_cache is not None:
            _capture_fold_pngs(docs_dir, browser_cache)

    print(
        f"Built docs assets: {len(catalog_rows)} catalog blanks "
        f"({sum(1 for r in catalog_rows if r['preview_available'])} with 3D), "
        f"{len(specimen_summaries)} specimens "
        f"({sum(1 for r in specimen_summaries if r['preview_available'])} with 3D), "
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
