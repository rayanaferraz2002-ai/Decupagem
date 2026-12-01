"""Valida sequencia.xml do mosaico contra o plano.json.
Uso: python3 -I validar_xml.py sequencia.xml plano.json pasta_originais"""
import sys, os, json
import xml.etree.ElementTree as ET
xp, pp, orig = sys.argv[1:4]; P = json.load(open(pp)); S = P["sequencia"]; E = []
seq = ET.parse(xp).getroot().find("sequence"); DUR = int(seq.findtext("duration"))
sc = seq.find("media/video/format/samplecharacteristics")
if (sc.findtext("width"), sc.findtext("height"), sc.findtext("rate/timebase")) != (str(S["largura"]), str(S["altura"]), str(S["fps"])): E.append("formato difere do plano")
if DUR != S["duracao_f"]: E.append("duração difere")
tr = seq.findall("media/video/track")
if len(tr) != len(P["quadros"]): E.append(f"{len(tr)} trilhas de vídeo, plano tem {len(P['quadros'])} quadros")
cob = set()
for t, q in zip(tr, P["quadros"]):
    c = t.find("clipitem"); s, e, i, o = (int(c.findtext(k)) for k in ("start", "end", "in", "out"))
    vel = q.get("velocidade", 1.0)
    if (s, e) != (0, DUR) or abs((o - i) - DUR * vel) > 1: E.append(f"{q['clipe']}: tempos errados")
    sp = c.findtext("filter/effect[effectid='timeremap']/parameter[parameterid='speed']/value")
    if (vel < 1.0) != (sp is not None) or (sp is not None and abs(float(sp) - vel * 100) > 0.1): E.append(f"{q['clipe']}: velocidade no XML não confere")
    if o > int(c.findtext("duration")): E.append(f"{q['clipe']}: out passa do fim da mídia")
    if c.findtext("file/name") != q["arquivo"] or not os.path.exists(f"{orig}/{q['arquivo']}"): E.append(f"{q['clipe']}: original não encontrado")
    sv = float(c.findtext("filter/effect[effectid='basic']/parameter[parameterid='scale']/value"))
    cl = float(c.findtext("filter/effect[effectid='crop']/parameter[parameterid='left']/value")); cr = float(c.findtext("filter/effect[effectid='crop']/parameter[parameterid='right']/value"))
    vis_w = q["src"]["w"] * (1 - (cl + cr) / 100) * sv / 100; vis_h = q["src"]["h"] * sv / 100
    if abs(vis_w - q["w"]) > 1 or abs(vis_h - q["h"]) > 1: E.append(f"{q['clipe']}: tamanho visível {vis_w:.0f}x{vis_h:.0f} != quadro {q['w']}x{q['h']}")
    cob.add((q["x"], q["y"]))
if len(cob) != len(P["quadros"]): E.append("quadros sobrepostos")
if sum(q["w"] * q["h"] for q in P["quadros"]) != S["largura"] * S["altura"]: E.append("a grade não cobre a tela inteira")
aud = seq.findall("media/audio/track/clipitem")
esp = 1 + len((P.get("ambiente") or {}).get("clipes", [])) + (1 if P.get("sfx") else 0)
if len(aud) != esp: E.append(f"{len(aud)} clipes de áudio, esperado {esp} (música + ambiente + efeitos)")
for c in aud:
    if int(c.findtext("end")) != DUR: E.append(f"áudio {c.findtext('name')} não cobre a sequência")
    if any(ch in c.findtext("file/name") for ch in "&()"): E.append(f"nome de arquivo com & ou parênteses: {c.findtext('file/name')}")
msg = "OTIO não instalado"
try:
    import opentimelineio as otio
    tl = otio.adapters.read_from_file(xp, adapter_name="fcp_xml")
    nv = sum(len([c for c in t if isinstance(c, otio.schema.Clip)]) for t in tl.tracks if t.kind == "Video")
    msg = f"OTIO leu: {len(tl.tracks)} trilhas, {nv} clipes de vídeo, {tl.duration().to_frames()} q @ {tl.duration().rate}"
    if nv != len(P["quadros"]): E.append("OTIO: contagem difere")
except ImportError: pass
except Exception as ex: E.append(f"OTIO falhou: {ex}")
print(msg); print("VALIDO" if not E else "ERROS:\n- " + "\n- ".join(E)); sys.exit(1 if E else 0)
