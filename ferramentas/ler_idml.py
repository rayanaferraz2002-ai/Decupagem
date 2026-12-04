"""Lê um IDML e lista, por página: mestre, quadros (mm, coords da página), tipo, estilo, texto, vínculo, rotação, camada."""
import sys, re, zipfile, math, xml.etree.ElementTree as ET
PT = 25.4 / 72
z = zipfile.ZipFile(sys.argv[1])
dm = ET.fromstring(z.read('designmap.xml'))
camadas = {l.get('Self'): l.get('Name') for l in dm.iter('Layer')}
def mat(s): a = list(map(float, s.split())); return a
def mul(A, B):  # A∘B (aplica B depois A)  [a b c d e f]
    a, b, c, d, e, f = A; g, h, i, j, k, l = B
    return [a*g + b*i, a*h + b*j, c*g + d*i, c*h + d*j, e*g + f*i + k, e*h + f*j + l]
def ap(M, x, y): return (M[0]*x + M[2]*y + M[4], M[1]*x + M[3]*y + M[5])
stories = {}
for n in z.namelist():
    if n.startswith('Stories/'):
        r = ET.fromstring(z.read(n))
        for st in r.iter('Story'):
            partes = []
            for psr in st.iter('ParagraphStyleRange'):
                ps = psr.get('AppliedParagraphStyle', '').replace('ParagraphStyle/', '')
                txt = ''.join((c.text or '') for c in psr.iter('Content'))
                csr = [ (c.get('AppliedCharacterStyle','').replace('CharacterStyle/',''), c.get('PointSize'), c.get('Leading'), c.get('AppliedFont'), c.get('FillColor')) for c in psr.iter('CharacterStyleRange') if any(c.get(k) for k in ('PointSize','Leading','AppliedFont','FillColor'))]
                partes.append((ps, txt[:70], csr[:2]))
            stories[st.get('Self')] = partes
def bounds(el, M):
    pts = [tuple(map(float, p.get('Anchor').split())) for p in el.iter('PathPointType')]
    T = mul(mat(el.get('ItemTransform', '1 0 0 1 0 0')), M)
    q = [ap(T, x, y) for x, y in pts]
    xs = [p[0] for p in q]; ys = [p[1] for p in q]
    rot = math.degrees(math.atan2(T[1], T[0]))
    return min(xs), min(ys), max(xs), max(ys), rot
def walk(el, M, out):
    for ch in el:
        tag = ch.tag
        if tag in ('TextFrame', 'Rectangle', 'Polygon', 'Oval', 'GraphicLine'):
            x0, y0, x1, y1, rot = bounds(ch, M)
            info = {'tag': tag, 'b': (x0, y0, x1, y1), 'rot': rot, 'layer': camadas.get(ch.get('ItemLayer'), ch.get('ItemLayer')),
                    'fill': ch.get('FillColor'), 'stroke': ch.get('StrokeColor'), 'sw': ch.get('StrokeWeight')}
            if tag == 'TextFrame': info['story'] = ch.get('ParentStory'); info['prev'] = ch.get('PreviousTextFrame')
            lk = ch.find('.//Link')
            if lk is not None: info['link'] = lk.get('LinkResourceURI')
            bl = ch.find('.//BlendingSetting')
            if bl is not None and bl.get('BlendMode'): info['blend'] = bl.get('BlendMode')
            op = ch.find('.//TransparencySetting/BlendingSetting')
            out.append(info)
        elif tag == 'Group':
            walk(ch, mul(mat(ch.get('ItemTransform', '1 0 0 1 0 0')), M), out)
def pagina_de(cx, pages):
    for p in pages:
        if p['x0'] - 20 <= cx <= p['x1'] + 20: return p
    return pages[0]
def spread_info(path, master=False):
    r = ET.fromstring(z.read(path))
    sp = r.find('MasterSpread' if master else 'Spread')
    pages = []
    for p in sp.findall('Page'):
        T = mat(p.get('ItemTransform')); gb = list(map(float, p.get('GeometricBounds').split()))
        x0, y0 = ap(T, gb[1], gb[0]); x1, y1 = ap(T, gb[3], gb[2])
        mp = p.find('MarginPreference')
        pages.append({'name': p.get('Name'), 'master': p.get('AppliedMaster'), 'x0': x0, 'y0': y0, 'x1': x1, 'y1': y1,
                      'marg': {k: round(float(mp.get(k)) * PT, 1) for k in ('Top', 'Bottom', 'Left', 'Right')} if mp is not None else None})
    items = []; walk(sp, [1, 0, 0, 1, 0, 0], items)
    return sp, pages, items
mestres = {}
for n in z.namelist():
    if n.startswith('MasterSpreads/'):
        r = ET.fromstring(z.read(n)); m = r.find('MasterSpread'); mestres[m.get('Self')] = m.get('Name')
modo = sys.argv[2] if len(sys.argv) > 2 else 'spreads'
fontes = []
if modo == 'masters':
    fontes = [n for n in z.namelist() if n.startswith('MasterSpreads/')]
else:
    fontes = [s.get('src') for s in dm.iter('{http://ns.adobe.com/AdobeInDesign/idml/1.0/packaging}Spread')]
for src in fontes:
    sp, pages, items = spread_info(src, master=(modo == 'masters'))
    print('=' * 8, src, sp.get('Name', ''))
    for p in pages:
        print(f"  PÁG {p['name']}  mestre={mestres.get(p['master'], p['master'])}  marg={p['marg']}")
    for it in items:
        x0, y0, x1, y1 = it['b']; p = pagina_de((x0 + x1) / 2, pages)
        bx = [round((x0 - p['x0']) * PT, 1), round((y0 - p['y0']) * PT, 1), round((x1 - p['x0']) * PT, 1), round((y1 - p['y0']) * PT, 1)]
        s = f"   [{p['name']}] {it['tag']:<9} {bx} L={it['layer']}"
        if abs(it['rot']) > 0.05: s += f" rot={it['rot']:.1f}"
        if it.get('fill') not in (None, 'Swatch/None'): s += f" fill={it['fill']}"
        if it.get('stroke') not in (None, 'Swatch/None') and it.get('sw') not in (None, '0'): s += f" stroke={it['stroke']}/{it['sw']}"
        if it.get('link'): s += f" link={it['link'].split('/')[-1]}"
        if it.get('blend'): s += f" blend={it['blend']}"
        if it.get('story'):
            s += f" prev={it['prev']}" if it.get('prev') not in (None, 'n') else ''
            for ps, txt, csr in stories.get(it['story'], [])[:4]:
                s += f"\n        · {ps}: {txt!r}" + (f" {csr}" if csr else '')
        print(s)
