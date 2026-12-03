"""Replace plain '← ...' back links with an attractive Course-home button + floating home button."""
import re, sys, pathlib
SVG = '<svg viewBox="0 0 24 24" width="18" height="18" aria-hidden="true"><path fill="currentColor" d="M12 3 2 11.5h3V21h5.5v-6h3v6H19v-9.5h3z"/></svg>'
CSS = ('<style id="homebtn-css">.homebtn{display:inline-flex;align-items:center;gap:8px;padding:8px 16px 8px 12px;border-radius:999px;'
       'background:#e9c46a;color:#1e3a2c!important;font:700 14px/1.2 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;text-decoration:none!important;'
       'box-shadow:0 2px 8px #0000002e;transition:transform .15s,box-shadow .15s}.homebtn:hover{transform:translateY(-1px);box-shadow:0 4px 14px #00000040}'
       '.homebtn small{font-weight:600;color:#1e3a2c;border-left:1px solid #1e3a2c55;padding-left:8px}'
       '.homefab{position:fixed;left:18px;bottom:18px;z-index:9999;width:52px;height:52px;border-radius:50%;background:#1e3a2c;color:#e9c46a!important;'
       'display:flex;align-items:center;justify-content:center;box-shadow:0 4px 14px #0000004d;opacity:0;pointer-events:none;transition:opacity .25s,transform .15s;border:2px solid #e9c46a}'
       '.homefab.on{opacity:1;pointer-events:auto}.homefab:hover{transform:scale(1.07)}.homefab svg{width:24px;height:24px}'
       '@media print{.homebtn,.homefab{display:none}}</style>')
def fix(html):
    m = re.search(r'<a href="((?:\.\./)?index\.html)">← [^<]*</a>', html)
    if not m or 'homebtn-css' in html: return html
    h = m.group(1)
    html = html.replace(m.group(0), f'<a class="homebtn" href="{h}" title="Back to the course home page">{SVG}Course home<small>MAT 3121</small></a>')
    fab = (f'<a class="homefab" id="homefab" href="{h}" aria-label="Course home page" title="Course home">{SVG}</a>'
           '<script>addEventListener("scroll",()=>document.getElementById("homefab").classList.toggle("on",scrollY>300),{passive:true})</script>')
    html = html.replace('</head>', CSS + '</head>', 1)
    return html.replace('</body>', fab + '</body>', 1)
FAV = '<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns=%27http://www.w3.org/2000/svg%27 viewBox=%270 0 64 64%27%3E%3Crect width=%2764%27 height=%2764%27 rx=%2714%27 fill=%27%231e3a2c%27/%3E%3Ctext x=%2732%27 y=%2745%27 font-size=%2738%27 text-anchor=%27middle%27 fill=%27%23e9c46a%27 font-family=%27Georgia%27%3E%E2%88%91%3C/text%3E%3C/svg%3E">'
def qa(html, path):
    if 'rel="icon"' not in html: html = html.replace('</head>', FAV + '</head>', 1)
    if 'name="description"' not in html:
        t = re.search(r'<title>(.*?)</title>', html, re.S)
        if t: html = html.replace('</head>', f'<meta name="description" content="{t.group(1).strip()} — free open course MAT 3121 Numerical Analysis II by MathEdges.">' + '</head>', 1)
    if 'name="referrer"' not in html: html = html.replace('</head>', '<meta name="referrer" content="strict-origin-when-cross-origin"></head>', 1)
    html = re.sub(r'<iframe (?![^>]*title=)', '<iframe title="Video walkthrough" ', html)
    html = re.sub(r'<button(?![^>]*\btype=)', '<button type="button"', html)
    html = re.sub(r'aria-current=(\w+)', r'aria-current="\1"', html)
    html = html.replace('target="_blank">', 'target="_blank" rel="noopener">')
    return html
def run(d):
    n = 0
    for p in pathlib.Path(d).rglob('*.html'):
        s = p.read_text(encoding='utf-8'); t = qa(fix(s), p)
        if t != s: p.write_text(t, encoding='utf-8'); n += 1
    return n
if __name__ == '__main__':
    for d in sys.argv[1:]: print(d, run(d))
