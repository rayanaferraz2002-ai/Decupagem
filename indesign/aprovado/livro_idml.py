"""Etapa 3 — UM IDML editável do livro inteiro (236 pp.), a partir dos IDMLs dos cadernos e do IDML aprovado do Arte.

* Base: IDML aprovado dela (estilos, cores, mestres, camadas). Estilos = os do IDML da Direção (Texto 14/16,33 Regular).
* Cadernos novos: spreads e stories dos IDMLs em saida/ (IDs renomeados por caderno para não colidir).
* Arte: os spreads e stories DELA, intactos; a página 221 (paridade) entra no último spread dela, à direita.
* Uma seção só, numeração automática a partir de 1; 234–236 em branco (múltiplo de 4).
* Vínculos novos: uma pasta só, Pasta Melchior_Livro/Links (copiada para o pacote). Os vínculos do Arte e dos
  fundos continuam apontando para os arquivos dela.
Saída: saida/Melchior_Livro_InDesign.zip (fora do git). Uso: python3 indesign/aprovado/livro_idml.py
"""
import json
import pathlib
import re
import shutil
import sys
import zipfile

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import livro as L  # noqa: E402

RAIZ = L.RAIZ
W, H = L.W, L.H
URI = "file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Livro/Links/"
CAD = [("Direcao", "direcao", "D"), ("Assistencia", "assistencia", "A"), ("Fotografia", "fotografia", "F"),
       ("Producao", "producao", "P"), ("ARTE", None, None), ("Som", "som", "S"), ("Montagem", "montagem", "M")]
dela = zipfile.ZipFile(L.APROV_IDML)
dm_dela = dela.read("designmap.xml").decode("utf-8")
spreads, stories = [], {}          # spreads: [(nome, xml)], stories: nome -> xml
ID = re.compile(r'(?<=[" ])([a-z]{1,3})mz(\d+)(?=[" ])')


def renomeia(txt, tag):
    return ID.sub(lambda m: f"{m.group(1)}mz{tag}{m.group(2)}", txt)


for arq, pasta, tag in CAD:
    if arq == "ARTE":
        for src in re.findall(r'<idPkg:Spread src="([^"]+)"', dm_dela):
            spreads.append((src, dela.read(src).decode("utf-8")))
        for nm in dela.namelist():
            if nm.startswith("Stories/"):
                stories[nm] = dela.read(nm).decode("utf-8")
        continue
    z = zipfile.ZipFile(RAIZ / f"saida/Melchior_{arq}.idml")
    dm = z.read("designmap.xml").decode("utf-8")
    uri_antiga = f"file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_{arq}/Links/"   # a de cada script
    for src in re.findall(r'<idPkg:Spread src="([^"]+)"', dm):
        x = renomeia(z.read(src).decode("utf-8"), tag)
        x = x.replace(uri_antiga, URI)
        spreads.append((renomeia(f' {src} ', tag).strip().replace("Spread_", f"Spread_{tag}_"), x))
    for nm in z.namelist():
        if nm.startswith("Stories/Story_") and "mz" in nm:
            stories[f"Stories/Story_{renomeia(' ' + nm[14:-4] + ' ', tag).strip()}.xml"] = renomeia(z.read(nm).decode("utf-8"), tag)
    if arq == "Producao":   # depois do Arte vem a paridade (dentro do último spread dela)
        pass

# página 221 (paridade): à direita no último spread dela (224 = 220 do livro, página E sozinha)
i_arte_fim = max(k for k, (s, _) in enumerate(spreads) if s == re.findall(r'<idPkg:Spread src="([^"]+)"', dm_dela)[-1])
nome, x = spreads[i_arte_fim]
secao = re.search(r'<Section Self="([^"]+)"', dm_dela).group(1)
mestre_a = re.search(r'Self="([^"]+)"[^>]*NamePrefix="A" BaseName="Claro"', "".join(
    dela.read(n).decode("utf-8") for n in dela.namelist() if n.startswith("MasterSpreads/"))).group(1)
