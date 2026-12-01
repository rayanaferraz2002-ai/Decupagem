"""Valida sequencia.xml do Reel contra o plano.json.
Uso: python3 -I validar_xml.py sequencia.xml plano.json pasta_originais
Checa: bem formado; formato da sequência; V1 contígua e igual ao plano; in/out dentro da mídia; folga de mídia para cada
fusão; originais existem pelo nome; música cobre a sequência; nenhum nome com &/parênteses; leitura via OpenTimelineIO."""
import sys, os, json
import xml.etree.ElementTree as ET
xp, pp, orig = sys.argv[1:4]; P = json.load(open(pp)); S = P["sequencia"]; E = []; DF = P["dissolve_f"]
seq = ET.parse(xp).getroot().find("sequence"); DUR = int(seq.findtext("duration"))
sc = seq.find("media/video/format/samplecharacteristics")
if (sc.findtext("width"), sc.findtext("height"), sc.findtext("rate/timebase")) != (str(S["largura"]), str(S["altura"]), str(S["fps"])): E.append("formato difere do plano")
nomes = {f.get("id"): f.findtext("name") for f in seq.iter("file") if f.findtext("name")}
V = seq.findall("media/video/track/clipitem"); pos = 0
if len(V) != len(P["planos"]): E.append("nº de clipes difere")
for c, p in zip(V, P["planos"]):
    s, e, i, o = (int(c.findtext(k)) for k in ("start", "end", "in", "out"))
    if s != pos or (s, e) != (p["timeline_in_f"], p["timeline_out_f"]) or e - s != o - i: E.append(f"{c.get('id')}: tempos inconsistentes")
    dur = int(c.findtext("duration"))
    if i < 0 or o > dur: E.append(f"{c.get('id')}: in/out fora da mídia")
    if p["transicao_entrada"] == "dissolve" and i - DF // 2 < 0: E.append(f"{c.get('id')}: sem folga antes para a fusão")
    k = P["planos"].index(p)
    if k + 1 < len(P["planos"]) and P["planos"][k + 1]["transicao_entrada"] == "dissolve" and o + DF // 2 > dur: E.append(f"{c.get('id')}: sem folga depois para a fusão")
    n = nomes.get(c.find("file").get("id"))
    if n != p["arquivo"] or not os.path.exists(os.path.join(orig, n)): E.append(f"{c.get('id')}: original não encontrado")
    pos = e
if pos != DUR: E.append("V1 não cobre a sequência")
A = seq.findall("media/audio/track/clipitem")
if len(A) != 1 or int(A[0].findtext("end")) != DUR: E.append("música não cobre a sequência")
for c in seq.iter("file"):
    if c.findtext("name") and any(ch in c.findtext("name") for ch in "&()"): E.append(f"nome com & ou parênteses: {c.findtext('name')}")
msg = "OTIO não instalado"
try:
    import opentimelineio as otio
    tl = otio.adapters.read_from_file(xp, adapter_name="fcp_xml")
    nv = sum(len([c for c in t if isinstance(c, otio.schema.Clip)]) for t in tl.tracks if t.kind == "Video")
    msg = f"OTIO leu: {len(tl.tracks)} trilhas, {nv} clipes de vídeo, {tl.duration().to_frames()} q @ {tl.duration().rate}"
    if nv != len(P["planos"]): E.append("OTIO: contagem difere")
except ImportError: pass
except Exception as ex: E.append(f"OTIO falhou: {ex}")
print(msg); print("VALIDO" if not E else "ERROS:\n- " + "\n- ".join(E)); sys.exit(1 if E else 0)
