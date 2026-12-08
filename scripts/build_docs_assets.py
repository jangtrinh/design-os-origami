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

PH_ARROW_LEFT = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,128a8,8,0,0,1-8,8H59.31l58.35,58.34a8,8,0,0,1-11.32,11.32l-72-72a8,8,0,0,1,0-11.32l72-72a8,8,0,0,1,11.32,11.32L59.31,120H216A8,8,0,0,1,224,128Z"/></svg>'
PH_SEARCH = '<svg class="ph search-icon" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M229.66,218.34l-50.07-50.06a88.11,88.11,0,1,0-11.31,11.31l50.06,50.07a8,8,0,0,0,11.32-11.32ZM40,112a72,72,0,1,1,72,72A72.08,72.08,0,0,1,40,112Z"/></svg>'
PH_COPY = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M216,32H88a8,8,0,0,0-8,8V80H40a8,8,0,0,0-8,8V216a8,8,0,0,0,8,8H168a8,8,0,0,0,8-8V176h40a8,8,0,0,0,8-8V40A8,8,0,0,0,216,32ZM160,208H48V96H160Zm48-48H176V88a8,8,0,0,0-8-8H96V48H208Z"/></svg>'
PH_OPEN = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,104a8,8,0,0,1-16,0V59.32l-66.33,66.34a8,8,0,0,1-11.32-11.32L196.68,48H152a8,8,0,0,1,0-16h64a8,8,0,0,1,8,8Zm-40,24a8,8,0,0,0-8,8v72H48V80h72a8,8,0,0,0,0-16H48A16,16,0,0,0,32,80V208a16,16,0,0,0,16,16H176a16,16,0,0,0,16-16V136A8,8,0,0,0,184,128Z"/></svg>'
PH_CUBE = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M223.68,66.15,135.68,18h0a15.88,15.88,0,0,0-15.36,0l-88,48.17a16,16,0,0,0-8.32,14v95.64a16,16,0,0,0,8.32,14l88,48.17a15.88,15.88,0,0,0,15.36,0l88-48.17a16,16,0,0,0,8.32-14V80.18A16,16,0,0,0,223.68,66.15ZM128,32h0l80.34,44L128,120,47.66,76ZM40,90l80,43.78v85.79L40,175.82Zm96,129.57V133.82L216,90v85.78Z"/></svg>'
PH_GITHUB = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M208.31,75.68A59.78,59.78,0,0,0,202.93,28,8,8,0,0,0,196,24a59.75,59.75,0,0,0-48,24H124A59.75,59.75,0,0,0,76,24a8,8,0,0,0-6.93,4,59.78,59.78,0,0,0-5.38,47.68A58.14,58.14,0,0,0,56,104v8a56.06,56.06,0,0,0,48.44,55.47A39.8,39.8,0,0,0,96,192v8H72a24,24,0,0,1-24-24A40,40,0,0,0,8,136a8,8,0,0,0,0,16,24,24,0,0,1,24,24,40,40,0,0,0,40,40H96v16a8,8,0,0,0,16,0V192a24,24,0,0,1,48,0v40a8,8,0,0,0,16,0V192a39.8,39.8,0,0,0-8.44-24.53A56.06,56.06,0,0,0,216,112v-8A58.14,58.14,0,0,0,208.31,75.68ZM200,112a40,40,0,0,1-40,40H112a40,40,0,0,1-40-40v-8a41.74,41.74,0,0,1,6.9-22.48A8,8,0,0,0,80,73.83a43.81,43.81,0,0,1,.79-33.58,43.88,43.88,0,0,1,32.32,20.06A8,8,0,0,0,119.82,64h32.35a8,8,0,0,0,6.74-3.69,43.87,43.87,0,0,1,32.32-20.06A43.81,43.81,0,0,1,192,73.83a8.09,8.09,0,0,0,1,7.65A41.72,41.72,0,0,1,200,104Z"/></svg>'
PH_SCALES = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M239.43,133l-32-80h0a8,8,0,0,0-9.16-4.84L136,62V40a8,8,0,0,0-16,0V65.58L54.26,80.19A8,8,0,0,0,48.57,85h0v.06L16.57,165a7.92,7.92,0,0,0-.57,3c0,23.31,24.54,32,40,32s40-8.69,40-32a7.92,7.92,0,0,0-.57-3L66.92,93.77,120,82V208H104a8,8,0,0,0,0,16h48a8,8,0,0,0,0-16H136V78.42L187,67.1,160.57,133a7.92,7.92,0,0,0-.57,3c0,23.31,24.54,32,40,32s40-8.69,40-32A7.92,7.92,0,0,0,239.43,133ZM56,184c-7.53,0-22.76-3.61-23.93-14.64L56,109.54l23.93,59.82C78.76,180.39,63.53,184,56,184Zm144-32c-7.53,0-22.76-3.61-23.93-14.64L200,77.54l23.93,59.82C222.76,148.39,207.53,152,200,152Z"/></svg>'
PH_COFFEE = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M80,56V24a8,8,0,0,1,16,0V56a8,8,0,0,1-16,0Zm40,8a8,8,0,0,0,8-8V24a8,8,0,0,0-16,0V56A8,8,0,0,0,120,64Zm32,0a8,8,0,0,0,8-8V24a8,8,0,0,0-16,0V56A8,8,0,0,0,152,64Zm96,56v8a40,40,0,0,1-37.51,39.91,96.59,96.59,0,0,1-27,40.09H208a8,8,0,0,1,0,16H32a8,8,0,0,1,0-16H56.54A96.3,96.3,0,0,1,24,136V88a8,8,0,0,1,8-8H208A40,40,0,0,1,248,120ZM200,96H40v40a80.27,80.27,0,0,0,45.12,72h69.76A80.27,80.27,0,0,0,200,136Zm32,24a24,24,0,0,0-16-22.62V136a95.78,95.78,0,0,1-1.2,15A24,24,0,0,0,232,128Z"/></svg>'
PH_ARROW_UP = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M205.66,117.66a8,8,0,0,1-11.32,0L136,59.31V216a8,8,0,0,1-16,0V59.31L61.66,117.66a8,8,0,0,1-11.32-11.32l72-72a8,8,0,0,1,11.32,0l72,72A8,8,0,0,1,205.66,117.66Z"/></svg>'

