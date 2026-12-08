"""Optional catalogue navigation back-link and iframe auto-height notifier."""


def with_navigation(page: str) -> str:
    """Add catalogue back-link and parent iframe height notifications."""
    if 'href="index.html"' not in page:
        page = page.replace(
            '<header><h1>',
            '<header><a class="back-link" href="index.html">Choose another blank</a><h1>',
            1,
        )
    if 'origami-viewer-height' not in page:
        resize = (
            '<script>\n'
            'if (window.parent !== window) {\n'
            "  const notify = () => parent.postMessage({type:'origami-viewer-height',"
            "height:document.documentElement.scrollHeight}, '*');\n"
            "  new ResizeObserver(notify).observe(document.body); addEventListener('load', notify);\n"
            '}\n'
            '</script>'
        )
        page = page.replace('</body>', resize + '</body>', 1)
    return '\n'.join(line.rstrip() for line in page.splitlines()) + '\n'
