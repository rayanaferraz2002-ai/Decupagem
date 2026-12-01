"""sequencia.xml (FCP7 xmeml v4) do Reel: V1 com os planos (fusões Cross Dissolve onde marcado, fade p/ preto no fim),
A1 música (Cross Fade no fim). Clipes horizontais: Scale = largura da sequência / 1920. Clipes gravados em pé:
Rotation ±90, Scale = largura / 1080 e Center vertical para mostrar a faixa escolhida (y_centro).
Center em fração do tamanho do ORIGINAL (como o Premiere lê; medido no projeto do mosaico).
Nome da música sem &/espaços/parênteses (o Premiere recusou importar com eles).
Uso: python3 -I gerar_xml.py plano.json pasta_originais musica.mp4 saida.xml [--base "/pasta/no/seu/computador"]"""
import json, os, re, subprocess, sys, urllib.parse, uuid
import xml.etree.ElementTree as ET
from xml.dom import minidom
a = sys.argv[1:]; base = None
if "--base" in a: i = a.index("--base"); base = a[i + 1]; del a[i:i + 2]
P = json.load(open(a[0])); orig, musica, saida = a[1:4]
S = P["sequencia"]; FPS = S["fps"]; DUR = S["duracao_f"]; W, H = S["largura"], S["altura"]; DF = P["dissolve_f"]


def seguro(n): b, e = os.path.splitext(n); return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9._-]+", "_", b)).strip("_") + e


def url(n): return "file://localhost" + urllib.parse.quote(os.path.join(base or "/MIDIA", n))


def sub(p, t, x=None, **k):
    e = ET.SubElement(p, t, {a: str(b) for a, b in k.items()})
    if x is not None: e.text = str(x)
    return e


def rate(p, tb, ntsc=False): r = sub(p, "rate"); sub(r, "timebase", tb); sub(r, "ntsc", "TRUE" if ntsc else "FALSE")


def trans(tr, ini, fim, alin, media="video", nome="Cross Dissolve"):
    t = sub(tr, "transitionitem"); sub(t, "start", ini); sub(t, "end", fim); sub(t, "alignment", alin); rate(t, FPS)
    e = sub(t, "effect"); sub(e, "name", nome); sub(e, "effectid", nome); sub(e, "effectcategory", "Dissolve")
    sub(e, "effecttype", "transition"); sub(e, "mediatype", media)


x = ET.Element("xmeml", version="4"); seq = sub(x, "sequence", id="sequence-1")
sub(seq, "uuid", str(uuid.uuid5(uuid.NAMESPACE_URL, S["nome"]))); sub(seq, "name", S["nome"]); sub(seq, "duration", DUR); rate(seq, FPS)
tc = sub(seq, "timecode"); rate(tc, FPS); sub(tc, "string", "00:00:00:00"); sub(tc, "frame", 0); sub(tc, "displayformat", "NDF")
med = sub(seq, "media"); vid = sub(med, "video"); sc = sub(sub(vid, "format"), "samplecharacteristics")
rate(sc, FPS); sub(sc, "width", W); sub(sc, "height", H); sub(sc, "anamorphic", "FALSE"); sub(sc, "pixelaspectratio", "square"); sub(sc, "fielddominance", "none")
vt = sub(vid, "track"); usados = set()
for p in P["planos"]:
    s = p["src"]; num, den = map(int, s["fps"].split("/")); sw, sh_ = s["w"], s["h"]
    if p["transicao_entrada"] == "dissolve": trans(vt, p["timeline_in_f"] - DF // 2, p["timeline_in_f"] + DF // 2, "center")
    ci = sub(vt, "clipitem", id=f"clipitem-{p['n']}"); sub(ci, "masterclipid", f"masterclip-{p['clipe']}")
    sub(ci, "name", p["arquivo"]); sub(ci, "enabled", "TRUE"); sub(ci, "duration", round(s["dur"] * FPS)); rate(ci, FPS)
    sub(ci, "start", p["timeline_in_f"]); sub(ci, "end", p["timeline_out_f"])
    i0 = round(p["in_s"] * FPS); sub(ci, "in", i0); sub(ci, "out", i0 + p["timeline_out_f"] - p["timeline_in_f"])
    sub(ci, "alphatype", "none"); sub(ci, "pixelaspectratio", "square"); sub(ci, "anamorphic", "FALSE")
    fid = f"file-{p['clipe']}"
    if fid in usados: sub(ci, "file", id=fid)
    else:
        usados.add(fid); f = sub(ci, "file", id=fid); sub(f, "name", p["arquivo"]); sub(f, "pathurl", url(p["arquivo"]))
        rate(f, round(num / den), den == 1001); sub(f, "duration", round(s["dur"] * num / den))
        ft = sub(f, "timecode"); rate(ft, round(num / den), den == 1001); sub(ft, "string", "00:00:00:00"); sub(ft, "frame", 0); sub(ft, "displayformat", "NDF")
        fm = sub(f, "media"); fs = sub(sub(fm, "video"), "samplecharacteristics"); rate(fs, round(num / den), den == 1001)
        sub(fs, "width", sw); sub(fs, "height", sh_); sub(fs, "anamorphic", "FALSE"); sub(fs, "pixelaspectratio", "square"); sub(fs, "fielddominance", "none")
        fa = sub(fm, "audio"); fas = sub(fa, "samplecharacteristics"); sub(fas, "depth", 16); sub(fas, "samplerate", 48000); sub(fa, "channelcount", 2)
    em_pe = p["rotacao"] in ("cw", "ccw")
    escala = 100 * W / (sh_ if em_pe else sw)
    dy = -(p["y_centro"] - 0.5) * sw * escala / 100 if em_pe else 0.0   # px na sequência (altura girada = sw)
    e = sub(sub(ci, "filter"), "effect"); sub(e, "name", "Basic Motion"); sub(e, "effectid", "basic"); sub(e, "effectcategory", "motion")
    sub(e, "effecttype", "motion"); sub(e, "mediatype", "video")
    for pid, val in (("scale", round(escala, 4)), ("rotation", 90 if p["rotacao"] == "cw" else (-90 if p["rotacao"] == "ccw" else 0))):
        pr = sub(e, "parameter"); sub(pr, "parameterid", pid); sub(pr, "name", pid.capitalize())
        sub(pr, "valuemin", 0 if pid == "scale" else -8640); sub(pr, "valuemax", 1000 if pid == "scale" else 8640); sub(pr, "value", val)
    pr = sub(e, "parameter"); sub(pr, "parameterid", "center"); sub(pr, "name", "Center")
    v = sub(pr, "value"); sub(v, "horiz", 0); sub(v, "vert", round(dy / sh_, 6))
    p["_position_px"] = (W / 2, H / 2 + dy)
    if p.get("fade_out"): trans(vt, p["timeline_out_f"] - P["fade_video_f"], p["timeline_out_f"], "end-black")
sub(vt, "enabled", "TRUE"); sub(vt, "locked", "FALSE")
M = P["musica"]; md = float(json.loads(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "json", musica],
                                                     capture_output=True, text=True).stdout)["format"]["duration"])
