"""Reference tokens and restrained responsive dual-mode viewer presentation."""

VIEWER_STYLE = r'''
:root {
  --paper: #FFFFFF; --ink: #232327; --secondary: #55555E;
  --surface: #F4F4F6; --border: #E0E0E4; --line: #898992;
  --back: #EEF0F4; --mountain: #C81E1E; --valley: #1E40AF;
  --glue-swatch: #9D174D;
  font-size: 16px;
}
* { box-sizing: border-box; }
body {
  margin: 0; background: var(--paper); color: var(--ink);
  font: 16px/1.5 var(--stack-sans, ui-sans-serif, system-ui, -apple-system, "Segoe UI", sans-serif);
}
.ph { display: inline-block; width: 16px; height: 16px; flex: none; vertical-align: -0.15em; }
main { max-width: 1120px; margin: 0 auto; padding: 28px 20px 56px; }
body.embed main { max-width: none; padding: 12px 16px 16px; }
header { margin-bottom: 20px; }
body.embed header { margin-bottom: 12px; }
.back-link {
  display: inline-flex; align-items: center; gap: 6px; min-height: 44px;
  color: var(--ink); text-decoration: none; font-size: 14px;
  font-family: ui-monospace, SFMono-Regular, Consolas, monospace;
}
h1 {
  margin: 0 0 6px; font-size: 20px; font-weight: 600; line-height: 1.3;
  overflow-wrap: anywhere;
}
.dimensions { margin: 0; max-width: 64ch; color: var(--secondary); font-size: 14px; }
.badge-row { display: flex; flex-wrap: wrap; gap: 8px; margin-top: 8px; }
.badge-row:empty { display: none; }
.pill {
  display: inline-flex; align-items: center; padding: 4px 10px;
  border-radius: 8px; border: 1px solid var(--border); background: var(--surface);
  color: var(--ink); font: 500 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace;
}
.pill-lock { border-color: #D97706; background: #FFFBEB; color: #78350F; }
.pill-studio, .studio-note { border: 0; background: transparent; padding: 2px 0; color: var(--secondary); font: 500 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace; }
.panes { display: grid; grid-template-columns: minmax(0, 1fr) minmax(0, 1fr); gap: 20px; }
.pane {
  min-width: 0; border: 1px solid var(--border); border-radius: 12px; padding: 0;
  overflow: hidden; background: var(--paper); display: flex; flex-direction: column;
}
body.embed .pane { border: 0; border-radius: 0; }
.pane-head {
  display: flex; align-items: center; justify-content: space-between; gap: 8px;
  flex-wrap: wrap; padding: 8px 12px; border-bottom: 1px solid var(--border);
  border-radius: 11px 11px 0 0; background: var(--paper);
}
h2 {
  margin: 0; padding: 4px; font: 600 13px/1.5 ui-monospace, SFMono-Regular, Consolas, monospace;
}
.mode-switch { display: inline-flex; gap: 4px; flex-wrap: wrap; }
.studio-bar {
  display: flex; align-items: center; flex-wrap: wrap; gap: 8px;
  padding: 8px 12px; border-bottom: 1px solid var(--border); background: var(--surface);
  font: 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace;
}
.studio-bar[hidden], [hidden] { display: none !important; }
.field { display: inline-flex; align-items: center; gap: 6px; flex-wrap: wrap; min-height: 44px; color: var(--ink); }
.stock-group { display: inline-flex; flex-wrap: wrap; gap: 4px; }
.file-btn {
  display: inline-flex; align-items: center; min-height: 44px; padding: 6px 12px;
  border-radius: 8px; border: 1px solid var(--border); background: var(--paper);
  color: var(--ink); cursor: pointer; position: relative; overflow: hidden;
  font: 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace;
}
.file-btn input {
  position: absolute; inset: 0; opacity: 0; cursor: pointer; width: 100%; height: 100%;
}
.cad-canvas, .viewport-wrap { width: 100%; aspect-ratio: 1 / 1; min-width: 0; position: relative; }
.viewport-wrap { border-radius: 0 0 11px 11px; overflow: hidden; }
body.embed .pane-head, body.embed .dieline-legend, body.embed .viewport-wrap { border-radius: 0; }
body.embed .cad-canvas, body.embed .viewport-wrap { aspect-ratio: 4 / 3; max-height: 350px; }
.cad-canvas { padding: 16px; display: flex; align-items: center; justify-content: center; }
.cad-canvas svg { width: 100%; height: 100%; fill: none; stroke-width: 0.9; }
.cad-canvas svg:not(.raw-rgb) line[data-fold="mountain"] {
  stroke: var(--mountain); stroke-width: 1.45;
}
.cad-canvas svg:not(.raw-rgb) line[data-fold="valley"] {
  stroke: var(--valley); stroke-width: 1.45;
}
.cad-canvas svg:not(.raw-rgb) line[data-fold-ref="mountain"],
.cad-canvas svg:not(.raw-rgb) line[data-fold-ref="valley"] { stroke-opacity: 0.16; }
.cad-canvas svg.raw-rgb [data-presentation="contrast"],
.cad-canvas svg.raw-rgb .glue-hatch-shape { display: none; }
.dieline-face { fill: transparent; stroke: none; cursor: pointer; transition: fill 120ms ease; }
.dieline-face.is-active { fill: rgba(30, 64, 175, 0.14); }
.dieline-legend {
  display: flex; flex-wrap: wrap; gap: 10px 14px; padding: 8px 12px;
  border-top: 1px solid var(--border); border-radius: 0 0 11px 11px; color: var(--secondary);
  font: 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace;
}
.swatch {
  display: inline-block; width: 14px; height: 0; border-top: 2px solid;
  vertical-align: middle; margin-right: 5px;
}
.swatch-glue { border-color: var(--glue-swatch); border-top-style: dotted; }
#three-viewport { width: 100%; height: 100%; overflow: hidden; position: relative; border-radius: inherit; }
#three-viewport canvas {
  display: block; width: 100%; height: 100%; touch-action: none; cursor: grab; border-radius: inherit;
}
#three-viewport canvas:active { cursor: grabbing; }
.cam-hud {
  position: absolute; right: 12px; bottom: 12px; z-index: 2;
  display: flex; flex-wrap: wrap; gap: 4px; max-width: calc(100% - 24px);
}
.cam-hud button { background: var(--paper); border-radius: 8px; }
.controls {
  display: flex; align-items: center; gap: 12px; margin-top: 18px;
  font: 13px/1.5 ui-monospace, SFMono-Regular, Consolas, monospace;
}
#fold-slider {
  --progress: 0%; flex: 1; min-width: 80px; height: 44px;
  display: flex; align-items: center; cursor: pointer; touch-action: none;
  padding: 0 8px; border-radius: 8px;
}
.slider-track { display: block; position: relative; height: 2px; width: 100%; background: var(--line); }
.slider-fill { display: block; height: 2px; width: var(--progress); background: var(--ink); }
.slider-thumb {
  position: absolute; left: var(--progress); top: 1px; width: 14px; height: 14px;
  border-radius: 50%; border: 1.5px solid var(--ink); background: var(--paper);
  transform: translate(-50%, -50%);
}
#fold-percent { min-width: 4ch; text-align: right; font-variant-numeric: tabular-nums; }
button {
  min-height: 44px; min-width: 44px; padding: 6px 12px; border-radius: 8px;
  border: 1px solid var(--border); background: var(--surface); color: var(--ink);
  font: 13px/1.4 ui-monospace, SFMono-Regular, Consolas, monospace; cursor: pointer;
}
button:active:enabled, button[aria-pressed="true"] { background: var(--ink); color: var(--paper); border-color: var(--ink); }
button:disabled { color: var(--secondary); opacity: 0.65; cursor: default; }
#fold-slider[aria-disabled="true"] { opacity: 0.55; cursor: default; }
@media (hover: hover) {
  .back-link:hover { text-decoration: underline; }
  button:hover:enabled:not([aria-pressed="true"]), .file-btn:hover { background: var(--back); border-color: var(--line); }
  #fold-slider:hover:not([aria-disabled="true"]) .slider-thumb { background: var(--surface); }
  .dieline-face:hover { fill: rgba(30, 64, 175, 0.12); }
}
button:focus-visible, .file-btn:focus-within, #fold-slider:focus-visible,
.back-link:focus-visible, #three-viewport canvas:focus-visible {
  outline: 2px solid var(--ink); outline-offset: 2px;
}
#fold-status { margin: 12px 0 0; color: var(--secondary); font-size: 14px; }
#fold-status:empty { display: none; }
::selection { background: var(--ink); color: var(--paper); }
@media (max-width: 767px) {
  .panes { grid-template-columns: minmax(0, 1fr); gap: 14px; }
  .controls { gap: 8px; }
}
@media (max-width: 640px) {
  main { padding: 14px 12px 32px; }
  body.embed main { padding: 12px; }
  .controls { flex-wrap: wrap; }
  #fold-slider { flex: 1 1 100%; order: -1; min-width: 0; }
  .cam-hud { right: 12px; bottom: 12px; gap: 4px; }
  .cam-hud button { padding: 4px 10px; }
}
@media (prefers-reduced-motion: reduce) { * { scroll-behavior: auto; transition: none !important; } }
'''
