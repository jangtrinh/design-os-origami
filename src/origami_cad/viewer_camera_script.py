"""Source-independent 4-HUD camera navigation with mouse, touch orbit and pinch zoom."""

VIEWER_CAMERA_SCRIPT = r'''
function attachCameraControls(viewport, renderer, camera, target, displayedCenter, render, onPick) {
  let viewZoom = 1, yaw = -Math.PI / 4, pitch = Math.atan(1.3 / Math.sqrt(2));
  const viewPan = new THREE.Vector3();
  const direction = new THREE.Vector3();
  const viewButtons = Array.from(document.querySelectorAll('[data-view]'));
  const canvas = renderer.domElement;

  function syncDirection() {
    direction.set(Math.cos(pitch) * Math.cos(yaw), Math.cos(pitch) * Math.sin(yaw), Math.sin(pitch));
  }
  syncDirection();

  function applyView(action) {
    const step = Math.max(target.radius, 1) * 0.12;
    if (action === 'iso') { yaw = -Math.PI / 4; pitch = Math.atan(1.3 / Math.sqrt(2)); }
    if (action === 'top') { yaw = -Math.PI / 2; pitch = 1.56; }
    if (action === 'front') { yaw = -Math.PI / 2; pitch = 0.04; }
    if (action === 'left') yaw -= 0.15;
    if (action === 'right') yaw += 0.15;
    if (action === 'up') pitch = Math.min(1.56, pitch + 0.15);
    if (action === 'down') pitch = Math.max(-1.56, pitch - 0.15);
    if (action === 'pan-left') viewPan.x -= step;
    if (action === 'pan-right') viewPan.x += step;
    if (action === 'in') viewZoom = Math.min(5, viewZoom * 1.15);
    if (action === 'out') viewZoom = Math.max(0.4, viewZoom / 1.15);
    if (action === 'reset') {
      yaw = -Math.PI / 4; pitch = Math.atan(1.3 / Math.sqrt(2)); viewZoom = 1; viewPan.set(0, 0, 0);
    }
    const preset = action === 'reset' ? 'iso' : (['iso', 'top', 'front'].includes(action) ? action : null);
    for (const btn of viewButtons) {
      if (btn.dataset.view !== 'reset') btn.setAttribute('aria-pressed', String(btn.dataset.view === preset));
    }
    syncDirection();
    render();
  }

  for (const button of viewButtons) {
    button.disabled = false;
    if (button.dataset.view === 'iso') button.setAttribute('aria-pressed', 'true');
    button.addEventListener('click', () => applyView(button.dataset.view));
  }

  let drag = null, pinch = null, touchLast = null;
  canvas.addEventListener('pointerdown', event => {
    if (event.pointerType !== 'mouse') return;
    canvas.focus({preventScroll: true});
    drag = {x: event.clientX, y: event.clientY};
    canvas.setPointerCapture(event.pointerId);
  });
  canvas.addEventListener('pointermove', event => {
    if (drag) {
      const dx = event.clientX - drag.x, dy = event.clientY - drag.y;
      drag = {x: event.clientX, y: event.clientY};
      if (event.shiftKey) {
        viewPan.x -= dx * target.radius / 200; viewPan.z += dy * target.radius / 200;
      } else {
        yaw -= dx / 150; pitch = Math.max(-1.56, Math.min(1.56, pitch + dy / 150));
      }
      applyView('drag');
      return;
    }
    if (onPick && event.pointerType === 'mouse') onPick(event.clientX, event.clientY);
  });
  canvas.addEventListener('pointerup', () => { drag = null; });
  canvas.addEventListener('pointercancel', () => { drag = null; });
  canvas.addEventListener('pointerleave', () => { if (onPick) onPick(null, null); });

  function touchInfo(touches) {
    const a = touches[0], b = touches[1];
    const dist = Math.hypot(a.clientX - b.clientX, a.clientY - b.clientY);
    return {dist: Math.max(1, dist), cx: (a.clientX + b.clientX) / 2, cy: (a.clientY + b.clientY) / 2};
  }
  canvas.addEventListener('touchstart', event => {
    if (event.touches.length === 1) {
      touchLast = {x: event.touches[0].clientX, y: event.touches[0].clientY};
      pinch = null;
    } else if (event.touches.length === 2) {
      pinch = touchInfo(event.touches); touchLast = null;
    }
  }, {passive: true});
  canvas.addEventListener('touchmove', event => {
    if (event.touches.length === 1 && touchLast) {
      event.preventDefault();
      const t = event.touches[0];
      yaw -= (t.clientX - touchLast.x) / 150;
      pitch = Math.max(-1.56, Math.min(1.56, pitch + (t.clientY - touchLast.y) / 150));
      touchLast = {x: t.clientX, y: t.clientY};
      applyView('drag');
    } else if (event.touches.length === 2 && pinch) {
      event.preventDefault();
      const next = touchInfo(event.touches);
      viewZoom = Math.max(0.4, Math.min(5, viewZoom * (next.dist / pinch.dist)));
      viewPan.x -= (next.cx - pinch.cx) * target.radius / 260;
      viewPan.z += (next.cy - pinch.cy) * target.radius / 260;
      pinch = next;
      applyView('drag');
    }
  }, {passive: false});
  canvas.addEventListener('touchend', event => {
    if (event.touches.length === 1) {
      touchLast = {x: event.touches[0].clientX, y: event.touches[0].clientY};
      pinch = null;
    } else if (event.touches.length === 0) { touchLast = null; pinch = null; }
  }, {passive: true});
  canvas.addEventListener('touchcancel', () => { touchLast = null; pinch = null; });

  canvas.addEventListener('wheel', event => {
    if (document.activeElement !== canvas) return;
    event.preventDefault();
    applyView(event.deltaY < 0 ? 'in' : 'out');
  }, {passive: false});

  canvas.addEventListener('keydown', event => {
    const keyMap = {'1': 'iso', '2': 'top', '3': 'front', r: 'reset', R: 'reset',
      ArrowLeft: 'left', ArrowRight: 'right', ArrowUp: 'up', ArrowDown: 'down', '+': 'in', '=': 'in', '-': 'out'};
    if (Object.prototype.hasOwnProperty.call(keyMap, event.key)) {
      event.preventDefault();
      applyView(keyMap[event.key]);
    }
  });
  canvas.tabIndex = 0;
  canvas.setAttribute('aria-label', 'Folded 3D model. Drag to orbit, pinch or scroll to zoom, Shift-drag to pan.');

  return {
    applyView,
    updateCamera(radius, width, height) {
      const aspect = width / height;
      const halfHeight = radius * 1.05 * Math.max(1, 1 / aspect) / viewZoom;
      const viewCenter = displayedCenter.clone().add(viewPan);
      camera.position.copy(viewCenter).addScaledVector(direction, 3 * radius);
      camera.near = radius / 1000; camera.far = 6 * radius;
      camera.lookAt(viewCenter); camera.updateMatrixWorld(true);
      camera.left = -halfHeight * aspect; camera.right = halfHeight * aspect;
      camera.top = halfHeight; camera.bottom = -halfHeight;
      camera.updateProjectionMatrix();
    }
  };
}
'''