aud = sub(med, "audio"); asc = sub(sub(aud, "format"), "samplecharacteristics"); sub(asc, "depth", 16); sub(asc, "samplerate", 48000)
at = sub(aud, "track"); mn = seguro(os.path.basename(musica)); ci = sub(at, "clipitem", id="clipitem-musica"); sub(ci, "masterclipid", "masterclip-musica")
sub(ci, "name", mn); sub(ci, "enabled", "TRUE"); sub(ci, "duration", round(md * FPS)); rate(ci, FPS); sub(ci, "start", 0); sub(ci, "end", DUR)
mi = round(M["in_s"] * FPS); sub(ci, "in", mi); sub(ci, "out", mi + DUR)
f = sub(ci, "file", id="file-musica"); sub(f, "name", mn); sub(f, "pathurl", url(mn)); rate(f, FPS); sub(f, "duration", round(md * FPS))
fa = sub(sub(f, "media"), "audio"); s2 = sub(fa, "samplecharacteristics"); sub(s2, "depth", 16); sub(s2, "samplerate", 48000); sub(fa, "channelcount", 2)
st = sub(ci, "sourcetrack"); sub(st, "mediatype", "audio"); sub(st, "trackindex", 1)
e = sub(sub(ci, "filter"), "effect"); sub(e, "name", "Audio Levels"); sub(e, "effectid", "audiolevels"); sub(e, "effectcategory", "audiolevels")
sub(e, "effecttype", "audiolevels"); sub(e, "mediatype", "audio"); pr = sub(e, "parameter"); sub(pr, "parameterid", "level"); sub(pr, "name", "Level")
sub(pr, "valuemin", 0); sub(pr, "valuemax", 3.98109); sub(pr, "value", round(10 ** (M["volume_fala_db"] / 20), 5))
trans(at, DUR - round(M["fade_out_s"] * FPS), DUR, "end", "audio", "Cross Fade (+3dB)")
sub(at, "enabled", "TRUE"); sub(at, "locked", "FALSE")
xml = minidom.parseString(ET.tostring(x, encoding="utf-8")).toprettyxml(indent="  ", encoding="UTF-8").decode()
open(saida, "w", encoding="utf-8").write(xml.replace('<?xml version="1.0" encoding="UTF-8"?>', '<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>', 1))
json.dump({p["n"]: p["_position_px"] for p in P["planos"]}, open(os.path.join(os.path.dirname(os.path.abspath(saida)), "posicoes_premiere.json"), "w"))
print("ok", saida, len(P["planos"]), "planos,", DUR, "quadros; música como", mn)
