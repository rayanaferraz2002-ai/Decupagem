"""Etapa 3 — livro editável no InDesign em LIVRO (.indb) de 3 documentos:

  1. Melchior_Livro_parte1.idml  — pp. 1–137 (pré-textuais, Direção, Assistência, Fotografia, Produção)
  2. o .indd do Caderno de Arte DELA (pp. 138–220), sem mexer
  3. Melchior_Livro_parte2.idml  — pp. 221–236 (paridade, Som, Montagem, páginas finais em branco)

Por quê: o IDML do Arte, reempacotado, não abre no InDesign dela (teste 1, 04/12); os IDMLs dos cadernos novos
abrem (testes 2 e 3). Então o Arte entra pelo .indd dela, e o script montar-livro.jsx abre as partes, salva como
.indd e cria o Livro com a numeração contínua.

Base de cada parte: o IDML da Direção (estilos, cores, mestres e camadas dela, que já abre). Spreads e stories dos
IDMLs de cada caderno, com IDs renomeados por caderno. Vínculos novos numa pasta só: Pasta Melchior_Livro/Links.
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
ID = re.compile(r'(?<=[" ])([a-z]{1,3})mz(\d+)(?=[" ])')
BASE = zipfile.ZipFile(RAIZ / "saida/Melchior_Direcao.idml")
DM_BASE = BASE.read("designmap.xml").decode("utf-8")
DOM = re.search(r'DOMVersion="([^"]+)"', DM_BASE).group(1)
SECAO = re.search(r'<Section Self="([^"]+)"', DM_BASE).group(1)
_m = "".join(BASE.read(n).decode("utf-8") for n in BASE.namelist() if n.startswith("MasterSpreads/"))
MESTRE = {k: re.search(rf'Self="([^"]+)"[^>]*NamePrefix="{k[0]}" BaseName="{k[2:]}"', _m).group(1)
          for k in ("A-Claro", "C-Livre")}
STORIES_MESTRE = set(re.findall(r'ParentStory="([^"]+)"', _m))
BACKING = re.findall(r'<XmlStory Self="([^"]+)"', BASE.read("XML/BackingStory.xml").decode("utf-8"))


def renomeia(txt, tag):
    return ID.sub(lambda m: f"{m.group(1)}mz{tag}{m.group(2)}", txt)


def pagina(self_, mestre, esquerda):
    return (f'<Page Self="{self_}" Name="0" AppliedAlternateLayout="{SECAO}" AppliedMaster="{MESTRE[mestre]}" '
            f'GeometricBounds="0 0 {L.fx(H)} {L.fx(W)}" ItemTransform="1 0 0 1 {L.fx(-W if esquerda else 0)} {L.fx(-H / 2)}" '
            'OverrideList="" MasterPageTransform="1 0 0 1 0 0"><MarginPreference ColumnCount="1" ColumnGutter="12" '
            f'Top="{L.fx(21.1 * L.MM)}" Bottom="{L.fx(22.8 * L.MM)}" Left="{L.fx(24.9 * L.MM)}" Right="{L.fx(15.0 * L.MM)}"/></Page>')


def spread(self_, pags):
    """pags: [(self, mestre, esquerda)]; página E sozinha fica à esquerda da lombada (BindingLocation 1, como a 224 dela)."""
    bind = 0 if (len(pags) == 1 and not pags[0][2]) else 1
    return (L.CAB + f'<idPkg:Spread {L.NS} DOMVersion="{DOM}"><Spread Self="{self_}" PageCount="{len(pags)}" '
            f'BindingLocation="{bind}" ShowMasterItems="true" AllowPageShuffle="true" ItemTransform="1 0 0 1 0 0">'
            + "".join(pagina(*p) for p in pags) + "</Spread></idPkg:Spread>\n")


class _Ids:
    """IDs novos para os quadros de papel/fita recriados no Arte dela (prefixo sem hexadecimal: não colide com os dela)."""
    k = 0

    def novo(self, p):
        self.k += 1
        return f"uqz{self.k}"


def arte_dela():
    """Spreads e stories do Caderno de Arte DELA (IDML aprovado), sem mexer em nada além do papel + fita:
    esses quadros são recriados limpos (desdobra._limpo, mesma posição/giro/imagem), porque a cópia original
    trava a abertura do IDML. Vínculos continuam apontando para a pasta Links do Arte dela."""
    import xml.etree.ElementTree as ET
    import desdobra as D
    z = zipfile.ZipFile(L.APROV_IDML)
    dm = z.read("designmap.xml").decode("utf-8")
    ids = _Ids()
    rx = re.compile(r'<Rectangle Self="[^"]+"(?:(?!<Rectangle ).)*?</Rectangle>', re.S)

    def limpa(m):
        x = m.group(0)
        if not re.search(r'Papel%203\.png"|/fita\.png"', x):
            return x
        return D._limpo(ET.fromstring(x), ids, (1.0, 1.0, 0.0, 0.0), so_desloca=True)
    spreads, n = [], 0
    for src in re.findall(r'<idPkg:Spread src="([^"]+)"', dm):
        x = z.read(src).decode("utf-8")
        x2 = rx.sub(limpa, x)
        n += len(re.findall(r'Self="uqz', x2)) - len(re.findall(r'Self="uqz', x))
        spreads.append((src, x2))
    stories = {nm: z.read(nm).decode("utf-8") for nm in z.namelist()
               if nm.startswith("Stories/Story_") and nm[14:-4] not in STORIES_MESTRE}
    print("arte: quadros papel/fita recriados:", n // 3)
    return spreads, stories


def parte(cadernos, inicio, antes=(), depois_brancas=0, destino=None):
    """cadernos: [(arquivo, pasta, tag)]; antes: páginas só com a mestre A no início (paridade)."""
    spreads, stories = [], {}
    if antes:
        spreads.append(("Spreads/Spread_spmzZa.xml", spread("spmzZa", [("pgmzZa", "A-Claro", False)])))
    for arq, pasta, tag in cadernos:
        if arq == "PARIDADE":
            spreads.append(("Spreads/Spread_spmzZa.xml", spread("spmzZa", [("pgmzZa", "A-Claro", False)])))
            continue
        if arq == "ARTE":
            spreads_arte, stories_arte = arte_dela()
            spreads += spreads_arte
            stories.update(stories_arte)
            continue
        z = zipfile.ZipFile(RAIZ / f"saida/Melchior_{arq}.idml")
        dm = z.read("designmap.xml").decode("utf-8")
        uri_antiga = f"file:C:/Users/rodri/Desktop/RENAN/Pasta%20Melchior_Caderno_de_{arq}/Links/"   # a de cada script
        for src in re.findall(r'<idPkg:Spread src="([^"]+)"', dm):
            x = renomeia(z.read(src).decode("utf-8"), tag).replace(uri_antiga, URI)
            spreads.append((renomeia(f" {src} ", tag).strip().replace("Spread_", f"Spread_{tag}_"), x))
        for nm in z.namelist():
            if nm.startswith("Stories/Story_") and nm[14:-4] not in STORIES_MESTRE:
                stories[f"Stories/Story_{renomeia(' ' + nm[14:-4] + ' ', tag).strip()}.xml"] = renomeia(z.read(nm).decode("utf-8"), tag)
    total = sum(len(re.findall(r"<Page ", x)) for _, x in spreads)
    # páginas finais em branco (C-Livre), a 1ª à esquerda (o caderno anterior termina numa D)
    k = 0
    while k < depois_brancas:
        n = min(2, depois_brancas - k)
        pags = [(f"pgmzZ{90 + k + j}", "C-Livre", j == 0) for j in range(n)]
        spreads.append((f"Spreads/Spread_spmzZ{k}.xml", spread(f"spmzZ{k}", pags)))
        k += n
    total += depois_brancas
    # posição na área de trabalho e nome das páginas
    cont = [inicio - 1]

    def nomeia(m):
        cont[0] += 1
        return re.sub(r'(?<= )Name="[^"]*"', f'Name="{cont[0]}"', m.group(0), count=1)

    spreads = [(nm, re.sub(r"<Page [^>]*>", nomeia, re.sub(
        r'(<Spread Self="[^"]+"[^>]*?ItemTransform=")[^"]+"', rf'\g<1>1 0 0 1 0 {L.fx(i * (H + 50))}"', x, count=1)))
        for i, (nm, x) in enumerate(spreads)]
    primeira = re.search(r'<Page Self="([^"]+)"', spreads[0][1]).group(1)
    # designmap: o da Direção, com a ordem dela (Spreads; Section; BackingStory; Stories)
    dm = re.sub(r'\s*<idPkg:Spread src="[^"]+" />', "", DM_BASE)
    dm = re.sub(r'\s*<idPkg:Story src="Stories/Story_([^"]+)\.xml" />',
                lambda m: m.group(0) if m.group(1) in STORIES_MESTRE else "", dm)
    ult_m = re.findall(r'<idPkg:MasterSpread src="[^"]+" />', dm)[-1]
    dm = dm.replace(ult_m, ult_m + "\n\t" + "\n\t".join(f'<idPkg:Spread src="{n}" />' for n, _ in spreads), 1)
    ult_s = re.findall(r'<idPkg:Story src="[^"]+" />', dm)[-1]
    dm = dm.replace(ult_s, ult_s + "\n\t" + "\n\t".join(f'<idPkg:Story src="{n}" />' for n in stories), 1)
    ids = sorted(STORIES_MESTRE) + [n[14:-4] for n in stories] + BACKING
    dm = re.sub(r'StoryList="[^"]*"', f'StoryList="{" ".join(ids)}"', dm, count=1)
    dm = re.sub(r'(<Section Self="[^"]+" Length=")\d+(" AlternateLayoutLength=")\d+', rf"\g<1>{total}\g<2>{total}", dm)
    dm = re.sub(r'PageNumberStart="\d+"', f'PageNumberStart="{inicio}"', dm)
    dm = re.sub(r'PageStart="[^"]+"', f'PageStart="{primeira}"', dm)
    with zipfile.ZipFile(destino, "w") as zo:
        zo.writestr(zipfile.ZipInfo("mimetype"), BASE.read("mimetype"), compress_type=zipfile.ZIP_STORED)
        for nm in BASE.namelist():
            if nm == "mimetype" or nm.startswith("Spreads/") or (nm.startswith("Stories/") and nm[14:-4] not in STORIES_MESTRE):
                continue
            dados = dm.encode("utf-8") if nm == "designmap.xml" else BASE.read(nm)
            zo.writestr(nm, dados, compress_type=zipfile.ZIP_DEFLATED)
        for nm, x in spreads:
            zo.writestr(nm, x.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
        for nm, x in stories.items():
            zo.writestr(nm, x.encode("utf-8"), compress_type=zipfile.ZIP_DEFLATED)
    links = set(re.findall(re.escape(URI) + r'([^"]+)"', "".join(x for _, x in spreads)))
    return {"arquivo": destino.name, "paginas": [inicio, inicio + total - 1], "spreads": len(spreads),
            "stories": len(stories)}, links


rel = lambda c: json.loads((RAIZ / f"cadernos/{c}/relatorio.json").read_text(encoding="utf-8"))
pac = RAIZ / "saida/Melchior_Livro_InDesign"
if pac.exists():
    shutil.rmtree(pac)
(pac / "Links").mkdir(parents=True)
p1, l1 = parte([("Direcao", "direcao", "D"), ("Assistencia", "assistencia", "A"), ("Fotografia", "fotografia", "F"),
                ("Producao", "producao", "P")], 1, destino=pac / "Melchior_Livro_parte1.idml")
arte = rel("arte")
assert p1["paginas"][1] + 1 == arte["caderno"][0]
total_sem_brancas = rel("montagem")["total_livro"]
brancas = (-total_sem_brancas) % 4
p2, l2 = parte([("Som", "som", "S"), ("Montagem", "montagem", "M")], arte["pagina_paridade"], antes=("paridade",),
               depois_brancas=brancas, destino=pac / "Melchior_Livro_parte2.idml")
assert p2["paginas"][0] == arte["caderno"][1] + 1 and (p2["paginas"][1]) % 4 == 0
# ARQUIVO ÚNICO: tudo num IDML só (o Arte dela entra com o papel + fita recriados)
pu, lu = parte([("Direcao", "direcao", "D"), ("Assistencia", "assistencia", "A"), ("Fotografia", "fotografia", "F"),
                ("Producao", "producao", "P"), ("ARTE", "", ""), ("PARIDADE", "", ""), ("Som", "som", "S"),
                ("Montagem", "montagem", "M")], 1, depois_brancas=brancas, destino=pac / "Melchior_Livro.idml")
assert pu["paginas"] == [1, p2["paginas"][1]], pu
faltam = []
for nm in sorted(l1 | l2 | lu):
    nome = nm.replace("%20", " ")
    achou = [p for c in ("direcao", "assistencia", "fotografia", "producao", "som", "montagem")
             for p in [RAIZ / f"indesign/{c}/Links/{nome}"] if p.exists()]
    if achou:
        shutil.copy2(achou[0], pac / "Links" / nome)
    else:
        faltam.append(nome)
shutil.copy2(RAIZ / "indesign/aprovado/juntar-livro.jsx", pac / "juntar-livro.jsx")      # um .indd só
shutil.copy2(RAIZ / "indesign/aprovado/montar-livro.jsx", pac / "montar-livro.jsx")      # alternativa: Livro .indb
(pac / "LEIA-ME.txt").write_text(f"""Melchior — livro inteiro editável (InDesign)

