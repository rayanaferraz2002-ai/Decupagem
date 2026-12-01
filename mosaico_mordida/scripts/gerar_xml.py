"""sequencia.xml (FCP7 xmeml v4) do mosaico: uma trilha de vídeo por quadro (V1..Vn), cada clipe com
Basic Motion (Scale + Center) e Crop (Left/Right); música na A1 com Cross Fade no fim e fade para preto no V1.
Uso: python3 -I gerar_xml.py plano.json pasta_originais musica.mp4 saida.xml [--base "/pasta/no/seu/computador"]
Center: deslocamento do centro do quadro em relação ao centro da sequência, em fração da largura/altura do
ARQUIVO ORIGINAL (é assim que o Premiere lê; conferido na importação). O nome da música vai "seguro" (sem &, espaços,
parênteses), porque o Premiere recusa a importação com esses caracteres: renomeie o arquivo ou reconecte no Link Media."""
import json, os, subprocess, sys, urllib.parse
import xml.etree.ElementTree as ET
from xml.dom import minidom
a = sys.argv[1:]; base = None
if "--base" in a: i = a.index("--base"); base = a[i + 1]; del a[i:i + 2]
P = json.load(open(a[0])); orig, musica, saida = a[1:4]
S = P["sequencia"]; FPS = S["fps"]; DUR = S["duracao_f"]; W, H = S["largura"], S["altura"]


def nome_seguro(n):
    """o Premiere recusa o XML com '&' e parênteses no nome do arquivo (testado): 'Chic & Sweet (Instrumental).mp4' -> 'Chic_Sweet_Instrumental.mp4'"""
    import re
    b, e = os.path.splitext(n)
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9._-]+", "_", b)).strip("_") + e


def url(n): return "file://localhost" + urllib.parse.quote(os.path.join(base or "/MIDIA", n))


def sub(p, t, x=None, **k):
    e = ET.SubElement(p, t, {a: str(b) for a, b in k.items()})
    if x is not None: e.text = str(x)
    return e


def rate(p, tb, ntsc=False): r = sub(p, "rate"); sub(r, "timebase", tb); sub(r, "ntsc", "TRUE" if ntsc else "FALSE")


def efeito(ci, nome, eid, params):
    e = sub(sub(ci, "filter"), "effect"); sub(e, "name", nome); sub(e, "effectid", eid); sub(e, "effectcategory", "motion")
    sub(e, "effecttype", "motion"); sub(e, "mediatype", "video")
    for pid, val, mn, mx in params:
        pr = sub(e, "parameter"); sub(pr, "parameterid", pid); sub(pr, "name", pid.capitalize())
        if isinstance(val, tuple):
            v = sub(pr, "value"); sub(v, "horiz", round(val[0], 6)); sub(v, "vert", round(val[1], 6))
        else:
            sub(pr, "valuemin", mn); sub(pr, "valuemax", mx); sub(pr, "value", round(val, 4))


