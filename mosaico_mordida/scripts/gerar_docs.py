"""checklist_premiere.md + tabela_planos.md do mosaico. Uso: python3 -I gerar_docs.py plano.json pasta_saida"""
import json, sys, os
P = json.load(open(sys.argv[1])); out = sys.argv[2]; S = P["sequencia"]; FPS = S["fps"]; DUR = S["duracao_f"]; M = P["musica"]; Q = P["quadros"]


def seguro(n):
    import re
    b, e = os.path.splitext(n)
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9._-]+", "_", b)).strip("_") + e


def tc(f): s = int(f // FPS); return f"00:00:{s:02d}:{int(f % FPS):02d}"


def stc(x): f = round(x * 24000 / 1001); return f"{f // 24 // 60:02d}:{f // 24 % 60:02d}:{f % 24:02d}"


pos = ["topo-esq.", "topo-dir."] + [f"linha {r + 1}-{'esq.' if c == 0 else 'dir.'}" for r in range(1, S["grade"][1] - 1) for c in range(2)] + ["base-esq.", "base-dir."]
T = ["| # | Trilha | Posição na grade | Arquivo original | Entrada → saída no original | Motivo |", "|---|---|---|---|---|---|"]
for q in Q:
    T.append(f"| {q['n']} | V{q['n']} | {pos[q['n'] - 1] if S['grade'][0] == 2 else (q['coluna'], q['linha'])} | {q['arquivo']} | "
             f"{q['in_s']:.2f}s → {q['out_s']:.2f}s ({stc(q['in_s'])} → {stc(q['out_s'])}) | {q['motivo']} |")
open(os.path.join(out, "tabela_planos.md"), "w").write("\n".join(T) + "\n")
fv = round(P["fade_video_s"] * FPS); fo = round(M["fade_out_s"] * FPS)
C = f"""# Checklist — o que conferir/aplicar no Premiere

Sequência **{S['largura']}×{S['altura']}, {FPS} fps, {S['duracao_s']} s ({DUR} quadros)**. Mosaico {S['grade'][0]}×{S['grade'][1]}: **uma trilha de vídeo por quadro (V1–V{len(Q)})**, todos do início ao fim. Música na A1.

## 1. Importar
- [ ] **Antes de importar:** renomeie a música `{M['arquivo']}` para **`{seguro(M['arquivo'])}`** (o Premiere recusa importar o XML com "&" e parênteses no nome). Se preferir não renomear, no Link Media aponte a música manualmente.
- [ ] Arquivo → Importar → `sequencia.xml`. Em "Link Media", aponte a pasta dos originais ({', '.join(q['arquivo'] for q in Q)}) e a música, com *Align by: File Name*.

## 2. Posição, escala e recorte de cada quadro (confira)
O XML leva Scale, Center e Crop. Se algum quadro vier fora do lugar, aplique à mão (Effect Controls → Motion e Effects → Transform → Crop):

| Trilha | Clipe | Position (px) | Scale | Crop Left | Crop Right |
|---|---|---|---|---|---|
""" + "\n".join(f"| V{q['n']} | {q['clipe']} | {q['x'] + q['w'] / 2:.0f}, {q['y'] + q['h'] / 2:.0f} | {100 * q['escala']:.2f}% | {q['crop_esq_pct']:.2f}% | {q['crop_dir_pct']:.2f}% |" for q in Q) + f"""

- [ ] Resultado esperado: {S['grade'][0]} colunas × {S['grade'][1]} linhas de {Q[0]['w']}×{Q[0]['h']} px, sem espaço entre os quadros, cada um com a pessoa centralizada.

## 3. Fim
- [ ] Fade para preto de {P['fade_video_s']} s ({tc(DUR - fv)} → {tc(DUR)}): no XML vai só na V1. Para escurecer o mosaico todo, selecione as {len(Q)} trilhas e aplique *Dip to Black* no fim de cada uma (ou aninhe tudo em uma sequência e aplique uma vez).
- [ ] Fade-out da música: Cross Fade de {M['fade_out_s']} s em {tc(DUR - fo)} → {tc(DUR)}. Se não vier, faça com keyframes de volume.
- [ ] Música começa em {M['in_s']:.3f} s da faixa (XML: quadro {round(M['in_s'] * FPS)} = {round(M['in_s'] * FPS) / FPS:.3f} s).

## 4. Áudio
- Só música (−3 dB). O som de câmera dos clipes não entra (são 8 ao mesmo tempo, só ruído de salão).

## 5. Velocidade / textos
- Sem alteração de velocidade. Sem texto na tela (o direcional não pede), então não há .srt.

## 6. Cor (não vai no XML)
- [ ] Os clipes vêm de lugares diferentes (salão interno, área externa, fundo rosa). Lumetri por trilha para igualar temperatura e exposição; o mosaico fica mais limpo com o tom parecido entre os quadros.
"""
open(os.path.join(out, "checklist_premiere.md"), "w").write(C)
print("ok")
