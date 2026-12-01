"""Gera XMLs de teste (do mais simples ao completo) a partir do sequencia.xml, para descobrir qual parte
o Premiere não aceita. Uso: python3 -I gerar_testes_xml.py sequencia.xml pasta_saida
  t1: sequência com 1 clipe, sem efeitos, sem áudio
  t2: 8 trilhas de vídeo, sem efeitos, sem áudio
  t3: t2 + Basic Motion (escala e posição)
  t4: t3 + Crop
  t5: t4 + música (= completo, sem transições)
  t6: completo (com fade de vídeo e cross fade de áudio)"""
import sys, os, copy
import xml.etree.ElementTree as ET
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True)
base = ET.parse(src)


def salvar(tree, nome):
    xml = ET.tostring(tree.getroot(), encoding="unicode")
    open(os.path.join(out, nome), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + xml)


def variante(nome, um_clipe=False, motion=False, crop=False, musica=False, transicoes=False):
    t = copy.deepcopy(base); seq = t.getroot().find("sequence")
    seq.find("name").text += f" - {nome[:2]}"
    vid = seq.find("media/video"); tracks = vid.findall("track")
    if um_clipe:
        for tr in tracks[1:]: vid.remove(tr)
    for tr in vid.findall("track"):
        for c in tr.findall("clipitem"):
            for f in c.findall("filter"):
                eid = f.findtext("effect/effectid")
                if (eid == "basic" and not motion) or (eid == "crop" and not crop): c.remove(f)
        if not transicoes:
            for x in tr.findall("transitionitem"): tr.remove(x)
    if not musica:
        seq.find("media").remove(seq.find("media/audio"))
    elif not transicoes:
        for tr in seq.findall("media/audio/track"):
            for x in tr.findall("transitionitem"): tr.remove(x)
    salvar(t, nome)


variante("t1_um_clipe.xml", um_clipe=True)
variante("t2_oito_trilhas.xml")
variante("t3_com_posicao.xml", motion=True)
variante("t4_com_crop.xml", motion=True, crop=True)
variante("t5_com_musica.xml", motion=True, crop=True, musica=True)
variante("t6_completo.xml", motion=True, crop=True, musica=True, transicoes=True)
print("ok", sorted(os.listdir(out)))