import uuid
x = ET.Element("xmeml", version="4"); seq = sub(x, "sequence", id="sequence-1")
sub(seq, "uuid", str(uuid.uuid5(uuid.NAMESPACE_URL, S["nome"]))); sub(seq, "name", S["nome"])
sub(seq, "duration", DUR); rate(seq, FPS)
tc = sub(seq, "timecode"); rate(tc, FPS); sub(tc, "string", "00:00:00:00"); sub(tc, "frame", 0); sub(tc, "displayformat", "NDF")
med = sub(seq, "media"); vid = sub(med, "video"); sc = sub(sub(vid, "format"), "samplecharacteristics")
rate(sc, FPS); sub(sc, "width", W); sub(sc, "height", H); sub(sc, "anamorphic", "FALSE"); sub(sc, "pixelaspectratio", "square"); sub(sc, "fielddominance", "none")
for q in P["quadros"]:
    t = sub(vid, "track"); s = q["src"]; num, den = map(int, s["fps"].split("/"))
    ci = sub(t, "clipitem", id=f"clipitem-{q['n']}"); sub(ci, "masterclipid", f"masterclip-{q['n']}")
    sub(ci, "name", q["arquivo"]); sub(ci, "enabled", "TRUE")
    sub(ci, "duration", round(s["duracao"] * FPS)); rate(ci, FPS); sub(ci, "start", 0); sub(ci, "end", DUR)
    i0 = round(q["in_s"] * FPS); sub(ci, "in", i0); sub(ci, "out", i0 + DUR)
    sub(ci, "alphatype", "none"); sub(ci, "pixelaspectratio", "square"); sub(ci, "anamorphic", "FALSE")
    f = sub(ci, "file", id=f"file-{q['n']}"); sub(f, "name", q["arquivo"]); sub(f, "pathurl", url(q["arquivo"]))
    rate(f, round(num / den), den == 1001); sub(f, "duration", round(s["duracao"] * num / den))
    ft = sub(f, "timecode"); rate(ft, round(num / den), den == 1001); sub(ft, "string", "00:00:00:00"); sub(ft, "frame", 0); sub(ft, "displayformat", "NDF")
    fm = sub(f, "media"); fs = sub(sub(fm, "video"), "samplecharacteristics"); rate(fs, round(num / den), den == 1001)
    sub(fs, "width", s["w"]); sub(fs, "height", s["h"]); sub(fs, "anamorphic", "FALSE"); sub(fs, "pixelaspectratio", "square"); sub(fs, "fielddominance", "none")
    fa = sub(fm, "audio"); fas = sub(fa, "samplecharacteristics"); sub(fas, "depth", 16); sub(fas, "samplerate", 48000); sub(fa, "channelcount", 2)
    # Center: o Premiere lê o deslocamento como fração do tamanho do ORIGINAL (1920x1080), não da sequência
    # (medido na importação real: horiz -0,25 virou -480 px = -0,25 x 1920)
    cx = (q["x"] + q["w"] / 2 - W / 2) / s["w"]; cy = (q["y"] + q["h"] / 2 - H / 2) / s["h"]
    efeito(ci, "Basic Motion", "basic", [("scale", 100 * q["escala"], 0, 1000), ("center", (cx, cy), 0, 0), ("rotation", 0, -8640, 8640)])
    efeito(ci, "Crop", "crop", [("left", q["crop_esq_pct"], 0, 100), ("right", q["crop_dir_pct"], 0, 100), ("top", 0, 0, 100), ("bottom", 0, 0, 100)])
    if q["n"] == 1:  # fade para preto no fim (aplicar igual nas demais trilhas: ver checklist)
        tr = sub(t, "transitionitem"); fv = round(P["fade_video_s"] * FPS)
        sub(tr, "start", DUR - fv); sub(tr, "end", DUR); sub(tr, "alignment", "end-black"); rate(tr, FPS)
        e = sub(tr, "effect"); sub(e, "name", "Cross Dissolve"); sub(e, "effectid", "Cross Dissolve"); sub(e, "effectcategory", "Dissolve")
        sub(e, "effecttype", "transition"); sub(e, "mediatype", "video")
    sub(t, "enabled", "TRUE"); sub(t, "locked", "FALSE")
M = P["musica"]; md = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", musica],
                                                     capture_output=True, text=True).stdout)["format"]["duration"])
aud = sub(med, "audio"); asc = sub(sub(aud, "format"), "samplecharacteristics"); sub(asc, "depth", 16); sub(asc, "samplerate", 48000)
at = sub(aud, "track"); mn = nome_seguro(os.path.basename(musica)); ci = sub(at, "clipitem", id="clipitem-musica"); sub(ci, "masterclipid", "masterclip-musica")
sub(ci, "name", mn); sub(ci, "enabled", "TRUE"); sub(ci, "duration", round(md * FPS)); rate(ci, FPS); sub(ci, "start", 0); sub(ci, "end", DUR)
mi = round(M["in_s"] * FPS); sub(ci, "in", mi); sub(ci, "out", mi + DUR)
f = sub(ci, "file", id="file-musica"); sub(f, "name", mn); sub(f, "pathurl", url(mn)); rate(f, FPS); sub(f, "duration", round(md * FPS))
fa = sub(sub(f, "media"), "audio"); s2 = sub(fa, "samplecharacteristics"); sub(s2, "depth", 16); sub(s2, "samplerate", 48000); sub(fa, "channelcount", 2)
st = sub(ci, "sourcetrack"); sub(st, "mediatype", "audio"); sub(st, "trackindex", 1)
e = sub(sub(ci, "filter"), "effect"); sub(e, "name", "Audio Levels"); sub(e, "effectid", "audiolevels"); sub(e, "effectcategory", "audiolevels")
sub(e, "effecttype", "audiolevels"); sub(e, "mediatype", "audio"); pr = sub(e, "parameter"); sub(pr, "parameterid", "level"); sub(pr, "name", "Level")
sub(pr, "valuemin", 0); sub(pr, "valuemax", 3.98109); sub(pr, "value", round(10 ** (M["volume_db"] / 20), 5))
tr = sub(at, "transitionitem"); fo = round(M["fade_out_s"] * FPS); sub(tr, "start", DUR - fo); sub(tr, "end", DUR); sub(tr, "alignment", "end"); rate(tr, FPS)
e = sub(tr, "effect"); sub(e, "name", "Cross Fade (+3dB)"); sub(e, "effectid", "Cross Fade (+3dB)"); sub(e, "effectcategory", "Dissolve")
sub(e, "effecttype", "transition"); sub(e, "mediatype", "audio")
sub(at, "enabled", "TRUE"); sub(at, "locked", "FALSE")
xml = minidom.parseString(ET.tostring(x, encoding="utf-8")).toprettyxml(indent="  ", encoding="UTF-8").decode()
open(saida, "w", encoding="utf-8").write(xml.replace('<?xml version="1.0" encoding="UTF-8"?>', '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>', 1))
print("ok", saida, len(P["quadros"]), "trilhas de vídeo,", DUR, "quadros")