>>> ARQUIVO ÚNICO: Melchior_Livro.idml (pp. 1–{pu['paginas'][1]}, já com o seu Caderno de Arte dentro).
  1. Descompacte esta pasta em C:/Users/rodri/Desktop/RENAN/ com o nome "Pasta Melchior_Livro".
  2. No InDesign: Arquivo > Abrir > Melchior_Livro.idml. Depois Arquivo > Salvar como > Melchior_Livro.indd.
  As imagens do Arte continuam vinculadas à sua pasta "Pasta Melchior_Caderno_de_Arte_v1/Links";
  as dos outros cadernos, à pasta Links deste pacote. Se faltar vínculo: Janela > Vínculos > Revincular.

Se o arquivo único não abrir, use as partes abaixo (plano B).

ARQUIVO ÚNICO (recomendado): juntar-livro.jsx cria Melchior_Livro.indd com as 236 páginas.
  1. Descompacte esta pasta em C:/Users/rodri/Desktop/RENAN/ com o nome "Pasta Melchior_Livro".
  2. No InDesign: Janela > Utilitários > Scripts. Botão direito em "Usuário" > Mostrar no Explorer.
     Copie juntar-livro.jsx para essa pasta. (NÃO abra o .jsx com clique duplo no Windows.)
  3. No painel Scripts, clique duplo em juntar-livro.jsx. Ele pede a pasta "Pasta Melchior_Livro" e o seu
     .indd do Caderno de Arte, junta tudo e salva Melchior_Livro.indd nesta pasta.