pg221 = (f'<Page Self="pgmzZ221" Name="221" AppliedAlternateLayout="{secao}" AppliedMaster="{mestre_a}" '
         f'GeometricBounds="0 0 {L.fx(H)} {L.fx(W)}" ItemTransform="1 0 0 1 0 {L.fx(-H / 2)}" OverrideList="" '
         'MasterPageTransform="1 0 0 1 0 0"><MarginPreference ColumnCount="1" ColumnGutter="12" '
         f'Top="{L.fx(21.1 * L.MM)}" Bottom="{L.fx(22.8 * L.MM)}" Left="{L.fx(24.9 * L.MM)}" Right="{L.fx(15.0 * L.MM)}"/></Page>')
assert 'PageCount="1"' in x
fim_pag = x.index("</Page>", x.index("<Page ")) + len("</Page>")
x = x[:fim_pag] + pg221 + x[fim_pag:]
spreads[i_arte_fim] = (nome, x.replace('PageCount="1"', 'PageCount="2"', 1))

# páginas finais em branco até múltiplo de 4
def conta(xml):
    return len(re.findall(r"<Page ", xml))


total = sum(conta(x) for _, x in spreads)
brancas = (-total) % 4
mestre_c = re.search(r'Self="([^"]+)"[^>]*NamePrefix="C" BaseName="Livre"', "".join(
    dela.read(n).decode("utf-8") for n in dela.namelist() if n.startswith("MasterSpreads/"))).group(1)
k = 0
while k < brancas:
    n_pg = min(2, brancas - k)
    pags = "".join(
        f'<Page Self="pgmzZ{900 + k + j}" Name="{total + k + j + 1}" AppliedAlternateLayout="{secao}" AppliedMaster="{mestre_c}" '
        f'GeometricBounds="0 0 {L.fx(H)} {L.fx(W)}" ItemTransform="1 0 0 1 {L.fx(-W if j == 0 else 0)} {L.fx(-H / 2)}" '
        'OverrideList="" MasterPageTransform="1 0 0 1 0 0"/>' for j in range(n_pg))
    spreads.append((f"Spreads/Spread_spmzZ{k}.xml",
                    L.CAB + f'<idPkg:Spread {L.NS} DOMVersion="{L.Idml.__init__ and re.search(chr(68) + "OMVersion=" + chr(34) + "([^" + chr(34) + "]+)", dm_dela).group(1)}">'
                    f'<Spread Self="spmzZ{k}" PageCount="{n_pg}" BindingLocation="{1 if n_pg == 2 else 0}" ShowMasterItems="true" '
                    f'AllowPageShuffle="true" ItemTransform="1 0 0 1 0 0">{pags}</Spread></idPkg:Spread>\n'))
    k += n_pg
total += brancas

# posição vertical dos spreads na área de trabalho (um embaixo do outro)
saida = []
for k, (nome, x) in enumerate(spreads):
    x = re.sub(r'(<Spread Self="[^"]+"[^>]*?ItemTransform=")[^"]+"', rf'\g<1>1 0 0 1 0 {L.fx(k * (H + 50))}"', x, count=1)
    saida.append((nome, x))
spreads = saida
# nomes das páginas = número no livro (o InDesign recalcula pela seção; aqui já vêm certos)
cont = [0]


def _nomeia(m):
    cont[0] += 1
    return re.sub(r'Name="[^"]*"', f'Name="{cont[0]}"', m.group(0), count=1)


spreads = [(n, re.sub(r"<Page [^>]*>", _nomeia, x)) for n, x in spreads]
assert cont[0] == total
primeira = re.search(r'<Page Self="([^"]+)"', spreads[0][1]).group(1)

