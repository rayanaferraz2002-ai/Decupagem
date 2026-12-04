#!/usr/bin/env python3
"""Extrai pranchas (páginas dos PDFs do Drive) como PNG com o BRANCO TRANSPARENTE ("color to alpha"),
para o fundo da página aparecer por trás — equivale a pôr a prancha em Multiply sobre o fundo.
Recorta na área com conteúdo. Uso: python3 ferramentas/pranchas.py  (lista abaixo)"""
import pathlib
import subprocess
import tempfile

import numpy as np
from PIL import Image

RAIZ = pathlib.Path(__file__).resolve().parent.parent
SRC = RAIZ / "refs/drive/arte"
DST = RAIZ / "indesign/arte/links/imagens/pranchas"
LISTA = {  # pdf: {página: nome}
    "acessorios": {2: "acess_melchior_1", 3: "acess_melchior_2", 4: "acess_moritz", 5: "acess_mascarada"},
    "cartela_figurino": {2: "cartela_melchior_1", 3: "cartela_moritz", 4: "cartela_melchior_2", 5: "cartela_mascarada"},
    "kit_personagem": {2: "kit_melchior_1", 3: "kit_melchior_2", 4: "kit_moritz", 5: "kit_mascarada"},
    "maquiagem": {2: "make_melchior_moritz", 3: "make_melchior", 5: "make_moritz", 6: "make_mascarada"},
    "props_cenografia": {2: "props_mascaras", 3: "props_fungos", 4: "props_pa_faca", 5: "props_placa_pote_arma"},
    "props_figurino": {2: "props_fig_mascarada", 3: "props_fig_melchior_1", 4: "props_fig_melchior_2", 5: "props_fig_melchior_3"},
    "ref_arquitetonicas": {2: "ref_arquitetonicas"},
    "ref_locacao": {2: "ref_locacao"},
}


def branco_transparente(im):
    a = np.asarray(im.convert("RGB"), dtype=float) / 255
    alpha = (1 - a).max(axis=2)                      # quanto o pixel se afasta do branco
    with np.errstate(divide="ignore", invalid="ignore"):
        cor = np.where(alpha[..., None] > 0, 1 - (1 - a) / alpha[..., None], 1)
    out = np.dstack([np.clip(cor, 0, 1), alpha]) * 255
    return Image.fromarray(out.round().astype(np.uint8), "RGBA")


def recorta(im, limiar=245, margem=8):
    g = np.asarray(im.convert("L"))
    ys, xs = np.nonzero(g < limiar)
    return im.crop((max(xs.min() - margem, 0), max(ys.min() - margem, 0),
                    min(xs.max() + margem, im.width), min(ys.max() + margem, im.height)))


def main():
    DST.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        for pdf, pags in LISTA.items():
            for pg, nome in pags.items():
                base = pathlib.Path(tmp) / f"{nome}"
                subprocess.run(["pdftoppm", "-r", "200", "-png", "-singlefile", "-f", str(pg), "-l", str(pg),
                                str(SRC / f"{pdf}.pdf"), str(base)], check=True)
                im = recorta(Image.open(f"{base}.png"))
                branco_transparente(im).save(DST / f"{nome}.png", optimize=True)
                print(nome, im.size)


if __name__ == "__main__":
    main()
