import html
import re
from pathlib import Path

ROOT = Path(__file__).parent
SHEEP = '<div class="peek" aria-hidden="true"><img src="{root}sheep.svg" alt=""></div><img class="hooves" src="{root}hooves.svg" alt="" aria-hidden="true">'
BACK = '<a class="back" href="{root}" aria-label="Home"><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M19.5 12.2C15 11.7 10 12 5 12M11.5 5.2C9.5 7.6 7.2 9.8 4.8 12C7.3 14 9.7 16.3 11.8 18.9"/></svg></a>'


def inline(text):
    text = html.escape(text, quote=False)
    text = re.sub(r'&lt;(https?://([^&]+))&gt;', r'<a href="\1">\2</a>', text)
    text = re.sub(r'&lt;([^&\s]+@[^&\s]+)&gt;', r'<a href="mailto:\1">\1</a>', text)
    text = re.sub(r'\*\*(.+?)\*\*', r'<strong>\1</strong>', text)
    return re.sub(r'`(.+?)`', r'<code>\1</code>', text)


def block(text):
    lines = text.split('\n')
    if lines[0].startswith('- '):
        return '<ul>\n' + '\n'.join(f'<li>{inline(line[2:])}</li>' for line in lines) + '\n</ul>'
    if lines[0].startswith('|'):
        rows = [[cell.strip() for cell in line.strip('|').split('|')] for line in lines[2:]]
        return '<dl>\n' + '\n'.join(f'<div><dt>{inline(a)}</dt><dd>{inline(b)}</dd></div>' for a, b in rows) + '\n</dl>'
    return f'<p>{inline(text)}</p>'


def blocks(text):
    return '\n'.join(block(part) for part in re.split(r'\n{2,}', text.strip()))


def page(path, title, kind, body, robots='all'):
    root = '../' * path.count('/')
    body = body.replace('{root}', root)
    target = ROOT / path
    target.parent.mkdir(exist_ok=True)
    target.write_text(f'''<!doctype html>
<html lang="en">
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="{robots}">
<meta name="theme-color" content="#e7edef">
<title>{title}</title>
<link rel="icon" href="{root}sheep.svg">
<link rel="preload" href="{root}shantell-sans.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{root}style.css">
<main class="{kind}">
{body}
</main>
</html>
''', encoding='utf8', newline='\n')


def policy():
    head, *sections = re.split(r'^## ', (ROOT / 'policy.md').read_text(encoding='utf8'), flags=re.M)
    title, note = head.removeprefix('# ').split('\n', 1)
    out = [f'<header>{BACK}<h1>{title}</h1></header>', f'<div class="note">{blocks(note)}</div>']
    for section in sections:
        name, text = section.split('\n', 1)
        out.append(f'<section>\n<h2>{inline(name)}</h2>\n<div class="card">\n{blocks(text)}\n</div>\n</section>')
    page('privacy/index.html', 'Sheep Sort privacy policy', 'policy', '\n'.join(out))


policy()
page('index.html', 'Sheep Sort: Cozy Farm', 'home', f'''<h1>Sheep Sort</h1>
<p>A small arcade game about sorting sheep. Not out yet.</p>
<a class="button" href="privacy/">{SHEEP}Privacy policy</a>
<a class="mail" href="mailto:sheep.sort@gmail.com">sheep.sort@gmail.com</a>''', robots='noindex')
