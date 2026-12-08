"""One deep-linkable light catalogue surface over actual generated blank viewers."""
import html
from pathlib import Path
import re

from origami_cad.preview_model import build_preview_model
from origami_cad.viewer_html import generate_viewer_html, _script_json
from origami_cad.viewer_navigation import with_navigation


STYLE = '''
:root{
  --bg:var(--c-canvas,#09090b);--surf:var(--c-surface,#121215);--raised:var(--c-raised,#18181b);
  --bdr:var(--c-border,#27272a);--bdr2:var(--c-border-strong,#303036);--ink:var(--c-text,#f4f4f5);
  --sec:var(--c-text-2,#a1a1aa);--acc:var(--c-accent,#fca849);--acc-fg:var(--c-accent-fg,#09090b);
  --paper:var(--c-paper,#ffffff);color-scheme:dark;font-size:16px
}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 var(--stack-sans,ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif)}
body.embed{background:var(--c-surface,#121215)}
main{max-width:1120px;margin:auto;padding:24px 20px}
body.embed main{max-width:none;padding:12px}
body.embed .back,body.embed h1,body.embed .intro-copy,body.embed #selection-status{display:none}
.ph{display:inline-block;width:16px;height:16px;flex:none;vertical-align:-0.15em}
h1{font-size:24px;line-height:1.3;margin:12px 0 8px}
p{max-width:60ch;color:var(--sec);font-size:15px}
.back{display:inline-flex;min-height:44px;align-items:center;gap:8px;color:var(--ink);font-size:14px;text-decoration:none}
.chips{display:flex;flex-wrap:wrap;gap:8px;margin:16px 0 0}
body.embed .chips{display:flex;flex-wrap:wrap;gap:8px;margin:0 0 12px;padding-bottom:12px;border-bottom:1px solid var(--c-border,#27272a)}
.chips a{display:inline-flex;flex:0 0 auto;min-height:44px;align-items:center;padding:8px 12px;border:1px solid var(--bdr);border-radius:8px;background:var(--surf);color:var(--ink);text-decoration:none;white-space:nowrap;font:500 13px/1.4 var(--stack-mono,ui-monospace,SFMono-Regular,Consolas,monospace)}
.chips a[aria-current="page"]{background:var(--c-text,#f4f4f5);color:var(--c-canvas,#09090b);border-color:var(--c-text,#f4f4f5);font-weight:600}
a:focus-visible{outline:2px solid var(--acc);outline-offset:2px}
iframe{display:block;width:100%;height:1100px;border:1px solid var(--bdr);border-radius:12px;background:var(--paper)}
body.embed #blank-viewer{border:1px solid var(--c-border,#27272a);border-radius:8px;background:var(--c-paper,#ffffff)}
iframe[hidden]{display:none}
#selection-status{margin:12px 0 8px;font-size:14px;color:var(--sec)}
@media(hover:hover){.chips a:hover:not([aria-current]){background:var(--raised);border-color:var(--bdr2)}.back:hover{color:var(--acc)}}
@media(prefers-reduced-motion:reduce){*{scroll-behavior:auto}}
'''

ARROW_LEFT = '<svg class="ph" viewBox="0 0 256 256" fill="currentColor" aria-hidden="true"><path d="M224,128a8,8,0,0,1-8,8H59.31l58.35,58.34a8,8,0,0,1-11.32,11.32l-72-72a8,8,0,0,1,0-11.32l72-72a8,8,0,0,1,11.32,11.32L59.31,120H216A8,8,0,0,1,224,128Z"/></svg>'

SCRIPT = '''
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
  frame.title = entry.label + ': actual 2D dieline and fold preview';
  frame.src = entry.file;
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
  const notify = () => parent.postMessage({type:'origami-catalog-height',height:document.documentElement.scrollHeight}, '*');
  new ResizeObserver(notify).observe(document.body); addEventListener('load',notify);
}
'''


def generate_catalog_viewer(entries, output_dir):
    """Publish one source-derived viewer per blank and one query-addressable switcher."""
    slugs = [entry['slug'] for entry in entries]
    if not slugs or len(set(slugs)) != len(slugs) or any(not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*', slug) for slug in slugs):
        raise ValueError('Viewer entries require unique safe slugs')
    target = Path(output_dir)
    target.mkdir(parents=True, exist_ok=True)
    choices = []
    for entry in entries:
        slug = entry['slug']
        file = target/(slug+'.html')
        model = build_preview_model(entry['cp'])
        page = with_navigation(generate_viewer_html(entry['cp'], str(file)))
        page = page.replace('<head>', '<head><link rel="canonical" href="https://jangtrinh.github.io/design-os-origami/demo/'+slug+'.html">')
        file.write_text(page, encoding='utf-8')
        choices.append(dict(slug=slug, label=entry['label'], file=file.name,
                            available=model['available'], deep_link='index.html?model='+slug))
    links = ''.join(f'<a href="{row["file"]}" data-model="{row["slug"]}">{html.escape(row["label"])}</a>' for row in choices)
    count = sum(row['available'] for row in choices)
    page = f'''<!DOCTYPE html>
<html lang="en"><head><meta charset="UTF-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<link rel="canonical" href="https://jangtrinh.github.io/design-os-origami/demo/index.html">
<title>Choose a blank · DESIGN:OS Origami fold preview</title><style>{STYLE}</style></head>
<body><main><a class="back" href="../index.html">{ARROW_LEFT}Back to DESIGN:OS Origami</a>
<h1>Choose a blank.</h1><p class="intro-copy">{len(choices)} blanks · {count} with 3D. Each drawing and preview uses its actual source geometry.</p>
<nav class="chips" aria-label="Choose a blank">{links}</nav>
<p id="selection-status" role="status" aria-live="polite">Select a blank to inspect.</p>
<iframe id="blank-viewer" src="{choices[0]['file']}" title="Actual 2D dieline and fold preview" aria-busy="true"></iframe>
<noscript><p>Use the model links to open each standalone 2D drawing. 3D requires JavaScript and WebGL.</p></noscript>
</main><script id="blank-choices" type="application/json">{_script_json(choices)}</script><script>{SCRIPT}</script></body></html>'''
    (target/'index.html').write_text(page, encoding='utf-8')
    return page