Partes:  parte1 = pp. {p1['paginas'][0]}–{p1['paginas'][1]} · Arte (seu .indd) = pp. {arte['caderno'][0]}–{arte['caderno'][1]} · parte2 = pp. {p2['paginas'][0]}–{p2['paginas'][1]}

Sem script (à mão): abra parte1.idml, o seu Arte .indd e parte2.idml. No Arte: painel Páginas, selecione todas >
botão direito > Mover páginas > Mover para: parte1, Destino: no fim do documento (desmarque "Excluir páginas após
mover"). Repita com a parte2. Depois Layout > Opções de numeração e seção em cada início de caderno:
"Numeração automática de páginas". Salve como Melchior_Livro.indd.

Alternativa: montar-livro.jsx cria um Livro do InDesign (.indb) com os 3 documentos.
Áreas em rosa (camada Direcionais, não imprime) = espaços reservados para você completar.
""", encoding="utf-8")
zipf = RAIZ / "saida/Melchior_Livro_InDesign.zip"
if zipf.exists():
    zipf.unlink()
shutil.make_archive(str(zipf)[:-4], "zip", pac.parent, pac.name)
print(json.dumps({"unico": pu, "parte1": p1, "parte2": p2, "vinculos": len(l1 | l2), "faltando": faltam}, ensure_ascii=False))