DEMO_INDEX_STYLE = """
html{color-scheme:dark}
*{box-sizing:border-box}
body{margin:0;background:var(--c-canvas);color:var(--c-text);font:16px/1.5 var(--stack-sans)}
body.embed{background:var(--c-surface)}
main{max-width:1120px;margin:auto;padding:var(--s-6) var(--s-4)}
body.embed main{max-width:none;padding:var(--s-3)}
body.embed .top-links,body.embed .back,body.embed h1,body.embed .intro-copy,body.embed #selection-status{display:none}
h1{font-size:var(--t-24);font-weight:800;letter-spacing:-0.03em;line-height:1.25;margin:var(--s-3) 0 var(--s-2)}
.intro-copy{max-width:60ch;color:var(--c-text-2);font-size:var(--t-16);margin:0}
.top-links{display:flex;flex-wrap:wrap;gap:var(--s-2) var(--s-6);align-items:center}
.back{display:inline-flex;min-height:44px;min-width:44px;align-items:center;gap:var(--s-2);color:var(--c-text);font-size:var(--t-14);text-decoration:none}
.chips{display:flex;flex-wrap:wrap;gap:var(--s-2);margin:var(--s-4) 0 0}
body.embed .chips{display:flex;flex-wrap:wrap;gap:var(--s-2);margin:0 0 var(--s-3);padding-bottom:var(--s-3);border-bottom:1px solid var(--c-border)}
.chips a{display:inline-flex;flex:0 0 auto;min-height:44px;min-width:44px;align-items:center;padding:var(--s-2) var(--s-3);border:1px solid var(--c-border);border-radius:var(--r-3);background:var(--c-surface);color:var(--c-text);text-decoration:none;white-space:nowrap;font:500 var(--t-13)/1.4 var(--stack-mono)}
body.embed .chips a:not([aria-current="page"]){background:var(--c-raised);border-color:var(--c-border-strong)}
.chips a[aria-current="page"]{background:var(--c-text);color:var(--c-canvas);border-color:var(--c-text);font-weight:600}
iframe{display:block;width:100%;height:620px;border:1px solid var(--c-border);border-radius:var(--r-4);background:var(--c-paper)}
body.embed #blank-viewer{border:1px solid var(--c-border);border-radius:var(--r-3);background:var(--c-paper)}
iframe[hidden]{display:none}
#selection-status{margin:var(--s-3) 0 var(--s-2);font-size:var(--t-14);color:var(--c-text-2)}
@media(hover:hover){.chips a:hover:not([aria-current]){background:var(--c-raised);border-color:var(--c-border-strong)}.back:hover{color:var(--c-text)}}
@media(max-width:640px){body.embed main{padding:var(--s-3)}}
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
.top-bar{display:flex;flex-wrap:wrap;gap:4px 16px;align-items:center;margin-bottom:8px}
body:not(.embed) .cad-canvas,body:not(.embed) .viewport-wrap{max-height:430px;min-height:320px}
body.embed main{padding:12px 16px}
body.embed .top-bar,body.embed .back-link,body.embed #spec-dims,body.embed #spec-cli-hint,body.embed .pill-meta,body.embed #spec-note{display:none}
body.embed header{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:8px 12px;margin-bottom:8px}
body.embed h1{margin:0;font-size:16px;line-height:1.3}
body.embed .badge-row{margin-top:0;gap:8px}
body.embed .cad-canvas,body.embed .viewport-wrap{aspect-ratio:4/3;max-height:350px}
body.embed .controls{margin-top:12px}
.pane-actions{display:inline-flex;gap:8px;flex-wrap:wrap}
.geometry-note{margin:12px 0 0;max-width:72ch;color:var(--secondary);font-size:14px}
.cli-export-hint{margin:12px 0 0;padding:8px 12px;border:1px solid var(--border);border-radius:8px;background:var(--surface);display:flex;flex-wrap:wrap;align-items:center;gap:8px;font:13px/1.45 ui-monospace,SFMono-Regular,Consolas,monospace;color:var(--secondary)}
.cli-export-hint code{flex:1 1 240px;min-width:0;color:var(--ink);overflow-wrap:anywhere;user-select:all}
.cli-export-hint button{background:var(--paper);flex-shrink:0}
@media(max-width:640px){body.embed main{padding:12px}}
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
  const stockGroup = document.getElementById('stock-preset');
  const stockBtns = stockGroup ? Array.from(stockGroup.querySelectorAll('[data-stock]')) : [];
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
    document.querySelectorAll('[data-view],[data-mode],[data-stock]').forEach(btn => { btn.disabled = true; });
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

  function applyPreset(key) {
    for (const btn of stockBtns) btn.setAttribute('aria-pressed', String(btn.dataset.stock === key));
    if (scene) scene.setPreset(key);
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
    if (meta.series) addPill(meta.series, 'pill-meta');
    if (meta.family_label) addPill(meta.family_label, 'pill-meta');
    if (meta.substrate) addPill(meta.substrate, 'pill-meta');
    if (meta.fold_mode) addPill(meta.fold_mode, '');
    if (Number(meta.locked_hinges) > 0) {
      addPill(`Partial-lock · ${meta.locked_hinges} locked`, 'pill-lock');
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
    try {
      scene = createFoldScene(model, viewport, Number(meta.thickness_mm) || 0.5, sync2DFace);
      applyPreset(preset);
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
    for (const btn of stockBtns) btn.addEventListener('click', () => applyPreset(btn.dataset.stock));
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
      if (failed || (event.target && ['INPUT', 'TEXTAREA'].includes(event.target.tagName))) return;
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
html{color-scheme:dark;scroll-behavior:smooth}
*{box-sizing:border-box}
body{margin:0;background:var(--c-canvas);color:var(--c-text);font:var(--t-16)/1.5 var(--stack-sans);overflow-x:clip}
main{max-width:1280px;margin:0 auto;padding:var(--s-3) var(--s-6) var(--s-8)}
.masthead{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:var(--s-2) var(--s-6);padding-block:var(--s-2);border-bottom:1px solid var(--c-border)}
.brand-lockup{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-3);min-height:44px}
.brand-home{display:inline-flex;align-items:center;gap:var(--s-3);min-height:44px;min-width:44px;padding-inline:var(--s-1) var(--s-2);border-radius:var(--r-pill);font-size:var(--t-16);font-weight:800;letter-spacing:-0.045em;color:var(--c-text);text-decoration:none}
.brand-home img{display:block;width:32px;height:32px;border-radius:var(--r-3);flex:none}
.brand-home sup{font-family:var(--stack-mono);font-size:var(--t-13);font-weight:400;letter-spacing:0;margin-left:var(--s-1);color:var(--c-text-2)}
.brand-sep{color:var(--c-shape);font-family:var(--stack-mono);font-size:var(--t-14);user-select:none}
.brand-repo{display:inline-flex;align-items:center;min-height:44px;min-width:44px;padding-inline:var(--s-2);border-radius:var(--r-pill);font-family:var(--stack-mono);font-size:var(--t-13);font-weight:600;letter-spacing:0.02em;color:var(--c-text-2);text-decoration:none}
.top-links{display:flex;flex-wrap:wrap;gap:var(--s-1) var(--s-2);align-items:center}
.nav-link{display:inline-flex;min-height:44px;min-width:44px;align-items:center;gap:var(--s-2);padding:var(--s-2) var(--s-3);border-radius:var(--r-pill);color:var(--c-text-2);font-size:var(--t-14);font-weight:600;text-decoration:none;white-space:nowrap}
h1{font-size:clamp(var(--t-24),2.5vw,var(--t-30));line-height:1.15;letter-spacing:-0.035em;margin:var(--s-3) 0 var(--s-1);font-weight:800}
.intro-copy{margin:0;max-width:80ch;color:var(--c-text-2);font-size:var(--t-16);line-height:1.45}
.toolbar{margin-top:var(--s-3);display:grid;gap:var(--s-2)}
.search-row{display:flex;flex-wrap:wrap;gap:var(--s-2) var(--s-3);align-items:center}
.search-field{position:relative;flex:1 1 260px;min-width:0;max-width:100%}
.search-icon{position:absolute;left:var(--s-3);top:50%;transform:translateY(-50%);color:var(--c-text-2);pointer-events:none}
#q{width:100%;min-height:44px;padding:var(--s-2) var(--s-3) var(--s-2) calc(var(--s-3) + var(--icon-16) + var(--s-2));border:1px solid var(--c-border);border-radius:var(--r-pill);background:var(--c-surface);color:var(--c-text);font:var(--t-16)/1.4 var(--stack-sans)}
#q::placeholder{color:var(--c-text-2)}
#count-badge{display:inline-flex;align-items:center;min-height:44px;padding:var(--s-2) var(--s-4);border:1px solid var(--c-border);border-radius:var(--r-pill);background:var(--c-surface);color:var(--c-text-2);font:600 var(--t-13)/1.4 var(--stack-sans);font-variant-numeric:tabular-nums;white-space:nowrap}
.filter-row,.series-row{display:flex;flex-wrap:wrap;gap:var(--s-2)}
.tab-btn,.series-btn,.reset-btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--s-2);min-height:44px;min-width:44px;padding:var(--s-2) var(--s-4);border:1px solid var(--c-border);border-radius:var(--r-pill);background:var(--c-surface);color:var(--c-text);font:600 var(--t-13)/1.4 var(--stack-sans);white-space:nowrap;cursor:pointer}
.reset-btn,.cli-btn{display:inline-flex;align-items:center;justify-content:center;gap:var(--s-2);min-height:44px;min-width:44px;padding:var(--s-2) var(--s-6);border:1px solid var(--c-border-strong);border-radius:var(--r-pill);background:var(--c-raised);color:var(--c-text);font:600 var(--t-13)/1.4 var(--stack-sans);white-space:nowrap;cursor:pointer}
.tab-btn{flex:0 0 auto}
.tab-btn[aria-selected="true"],.series-btn[aria-pressed="true"]{background:var(--c-text);color:var(--c-canvas);border-color:var(--c-text);font-weight:600}
.count-pill{display:inline-flex;align-items:center;justify-content:center;min-width:24px;padding:0 var(--s-2);border-radius:var(--r-pill);background:var(--c-raised);color:var(--c-text-2);font:600 var(--t-13)/1.4 var(--stack-mono);font-variant-numeric:tabular-nums}
.tab-btn[aria-selected="true"] .count-pill,.series-btn[aria-pressed="true"] .count-pill{background:var(--c-canvas);color:var(--c-text)}
.workspace{margin-top:var(--s-3);display:grid;grid-template-columns:minmax(270px,320px) minmax(0,1fr);gap:var(--s-4);align-items:start}
.list-panel{min-width:0;border:1px solid var(--c-border);border-radius:var(--r-4);padding:var(--s-3);background:var(--c-surface)}
#specimen-list{max-height:624px;overflow-y:auto;display:flex;flex-direction:column;gap:var(--s-1);border-radius:0;scrollbar-color:var(--c-border-strong) var(--c-surface)}
button.spec-item{flex-shrink:0;width:100%;min-height:44px;text-align:left;padding:var(--s-2) var(--s-3);border:1px solid transparent;border-radius:var(--r-3);background:transparent;color:var(--c-text);cursor:pointer;display:flex;flex-direction:column;gap:var(--s-1);font-family:var(--stack-sans)}
button.spec-item[aria-selected="true"]{background:var(--c-raised);color:var(--c-text);border-color:var(--c-border-strong)}
.spec-row{display:flex;align-items:baseline;justify-content:space-between;gap:var(--s-2);width:100%}
.spec-title{font-size:var(--t-14);font-weight:600;line-height:1.35;min-width:0;overflow-wrap:anywhere}
.spec-series{flex-shrink:0;font:400 var(--t-13)/1.3 var(--stack-mono);color:var(--c-text-2);white-space:nowrap}
.spec-meta{font:var(--t-13)/1.4 var(--stack-mono);color:var(--c-text-2);white-space:nowrap;font-variant-numeric:tabular-nums}
.spec-mode{display:inline-flex;align-items:center;gap:var(--s-2);flex-shrink:0;padding:var(--s-1) var(--s-2);border-radius:var(--r-pill);font:600 var(--t-13)/1.3 var(--stack-mono);border:1px solid var(--c-border);background:var(--c-surface)}
.spec-mode-tree{color:var(--c-text)}
.spec-mode-lock{background:var(--c-raised);border-color:var(--c-border-strong);color:var(--c-text)}
.spec-mode-lock::before{content:"";width:8px;height:8px;border-radius:var(--r-pill);background:var(--c-accent);flex:none}
.empty-state{padding:var(--s-6) var(--s-3);color:var(--c-text-2);font-size:var(--t-14);display:grid;gap:var(--s-3);justify-items:start}
.empty-state[hidden]{display:none}
.viewer-panel{min-width:0;display:flex;flex-direction:column;gap:var(--s-2)}
.viewer-bar{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:var(--s-2) var(--s-3)}
.viewer-meta{flex:1 1 320px;display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2) var(--s-3);min-width:0}
.viewer-slug{display:inline-flex;align-items:center;gap:var(--s-2);padding:var(--s-1) var(--s-3);border-radius:var(--r-pill);border:1px solid var(--c-border-strong);background:var(--c-raised);color:var(--c-text);font:600 var(--t-13)/1.35 var(--stack-mono)}
.viewer-sub{font:var(--t-13)/1.4 var(--stack-mono);color:var(--c-text-2);overflow-wrap:anywhere;font-variant-numeric:tabular-nums}
.viewer-actions{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2);flex-shrink:0}
.ds-btn-pill,.open-link{display:inline-flex;align-items:center;justify-content:center;gap:var(--s-2);min-height:44px;min-width:44px;padding:var(--s-2) var(--s-6);border:1px solid var(--c-border-strong);border-radius:var(--r-pill);background:var(--c-raised);color:var(--c-text);text-decoration:none;font:600 var(--t-13)/1.4 var(--stack-sans);white-space:nowrap}
.btn-accent{background:var(--c-accent);border-color:var(--c-accent);color:var(--c-accent-fg)}
.viewer-frame{border:1px solid var(--c-border);border-radius:var(--r-4);padding:3px;background:var(--c-surface)}
#specimen-frame{display:block;width:100%;height:590px;border:0;border-radius:var(--r-3);background:var(--c-paper)}
.gallery-footer{display:flex;flex-wrap:wrap;align-items:center;justify-content:space-between;gap:var(--s-3) var(--s-6);margin-top:var(--s-8);padding-top:var(--s-6);border-top:1px solid var(--c-border);font-size:var(--t-14);color:var(--c-text-2)}
.gallery-footer span a{color:var(--c-accent);text-decoration:underline;text-decoration-color:color-mix(in srgb,var(--c-accent) 40%,transparent);text-underline-offset:3px}
.footer-nav{display:flex;flex-wrap:wrap;align-items:center;gap:var(--s-2) var(--s-4)}
.footer-nav a{display:inline-flex;align-items:center;gap:var(--s-2);min-height:44px;min-width:44px;padding-inline:var(--s-2);border-radius:var(--r-pill);color:var(--c-text-2);text-decoration:none}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}
@media(min-width:1024px){
  .toolbar{grid-template-columns:minmax(0,1fr) auto;align-items:center}
  .search-row{grid-column:1;grid-row:1}
  .series-row{grid-column:2;grid-row:1;justify-content:flex-end}
  .filter-row{grid-column:1 / -1;grid-row:2}
}
@media(hover:hover){
  .brand-home:hover,.brand-repo:hover,.footer-nav a:hover{color:var(--c-text)}
  .gallery-footer span a:hover{text-decoration-color:var(--c-accent);text-decoration-thickness:2px}
  .nav-link:hover{color:var(--c-text);background:var(--c-raised)}
  .tab-btn:hover:not([aria-selected="true"]),
  .series-btn:hover:not([aria-pressed="true"]),
  .reset-btn:hover,.cli-btn:hover,.ds-btn-pill:hover:not(.btn-accent),.open-link:hover:not(.btn-accent),
  button.spec-item:hover:not([aria-selected="true"]){background:var(--c-raised);border-color:var(--c-border-strong)}
  .btn-accent:hover{background:color-mix(in srgb,var(--c-accent) 88%,var(--c-paper));border-color:color-mix(in srgb,var(--c-accent) 88%,var(--c-paper));color:var(--c-accent-fg)}
}
@media(max-width:860px){
  main{padding:var(--s-4) var(--s-4) var(--s-8)}
  .workspace{grid-template-columns:minmax(0,1fr);gap:var(--s-4)}
  #specimen-list{max-height:260px}
}
@media(max-width:767px){
  .masthead{flex-direction:column;align-items:flex-start}
  .filter-row{flex-wrap:wrap;gap:var(--s-2)}
  .series-row{display:flex;flex-wrap:wrap;gap:var(--s-2)}
  .series-btn{padding:var(--s-2) var(--s-3);font-size:var(--t-13);gap:var(--s-2)}
  .series-btn .count-pill{padding:0 var(--s-2);font-size:var(--t-13)}
}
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
  const viewerSlug = document.getElementById('viewer-slug');
  const viewerSub = document.getElementById('viewer-sub');
  const copyCliBtn = document.getElementById('gallery-copy-cli');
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
    if (viewerSlug) viewerSlug.textContent = item.slug;
    if (viewerSub) viewerSub.textContent = `${item.series} · ${item.family_label} · ${item.width_mm} × ${item.height_mm} mm · Caliper ${item.thickness_mm} mm`;
    if (copyCliBtn) {
      const span = copyCliBtn.querySelector('span');
      if (span) span.textContent = 'Copy CLI';
    }
    standaloneLink.href = `specimen.html?slug=${encodeURIComponent(item.slug)}`;
    const nextSrc = `specimen.html?slug=${encodeURIComponent(item.slug)}&embed=1`;
    if (frame.getAttribute('src') !== nextSrc) {
      frame.setAttribute('aria-busy', 'true');
      frame.style.height = '590px';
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

  if (copyCliBtn) {
    copyCliBtn.addEventListener('click', async () => {
      const cmd = `PYTHONPATH=src python3 -P -B -m origami_cad.cli specimen --slug ${activeSlug} --profile printer --output-dir ./output`;
      const labelSpan = copyCliBtn.querySelector('span');
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(cmd);
        }
        if (labelSpan) {
          labelSpan.textContent = 'Copied';
          setTimeout(() => { labelSpan.textContent = 'Copy CLI'; }, 1500);
        }
      } catch (_err) {
        if (labelSpan) labelSpan.textContent = 'Copy failed';
      }
    });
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
      const mode = document.createElement('span');
      const locked = Number(item.locked_hinges) > 0;
      mode.className = locked ? 'spec-mode spec-mode-lock' : 'spec-mode spec-mode-tree';
      mode.textContent = locked ? `partial-lock · ${item.locked_hinges}` : 'rigid-tree';
      const meta = document.createElement('span');
      meta.className = 'spec-meta';
      meta.textContent = `${item.width_mm} × ${item.height_mm} mm`;
      bottom.append(mode, meta);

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
            (
                f'<head><link rel="canonical" href="{CANONICAL_BASE}/demo/{slug}.html">'
                '<link rel="stylesheet" href="../assets/theme.css">'
            ),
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
        f'<title>Choose a blank · DESIGN:OS Origami fold preview</title>\n'
        '<link rel="stylesheet" href="../assets/theme.css">\n'
        f'<style>{DEMO_INDEX_STYLE}</style>\n'
        f'{favicon_tags}\n'
        '</head>\n'
        f'<body><a class="ds-skip-link" href="#main-content">Skip to content</a>'
        f'<main id="main-content"><div class="top-links"><a class="back" href="../index.html">{PH_ARROW_LEFT}<span>Back to DESIGN:OS Origami</span></a>'
        f'<a class="back" href="gallery.html">{PH_CUBE}<span>102-Specimen Gallery</span></a></div>\n'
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
  <link rel="stylesheet" href="../assets/theme.css">
  <style>{VIEWER_STYLE}
{SPECIMEN_VIEWER_EXTRA_STYLE}</style>
</head>
<body>
<script>if(new URLSearchParams(location.search).get('embed')==='1')document.body.classList.add('embed');</script>
<main>
  <nav class="top-bar" aria-label="Breadcrumb navigation">
    <a class="back-link" href="gallery.html">{PH_ARROW_LEFT}<span>102-Specimen Gallery</span></a>
    <a class="back-link" href="../index.html">DESIGN:OS Origami</a>
  </nav>
  <header>
    <h1 id="spec-title">Loading specimen…</h1>
    <p class="dimensions" id="spec-dims">Loading specimen geometry…</p>
    <div class="badge-row" id="spec-badges"></div>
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
          <button id="rip-toggle" type="button" aria-pressed="false" disabled aria-label="View pure RIP RGB strokes without presentation contrast overlays">Raw RIP RGB</button>
          <button id="download-svg-btn" type="button" disabled>Download SVG</button>
        </div>
      </div>
      <div class="cad-canvas"></div>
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
  <p id="fold-status" role="status" aria-live="polite">Loading 3D fold preview…</p>
  <p class="geometry-note" id="spec-note" hidden></p>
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
  <link rel="stylesheet" href="../assets/theme.css">
  <style>{GALLERY_STYLE}</style>
</head>
<body id="top">
<a class="ds-skip-link" href="#main-content">Skip to content</a>
<main id="main-content">
  <header class="masthead">
    <div class="brand-lockup">
      <a class="brand-home" href="https://www.jang.work/?utm_source=github&amp;utm_medium=pages&amp;utm_campaign=design-os-origami">
        <img src="../logo.png" width="32" height="32" alt="design:os by Jang" onerror="this.onerror=null;this.hidden=true">
        <span>JANG<sup>®</sup></span>
      </a>
      <span class="brand-sep" aria-hidden="true">/</span>
      <a class="brand-repo" href="../index.html">DESIGN:OS origami</a>
    </div>
    <nav class="top-links" aria-label="Primary navigation">
      <a class="nav-link" href="../index.html">{PH_ARROW_LEFT}<span>Overview</span></a>
      <a class="nav-link" href="index.html">{PH_CUBE}<span>17 Flagship Blanks</span></a>
    </nav>
  </header>
  <h1>{total} Clean-Room Packaging Specimens</h1>
  <p class="intro-copy">Series I ({series_i}) and Series II ({series_ii}) parametric dielines across Shopping Bags, Rigid Boxes, Folding Boxes, and Gift Card Carriers. Every specimen exports source-derived CAD layers and an interactive 3D fold preview.</p>
  <section class="toolbar" aria-label="Filter specimens">
    <div class="search-row">
      <label class="sr-only" for="q">Search specimens</label>
      <div class="search-field">
        {PH_SEARCH}
        <input id="q" type="search" autocomplete="off" spellcheck="false" placeholder="Search {total} specimens by name…">
      </div>
      <span id="count-badge" role="status" aria-live="polite">{total} of {total} specimens</span>
    </div>
    <div class="filter-row" role="tablist" aria-label="Filter by packaging family">
      <button type="button" class="tab-btn" role="tab" aria-selected="true" aria-controls="specimen-list-panel" data-family="all">All <span class="count-pill">{total}</span></button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="specimen-list-panel" data-family="bags">Shopping Bags <span class="count-pill">{family_counts.get("bags", 0)}</span></button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="specimen-list-panel" data-family="rigid">Rigid Boxes <span class="count-pill">{family_counts.get("rigid", 0)}</span></button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="specimen-list-panel" data-family="folding">Folding Boxes <span class="count-pill">{family_counts.get("folding", 0)}</span></button>
      <button type="button" class="tab-btn" role="tab" aria-selected="false" aria-controls="specimen-list-panel" data-family="carriers">Gift Card Carriers <span class="count-pill">{family_counts.get("carriers", 0)}</span></button>
    </div>
    <div class="series-row" role="group" aria-label="Filter by series">
      <button type="button" class="series-btn" aria-pressed="true" data-series="all">All Series</button>
      <button type="button" class="series-btn" aria-pressed="false" data-series="Series I">Series I <span class="count-pill">{series_i}</span></button>
      <button type="button" class="series-btn" aria-pressed="false" data-series="Series II">Series II <span class="count-pill">{series_ii}</span></button>
    </div>
  </section>
  <div class="workspace">
    <section class="list-panel" id="specimen-list-panel" role="tabpanel" aria-label="Specimen catalog list">
      <div id="specimen-list" role="listbox" aria-label="{total} packaging specimens"></div>
      <div id="empty-state" class="empty-state" hidden>
        <span>No specimens match your current filter.</span>
        <button id="clear-filters-btn" type="button" class="reset-btn">Clear filters</button>
      </div>
    </section>
    <div class="viewer-panel" aria-label="Selected specimen viewer">
      <div class="viewer-bar">
        <div class="viewer-meta">
          <span class="viewer-slug" id="viewer-slug">{first_slug}</span>
          <span class="viewer-sub" id="viewer-sub">{first_sub}</span>
        </div>
        <div class="viewer-actions">
          <button id="gallery-copy-cli" type="button" class="cli-btn">{PH_COPY}<span>Copy CLI</span></button>
          <a id="standalone-link" class="ds-btn-pill open-link btn-accent" href="specimen.html?slug={first_slug}"><span>Open Standalone</span>{PH_OPEN}</a>
        </div>
      </div>
      <div class="viewer-frame">
        <iframe id="specimen-frame" src="specimen.html?slug={first_slug}&amp;embed=1" title="{first_label}: interactive 2D dieline and 3D fold preview" aria-busy="true"></iframe>
      </div>
      <noscript><p>JavaScript is required to browse and load specimens interactively.</p></noscript>
    </div>
  </div>
  <footer class="gallery-footer">
    <span>Built by <a href="https://www.jang.work/?utm_source=github&amp;utm_medium=pages&amp;utm_campaign=design-os-origami">Jang Trịnh</a> · DESIGN:OS Origami CAD</span>
    <nav class="footer-nav" aria-label="Footer">
      <a href="https://github.com/jangtrinh/design-os-origami">{PH_GITHUB}<span>GitHub</span></a>
      <a href="https://github.com/jangtrinh/design-os-origami/blob/main/LICENSE">{PH_SCALES}<span>PolyForm Shield 1.0.0</span></a>
      <a href="https://buymeacoffee.com/jangtrinh">{PH_COFFEE}<span>Buy Me a Coffee</span></a>
      <a href="#top">{PH_ARROW_UP}<span>Back to top</span></a>
    </nav>
  </footer>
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
