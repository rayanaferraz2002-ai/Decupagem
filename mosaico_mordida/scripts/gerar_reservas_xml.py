"""Versões de reserva do sequencia.xml, caso o Premiere recuse algum recurso novo:
  sequencia_sem_camera_lenta.xml: sem o filtro Time Remap (clipes lentos ficam mais curtos na timeline; aplicar a velocidade à mão, ver checklist)
  sequencia_so_musica.xml: sem as trilhas de ambiente e efeitos (importe sfx_mordidas.wav à mão)
Uso: python3 -I gerar_reservas_xml.py sequencia.xml pasta_saida"""
import sys, os, copy
import xml.etree.ElementTree as ET
src, out = sys.argv[1:3]; base = ET.parse(src)


def salvar(t, nome):
    open(os.path.join(out, nome), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(t.getroot(), encoding="unicode"))


t = copy.deepcopy(base)
for c in t.getroot().iter("clipitem"):
    for f in c.findall("filter"):
        if f.findtext("effect/effectid") == "timeremap":
            c.remove(f); dur_src = int(c.findtext("out")) - int(c.findtext("in"))
            c.find("end").text = str(int(c.findtext("start")) + dur_src)  # 100%: ocupa só o trecho do original
salvar(t, "sequencia_sem_camera_lenta.xml")
t = copy.deepcopy(base); aud = t.getroot().find("sequence/media/audio")
for tr in aud.findall("track")[1:]: aud.remove(tr)
salvar(t, "sequencia_so_musica.xml")
print("ok")
