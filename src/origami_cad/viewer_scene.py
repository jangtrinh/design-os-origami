"""Inline Three r128 dual-mode renderer: caliper-extruded CAD & Studio Material."""

VIEWER_SCENE = r'''
function createFoldScene(model, viewport, caliperMm, onHoverFace) {
  const scene = new THREE.Scene(), camera = new THREE.OrthographicCamera();
  scene.background = new THREE.Color(0xffffff); camera.up.set(0, 0, 1);
  const renderer = new THREE.WebGLRenderer({antialias: true, preserveDrawingBuffer: true});
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
  renderer.domElement.setAttribute('role', 'img');
  renderer.domElement.setAttribute('aria-label', 'Dieline-derived rigid fold preview');
  viewport.appendChild(renderer.domElement);

  const cadLights = new THREE.Group(), studioLights = new THREE.Group();
  const dir = (c, i, x, y, z) => { const l = new THREE.DirectionalLight(c, i); l.position.set(x, y, z); return l; };
  cadLights.add(new THREE.AmbientLight(0xffffff, 0.82), dir(0xffffff, 0.28, 1, -1.2, 2));
  studioLights.visible = false;
  studioLights.add(new THREE.HemisphereLight(0xf5f4f0, 0x9aa3b0, 0.34),
    dir(0xfff2dc, 0.70, 2.3, -0.3, 1.7), dir(0xcfe0ff, 0.30, -2.2, -1.0, 0.7), dir(0xffffff, 0.16, -0.4, 1.9, 0.9));
  scene.add(cadLights, studioLights);

  const polyOpt = {polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1};
  const cadFront = new THREE.MeshStandardMaterial({color: '#F4F4F6', roughness: 0.85, metalness: 0.0, ...polyOpt});
  const cadBack = new THREE.MeshStandardMaterial({color: '#EEF0F4', roughness: 0.9, metalness: 0.0, ...polyOpt});
  const cadEdge = new THREE.MeshStandardMaterial({color: 0xd2d2d8, roughness: 0.95, metalness: 0.0});
  const lineMat = new THREE.LineBasicMaterial({color: '#898992'});

  let minX = Infinity, minY = Infinity, maxX = -Infinity, maxY = -Infinity;
  for (const f of model.faces) for (const p of f.vertices) {
    minX = Math.min(minX, p[0]); minY = Math.min(minY, p[1]); maxX = Math.max(maxX, p[0]); maxY = Math.max(maxY, p[1]);
  }
  const spanX = Math.max(1e-3, maxX - minX), spanY = Math.max(1e-3, maxY - minY);
  const cal = Math.max(0.24, Math.min(2.2, Number(caliperMm) || 0.5));
  const points = ring => ring.map(p => new THREE.Vector2(p[0], p[1]));

  const meshes = new Map(), faceMeshes = [], lineGroups = [];
  for (const face of model.faces) {
    const shape = new THREE.Shape(points(face.vertices));
    for (const hole of face.holes || []) shape.holes.push(new THREE.Path(points(hole)));
    const geometry = new THREE.ExtrudeGeometry(shape, {depth: cal, bevelEnabled: false, curveSegments: 10});
    geometry.translate(0, 0, -cal / 2);
    const pos = geometry.attributes.position, norm = geometry.attributes.normal, uv = geometry.attributes.uv;
    for (let i = 0; i < pos.count; i++) uv.setXY(i, (pos.getX(i) - minX) / spanX, (pos.getY(i) - minY) / spanY);
    uv.needsUpdate = true; geometry.clearGroups();
    let gStart = 0, gMat = -1;
    for (let i = 0; i < pos.count; i += 3) {
      const nz = (norm.getZ(i) + norm.getZ(i + 1) + norm.getZ(i + 2)) / 3;
      const m = nz > 0.5 ? 0 : (nz < -0.5 ? 1 : 2);
      if (m !== gMat) { if (gMat !== -1) geometry.addGroup(gStart, i - gStart, gMat); gStart = i; gMat = m; }
    }
    if (gMat !== -1) geometry.addGroup(gStart, pos.count - gStart, gMat);
    const group = new THREE.Group(); group.matrixAutoUpdate = false;
    const mesh = new THREE.Mesh(geometry, [cadFront, cadBack, cadEdge]);
    mesh.userData.faceIdx = face.id; group.add(mesh); faceMeshes.push(mesh);
    const lines = new THREE.Group();
    for (const ring of [face.vertices, ...(face.holes || [])]) for (const z of [cal / 2 + 0.03, -cal / 2 - 0.03]) {
      lines.add(new THREE.Line(new THREE.BufferGeometry().setFromPoints([...ring, ring[0]].map(p => new THREE.Vector3(p[0], p[1], z))), lineMat));
    }
    group.add(lines); lineGroups.push(lines); meshes.set(face.id, group); scene.add(group);
  }

  const PRESETS = {
    fbb: {front: 0xf7f6f2, back: 0xebe5d8, edge: 0xc2b9a7, rough: 0.72, bRough: 0.92, coat: 0.08, cRough: 0.65, sheen: 0x26262a, fleck: 0.04},
    kraft: {front: 0xc29b6c, back: 0xaa8154, edge: 0x8b673c, rough: 0.88, bRough: 0.94, coat: 0.0, cRough: 0.8, sheen: 0x3a2e1e, fleck: 0.24},
    'spot-uv': {front: 0xf3f4f6, back: 0xe3e4e8, edge: 0xaab0ba, rough: 0.28, bRough: 0.88, coat: 0.95, cRough: 0.1, sheen: 0x1e2024, fleck: 0.02, spotUv: true},
    greyboard: {front: 0xe6e4dd, back: 0x7c7f86, edge: 0x6b6e75, rough: 0.82, bRough: 0.95, coat: 0.0, cRough: 0.8, sheen: 0x302f2d, fleck: 0.16, linen: true}
  };
  const texCache = new Map();
  function buildMaps(key) {
    if (texCache.has(key)) return texCache.get(key);
    const p = PRESETS[key] || PRESETS.fbb, sz = 256, clamp = v => Math.max(0, Math.min(255, v | 0));
    const mk = bg => { const c = document.createElement('canvas'); c.width = c.height = sz; const g = c.getContext('2d'); g.fillStyle = bg; g.fillRect(0, 0, sz, sz); return [c, g]; };
    const [cM, gM] = mk(`rgb(${(p.front >> 16) & 255},${(p.front >> 8) & 255},${p.front & 255})`);
    const [cB, gB] = mk('rgb(128,128,128)'), [cR, gR] = mk(`rgb(${Math.round(p.rough * 255)},${Math.round(p.rough * 255)},${Math.round(p.rough * 255)})`);
    let seed = key.split('').reduce((a, ch) => a * 31 + ch.charCodeAt(0), 7) >>> 0;
    const rand = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 4294967296;
    const cr = (p.front >> 16) & 255, cg = (p.front >> 8) & 255, cb = p.front & 255;
    for (let i = 0; i < 1500; i++) {
      const x = rand() * sz, y = rand() * sz, len = 4 + rand() * 18, dark = rand() < p.fleck;
      const d = dark ? -28 : (rand() - 0.5) * 14, bv = clamp(128 + (rand() - 0.5) * (p.linen ? 60 : 48));
      gM.fillStyle = `rgba(${clamp(cr + d)},${clamp(cg + d)},${clamp(cb + d)},${dark ? 0.55 : 0.35})`;
      gM.fillRect(x, y, len, 1.2); gB.fillStyle = `rgb(${bv},${bv},${bv})`; gB.fillRect(x, y, len, 1.2);
    }
    if (p.linen) { gB.fillStyle = 'rgba(180,180,180,0.22)'; for (let i = 0; i < sz; i += 4) { gB.fillRect(i, 0, 1, sz); gB.fillRect(0, i, sz, 1); } }
    if (p.spotUv) { gR.fillStyle = 'rgb(28,28,28)'; for (let i = 0; i < sz; i += 32) gR.fillRect(i, 0, 16, sz); }
    const toTex = c => { const t = new THREE.CanvasTexture(c); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t; };
    const maps = {map: toTex(cM), bumpMap: toTex(cB), roughnessMap: toTex(cR)};
    texCache.set(key, maps); return maps;
  }

  let studioFront = null, studioBack = null, studioEdge = null, hiMat = null;
  let currentMode = 'cad', currentPreset = 'fbb', artTexture = null, activeFace = null;

  function syncStudioParams() {
    const p = PRESETS[currentPreset], maps = buildMaps(currentPreset);
    if (!studioFront) {
      studioFront = new THREE.MeshPhysicalMaterial({color: 0xffffff, metalness: 0.0, bumpScale: 0.08, ...polyOpt});
      studioBack = new THREE.MeshPhysicalMaterial({metalness: 0.0, bumpScale: 0.1, ...polyOpt});
      studioEdge = new THREE.MeshStandardMaterial({roughness: 0.95, metalness: 0.0});
    }
    Object.assign(studioFront, {map: artTexture || maps.map, bumpMap: maps.bumpMap, roughnessMap: maps.roughnessMap,
      roughness: p.rough, clearcoat: p.coat, clearcoatRoughness: p.cRough,
      reflectivity: p.spotUv ? 0.85 : 0.4, sheen: p.spotUv ? null : new THREE.Color(p.sheen)});
    studioFront.needsUpdate = true;
    studioBack.color.setHex(p.back); studioBack.bumpMap = maps.bumpMap;
    studioBack.roughness = p.bRough; studioBack.sheen = new THREE.Color(p.sheen); studioBack.needsUpdate = true;
    studioEdge.color.setHex(p.edge);
  }
  function applyMaterials(refreshHi) {
    const isStudio = currentMode === 'studio';
    if (isStudio && !studioFront) syncStudioParams();
    const base = isStudio ? [studioFront, studioBack, studioEdge] : [cadFront, cadBack, cadEdge];
    if (refreshHi || !hiMat) { if (hiMat) hiMat.dispose(); hiMat = base[0].clone(); hiMat.emissive = new THREE.Color(0x1e40af); hiMat.emissiveIntensity = 0.25; }
    for (const m of faceMeshes) m.material = m.userData.faceIdx === activeFace ? [hiMat, base[1], base[2]] : base;
    cadLights.visible = !isStudio; studioLights.visible = isStudio;
    for (const lg of lineGroups) lg.visible = !isStudio;
    scene.background.setHex(isStudio ? 0xdde1e7 : 0xffffff);
  }
  function setMode(mode) { currentMode = mode === 'studio' ? 'studio' : 'cad'; applyMaterials(true); render(); }
  function setPreset(key) { currentPreset = PRESETS[key] ? key : 'fbb'; if (studioFront) syncStudioParams(); applyMaterials(true); render(); }
  function setArtwork(img) {
    if (artTexture) { artTexture.dispose(); artTexture = null; }
    if (img) { artTexture = new THREE.Texture(img); artTexture.wrapS = artTexture.wrapT = THREE.ClampToEdgeWrapping; artTexture.needsUpdate = true; currentMode = 'studio'; }
    syncStudioParams(); applyMaterials(true); render();
  }
  function highlightFace(idx) {
    const next = idx === null || idx === undefined ? null : Number(idx);
    if (activeFace === next) return;
    activeFace = next; applyMaterials(false); render(); if (onHoverFace) onHoverFace(activeFace);
  }
  function phaseFactor(idx, hinge, t) {
    if (t <= 0) return 0; if (t >= 1) return 1;
    const phases = model.fold_phases; if (!phases) return t;
    let span = Array.isArray(phases) ? phases[idx] : (phases[idx] || phases[hinge.label]);
    if (span && !Array.isArray(span) && typeof span === 'object') span = 'start' in span ? [span.start, span.end] : [span.t0, span.t1];
    if (!Array.isArray(span) && Array.isArray(phases)) {
      const hit = phases.find(p => p && Array.isArray(p.hinges) && p.hinges.includes(idx));
      if (hit) span = [hit.start ?? hit.t0 ?? 0, hit.end ?? hit.t1 ?? 1];
    }
    if (!Array.isArray(span) || span.length < 2) return t;
    const s = Number(span[0]), e = Number(span[1]);
    return (!Number.isFinite(s) || !Number.isFinite(e) || e <= s) ? t : Math.max(0, Math.min(1, (t - s) / (e - s)));
  }
  function matrices(t) {
    const result = new Map([[model.root, new THREE.Matrix4()]]);
    model.hinges.forEach((hinge, idx) => {
      const a = hinge.axis[0], b = hinge.axis[1], f = phaseFactor(idx, hinge, t);
      const axis = new THREE.Vector3(b[0] - a[0], b[1] - a[1], 0).normalize();
      const rot = new THREE.Matrix4().makeTranslation(a[0], a[1], 0)
        .multiply(new THREE.Matrix4().makeRotationAxis(axis, f * hinge.angle_deg * Math.PI / 180))
        .multiply(new THREE.Matrix4().makeTranslation(-a[0], -a[1], 0));
      result.set(hinge.child, result.get(hinge.parent).clone().multiply(rot));
    });
    return result;
  }
  const bounds = new THREE.Box3(), target = new THREE.Sphere(), displayedCenter = new THREE.Vector3();
  const startCenter = new THREE.Vector3(), motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const raycaster = new THREE.Raycaster(), pointer = new THREE.Vector2();
  let displayedRadius = 0, startRadius = 0, startedAt = 0, frame = null, cam = null;
  function render() {
    const w = Math.max(1, viewport.clientWidth), h = Math.max(1, viewport.clientHeight);
    const radius = Math.max(displayedRadius, target.radius + target.center.distanceTo(displayedCenter), 1e-7);
    if (cam) cam.updateCamera(radius, w, h); renderer.setSize(w, h, false); renderer.render(scene, camera);
  }
  cam = attachCameraControls(viewport, renderer, camera, target, displayedCenter, render, (cx, cy) => {
    if (cx === null) { highlightFace(null); return; }
    const rect = renderer.domElement.getBoundingClientRect();
    pointer.x = ((cx - rect.left) / rect.width) * 2 - 1; pointer.y = -((cy - rect.top) / rect.height) * 2 + 1;
    raycaster.setFromCamera(pointer, camera);
    const hits = raycaster.intersectObjects(faceMeshes, false);
    highlightFace(hits.length ? hits[0].object.userData.faceIdx : null);
  });
  function settleCamera() { if (frame !== null) cancelAnimationFrame(frame); frame = null; displayedCenter.copy(target.center); displayedRadius = target.radius; render(); }
  function easeCamera(now) {
    frame = null;
    const progress = Math.min(1, Math.max(0, (now - startedAt) / 180)), eased = 1 - Math.pow(1 - progress, 3);
    displayedCenter.lerpVectors(startCenter, target.center, eased); displayedRadius = startRadius + (target.radius - startRadius) * eased;
    render(); if (progress < 1) frame = requestAnimationFrame(easeCamera);
  }
  function setFold(t) {
    const transforms = matrices(t); for (const [id, matrix] of transforms) meshes.get(id).matrix.copy(matrix);
    bounds.makeEmpty();
    for (const face of model.faces) for (const ring of [face.vertices, ...(face.holes || [])]) for (const p of ring)
      for (const z of [-cal / 2, cal / 2]) bounds.expandByPoint(new THREE.Vector3(p[0], p[1], z).applyMatrix4(transforms.get(face.id)));
    bounds.getBoundingSphere(target);
    if (!displayedRadius || motion.matches) { settleCamera(); return; }
    startCenter.copy(displayedCenter); startRadius = displayedRadius; startedAt = performance.now(); render();
    if (frame === null) frame = requestAnimationFrame(easeCamera);
  }
  const motionState = () => { if (motion.matches) settleCamera(); };
  motion.addEventListener('change', motionState); setFold(0);
  const observer = new ResizeObserver(render); observer.observe(viewport);
  return {setFold, setMode, setPreset, setArtwork, highlightFace, matrices, renderer, bounds, stop: () => {
    observer.disconnect(); if (frame !== null) cancelAnimationFrame(frame); motion.removeEventListener('change', motionState);
  }};
}
'''
