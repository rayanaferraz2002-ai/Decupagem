"""Variantes do teste t5 (com música) mudando um fator por vez, para achar o que o Premiere recusa na trilha de áudio.
Uso: python3 -I gerar_testes_audio.py testes_xml/t5_com_musica.xml pasta_saida"""
import sys, os, copy, urllib.parse
import xml.etree.ElementTree as ET
src, out = sys.argv[1:3]; base = ET.parse(src)


def salvar(t, nome):
    t.getroot().find("sequence/name").text += f" - {nome[:3]}"
    open(os.path.join(out, nome), "w", encoding="utf-8").write('<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE xmeml>\n' + ET.tostring(t.getroot(), encoding="unicode"))


def musica(t): return t.getroot().find("sequence/media/audio/track/clipitem")


# a) sem o filtro de volume (Audio Levels)
t = copy.deepcopy(base); c = musica(t)
for f in c.findall("filter"): c.remove(f)
salvar(t, "t5a_sem_volume.xml")
# b) nome de arquivo simples, sem espaço/&/parênteses
t = copy.deepcopy(base); c = musica(t)
c.find("name").text = "musica.mp4"; c.find("file/name").text = "musica.mp4"
c.find("file/pathurl").text = "file://localhost/MIDIA/musica.mp4"; salvar(t, "t5b_nome_simples.xml")
# c) mesmo nome, mas caminho só com espaços codificados (& e parênteses sem código %)
t = copy.deepcopy(base); c = musica(t); pu = c.find("file/pathurl")
pu.text = "file://localhost" + urllib.parse.unquote(pu.text[len("file://localhost"):]).replace(" ", "%20"); salvar(t, "t5c_caminho_sem_codigos.xml")
# d) trilha de áudio no formato completo do Premiere (canais de saída + clipitem sem sourcetrack fora do padrão)
t = copy.deepcopy(base); aud = t.getroot().find("sequence/media/audio")
n = ET.Element("numOutputChannels"); n.text = "2"; aud.insert(0, n)
outs = ET.Element("outputs")
for i in (1, 2):
    g = ET.SubElement(outs, "group"); ET.SubElement(g, "index").text = str(i); ET.SubElement(g, "numchannels").text = "1"
    ET.SubElement(g, "downmix").text = "0"; ch = ET.SubElement(g, "channel"); ET.SubElement(ch, "index").text = str(i)
aud.insert(2, outs)
c = musica(t); fa = c.find("file/media/audio")
st = c.find("sourcetrack"); c.remove(st); c.insert(list(c).index(c.find("file")) + 1, st)
salvar(t, "t5d_formato_premiere.xml")
print("ok", sorted(x for x in os.listdir(out) if x.startswith("t5")))
