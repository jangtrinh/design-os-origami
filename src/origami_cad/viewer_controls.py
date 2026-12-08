"""Accessible fold progress, dual-mode UI, artwork UV & 2D/3D hover sync."""

VIEWER_CONTROLS = r'''
(() => {
  const model = JSON.parse(document.getElementById('fold-model').textContent);
  const viewport = document.getElementById('three-viewport');
  const slider = document.getElementById('fold-slider');
  const percent = document.getElementById('fold-percent');
  const play = document.getElementById('play-btn');
  const reset = document.getElementById('reset-btn');
  const status = document.getElementById('fold-status');
  const ripToggle = document.getElementById('rip-toggle');
  const svgEl = document.querySelector('.cad-canvas svg');
  const modeBtns = Array.from(document.querySelectorAll('[data-mode]'));
  const studioBar = document.getElementById('studio-bar');
  const stockGroup = document.getElementById('stock-preset');
  const stockBtns = stockGroup ? Array.from(stockGroup.querySelectorAll('[data-stock]')) : [];
  const artInput = document.getElementById('artwork-input');
  const clearArtBtn = document.getElementById('clear-art-btn');
  const facePolys = Array.from(document.querySelectorAll('.dieline-face[data-face-idx]'));
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let scene = null, value = 0, playing = false, frame = null, previous = null, failed = false;

  if (ripToggle && svgEl) {
    ripToggle.addEventListener('click', () => {
      const next = !svgEl.classList.toggle('raw-rgb') ? 'false' : 'true';
      ripToggle.setAttribute('aria-pressed', next);
    });
  }

  function sync2DFace(activeIdx) {
    for (const poly of facePolys) {
      poly.classList.toggle('is-active', activeIdx !== null && Number(poly.dataset.faceIdx) === activeIdx);
    }
  }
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

  function pause() {
    playing = false; previous = null;
    if (frame !== null) cancelAnimationFrame(frame);
    frame = null; play.textContent = 'Play'; play.setAttribute('aria-pressed', 'false');
  }
  function fail(message) {
    failed = true;
    if (scene) scene.stop();
    pause(); slider.setAttribute('aria-disabled', 'true'); slider.tabIndex = -1;
    play.disabled = true; reset.disabled = true;
    document.querySelectorAll('[data-view],[data-mode],[data-stock]').forEach(btn => { btn.disabled = true; });
    if (artInput) artInput.disabled = true;
    if (clearArtBtn) clearArtBtn.disabled = true;
    const canvas = viewport.querySelector('canvas');
    if (canvas) { canvas.tabIndex = -1; canvas.style.pointerEvents = 'none'; }
    viewport.setAttribute('aria-busy', 'false');
    status.setAttribute('aria-live', 'assertive'); status.textContent = message;
  }
  function setValue(next) {
    if (slider.getAttribute('aria-disabled') === 'true') return;
    value = Math.max(0, Math.min(100, next));
    slider.style.setProperty('--progress', `${value}%`);
    slider.setAttribute('aria-valuenow', String(Math.round(value)));
    slider.setAttribute('aria-valuetext', `${Math.round(value)} percent`);
    percent.textContent = `${Math.round(value)}%`;
    try { scene.setFold(value / 100); }
    catch (error) { fail('3D fold preview failed. Reload to retry; the 2D dieline remains available.'); }
  }

  if (!model.available) { fail(model.status); return; }
  if (typeof THREE === 'undefined') {
    fail('3D library could not load. Check your connection and reload; the 2D dieline remains available.');
    return;
  }
  const calMatch = (document.querySelector('.dimensions')?.textContent || '').match(/Caliper\s+([0-9.]+)\s*mm/);
  const caliperMm = calMatch ? parseFloat(calMatch[1]) : 0.5;
  try { scene = createFoldScene(model, viewport, caliperMm, sync2DFace); }
  catch (error) {
    viewport.replaceChildren();
    fail('WebGL fold preview unavailable. Enable WebGL and reload; the 2D dieline remains available.');
    return;
  }

  slider.setAttribute('aria-disabled', 'false'); slider.tabIndex = 0;
  reset.disabled = false; viewport.setAttribute('aria-busy', 'false');
  for (const btn of modeBtns) btn.disabled = false;

  function applyMode(mode) {
    const isStudio = mode === 'studio';
    for (const btn of modeBtns) btn.setAttribute('aria-pressed', String(btn.dataset.mode === mode));
    if (studioBar) studioBar.hidden = !isStudio;
    scene.setMode(mode);
  }
  function applyPreset(key) {
    for (const btn of stockBtns) btn.setAttribute('aria-pressed', String(btn.dataset.stock === key));
    if (scene) scene.setPreset(key);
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
  motion.addEventListener('change', motionState); motionState();
  scene.renderer.domElement.addEventListener('webglcontextlost', event => {
    event.preventDefault();
    fail('WebGL connection lost. Reload to retry; the 2D dieline remains available.');
  });
  slider.addEventListener('keydown', event => {
    const values = {ArrowLeft: value - 1, ArrowDown: value - 1, ArrowRight: value + 1,
      ArrowUp: value + 1, Home: 0, End: 100};
    if (Object.prototype.hasOwnProperty.call(values, event.key)) {
      event.preventDefault(); pause(); setValue(values[event.key]);
    }
  });
  function pointerValue(event) {
    const track = slider.querySelector('.slider-track').getBoundingClientRect();
    setValue((event.clientX - track.left) / track.width * 100);
  }
  slider.addEventListener('pointerdown', event => {
    if (slider.getAttribute('aria-disabled') === 'true' || event.button !== 0) return;
    event.preventDefault(); pause(); slider.focus();
    slider.setPointerCapture(event.pointerId); pointerValue(event);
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
    playing = true; previous = null;
    play.textContent = 'Pause'; play.setAttribute('aria-pressed', 'true');
    frame = requestAnimationFrame(tick);
  });
  reset.addEventListener('click', () => { pause(); setValue(0); });
  document.addEventListener('keydown', event => {
    if (failed || event.target && ['INPUT', 'TEXTAREA'].includes(event.target.tagName)) return;
    if (event.key === 'm' || event.key === 'M') {
      const next = modeBtns.find(b => b.getAttribute('aria-pressed') === 'false')?.dataset.mode || 'cad';
      applyMode(next);
    }
  });
  document.addEventListener('visibilitychange', () => { if (document.hidden) pause(); });
  window.addEventListener('pagehide', pause);
})();
'''