# designmap: o da Direção (já com a base dela), com todos os spreads e stories
zd = zipfile.ZipFile(RAIZ / "saida/Melchior_Direcao.idml")
dm = zd.read("designmap.xml").decode("utf-8")
dm = re.sub(r'\s*<idPkg:Spread src="[^"]+" />', "", dm)
dm = re.sub(r'\s*<idPkg:Story src="[^"]+" />', "", dm)
ult_m = re.findall(r'<idPkg:MasterSpread src="[^"]+" />', dm)[-1]
dm = dm.replace(ult_m, ult_m + "\n\t" + "\n\t".join(f'<idPkg:Spread src="{n}" />' for n, _ in spreads), 1)
bk = re.search(r'<idPkg:BackingStory src="[^"]+" />', dm).group(0)          # ordem do IDML dela: Section, BackingStory, Stories
dm = dm.replace(bk, bk + "\n\t" + "\n\t".join(f'<idPkg:Story src="{n}" />' for n in stories), 1)
ids = [n[len("Stories/Story_"):-4] for n in stories]
BACKING = re.findall(r'<XmlStory Self="([^"]+)"', dela.read("XML/BackingStory.xml").decode("utf-8"))   # story do XML: obrigatória na StoryList
dm = re.sub(r'StoryList="[^"]*"', f'StoryList="{" ".join(ids + BACKING)}"', dm, count=1)
dm = re.sub(r'(<Section Self="[^"]+" Length=")\d+(" AlternateLayoutLength=")\d+', rf"\g<1>{total}\g<2>{total}", dm)
dm = re.sub(r'PageNumberStart="\d+"', 'PageNumberStart="1"', dm)
dm = re.sub(r'PageStart="[^"]+"', f'PageStart="{primeira}"', dm)

# pacote
pac = RAIZ / "saida/Melchior_Livro_InDesign"
if pac.exists():
    shutil.rmtree(pac)
(pac / "Links").mkdir(parents=True)
idml = pac / "Melchior_Livro.idml"
with zipfile.ZipFile(idml, "w") as zo:
    zo.writestr(zipfile.ZipInfo("mimetype"), dela.read("mimetype"), compress_type=zipfile.ZIP_STORED)
    for nm in dela.namelist():
        if nm == "mimetype" or nm.startswith(("Spreads/", "Stories/")):
            continue
        dados = dm if nm == "designmap.xml" else (zd.read(nm) if nm == "Resources/Styles.xml" else dela.read(nm))
        zo.writestr(nm, dados.encode("utf-8") if isinstance(dados, str) else dados, compress_type=zipfile.ZIP_DEFLATED)
    for nm, x in spreads:
        zo.writestr(nm, x.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
    for nm, x in stories.items():
        zo.writestr(nm, x.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
usados = set(re.findall(re.escape(URI) + r'([^"]+)"', "".join(x for _, x in spreads)))
faltam = []
for nm in sorted(usados):
    nome = nm.replace("%20", " ")
    achou = [p for _, c, _ in CAD if c for p in [RAIZ / f"indesign/{c}/Links/{nome}"] if p.exists()]
    if achou:
        shutil.copy2(achou[0], pac / "Links" / nome)
    else:
        faltam.append(nome)
(pac / "LEIA-ME.txt").write_text(
    "Melchior — livro inteiro editável (InDesign)\n\n"
    "1. Descompacte esta pasta em C:/Users/rodri/Desktop/RENAN/ com o nome 'Pasta Melchior_Livro'\n"
    "   (assim os vínculos novos abrem direto). Em outro lugar: Janela > Vínculos > Revincular, apontando para Links/.\n"
    "2. Abra Melchior_Livro.idml no InDesign e salve como .indd.\n"
    "3. As imagens do Caderno de Arte e os fundos/papel/fita apontam para os SEUS arquivos (os mesmos do Arte aprovado).\n"
    f"4. {total} páginas, uma seção, numeração automática. Arte = pp. 138–220; 221 e {total - brancas + 1}–{total} em branco.\n"
    "5. Áreas em rosa (camada Direcionais, não imprime) = espaços reservados para você completar.\n", encoding="utf-8")
zipf = RAIZ / "saida/Melchior_Livro_InDesign.zip"
if zipf.exists():
    zipf.unlink()
shutil.make_archive(str(zipf)[:-4], "zip", pac.parent, pac.name)
print(json.dumps({"paginas": total, "spreads": len(spreads), "stories": len(stories), "vinculos_novos": len(usados),
                  "vinculos_faltando": faltam}, ensure_ascii=False))
