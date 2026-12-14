"""Parse the SAE master markdown (Claude Docs export) into a JSON model for the SAE Explorer."""
import json, re, sys


def clean(s):
    s = s.strip()
    s = s.replace('\\[', '[').replace('\\]', ']').replace('\\_', '_').replace('&#91;', '[')
    s = re.sub(r'\*\*(.+?)\*\*', r'\1', s)
    return s


def inline(s):
    """Markdown inline -> limited HTML (links, code, bold, italic), escaping the rest."""
    s = clean(s)
    out, i = [], 0
    tok = re.compile(r'\[([^\]]+)\]\((https?://[^)]+)\)|`([^`]+)`|\*([^*]+)\*')
    for m in tok.finditer(s):
        out.append(esc(s[i:m.start()]))
        if m.group(1):
            out.append('<a href="%s" target="_blank" rel="noopener">%s</a>' % (m.group(2), esc(m.group(1))))
        elif m.group(3):
            out.append('<code>%s</code>' % esc(m.group(3)))
        else:
            out.append('<i>%s</i>' % esc(m.group(4)))
        i = m.end()
    out.append(esc(s[i:]))
    return ''.join(out)


def esc(s):
    return s.replace('&', '&amp;').replace('<', '&lt;').replace('>', '&gt;')


def parse(path):
    lines = open(path, encoding='utf-8').read().split('\n')
    doc = {'title': '', 'sections': []}
    cur = None
    sub = None
    i = 0

    def blocks():
        return (sub if sub is not None else cur)['blocks']

    while i < len(lines):
        ln = lines[i]
        if ln.startswith('# '):
            doc['title'] = clean(ln[2:])
        elif ln.startswith('## '):
            cur = {'title': clean(ln[3:]), 'blocks': [], 'subs': []}
            doc['sections'].append(cur)
            sub = None
        elif ln.startswith('### '):
            sub = {'title': clean(ln[4:]), 'blocks': []}
            cur['subs'].append(sub)
        elif cur is not None and ln.startswith('|'):
            rows = []
            while i < len(lines) and lines[i].startswith('|'):
                cells = [c for c in lines[i].strip().strip('|').split(' | ')]
                cells = [c.strip() for c in lines[i].strip()[1:-1].split('|')]
                if not all(re.fullmatch(r'-+', c) for c in cells):
                    rows.append(cells)
                i += 1
            blocks().append({'t': 'table', 'head': [clean(c) for c in rows[0]],
                             'rows': [[inline(c) for c in r] for r in rows[1:]],
                             'raw': [[clean(c) for c in r] for r in rows[1:]]})
            continue
        elif cur is not None and re.match(r'^(\d+\.|-|\*) ', ln):
            items, ordered = [], bool(re.match(r'^\d+\.', ln))
            while i < len(lines) and re.match(r'^(\d+\.|-|\*) ', lines[i]):
                txt = re.sub(r'^(\d+\.|-|\*) (\[[ x]\] )?', '', lines[i])
                items.append(inline(txt))
                i += 1
            blocks().append({'t': 'ol' if ordered else 'ul', 'items': items})
            continue
        elif cur is not None and ln.strip() and not ln.startswith('&#91;embedded'):
            blocks().append({'t': 'p', 'html': inline(ln), 'raw': clean(ln)})
        i += 1
    return doc


if __name__ == '__main__':
    d = parse(sys.argv[1])
    json.dump(d, open(sys.argv[2], 'w'), indent=1, ensure_ascii=False)
    for s in d['sections']:
        print(s['title'], '|', len(s['blocks']), [x['title'] for x in s['subs']])
