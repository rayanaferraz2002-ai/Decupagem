"""checklist_premiere.md + tabela_planos.md do mosaico. Uso: python3 -I gerar_docs.py plano.json pasta_saida"""
import json, sys, os
P = json.load(open(sys.argv[1])); out = sys.argv[2]; S = P["sequencia"]; FPS = S["fps"]; DUR = S["duracao_f"]; M = P["musica"]; Q = P["quadros"]


def seguro(n):
    import re
    b, e = os.path.splitext(n)
    return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9._-]+", "_", b)).strip("_") + e


def tc(f): s = int(f // FPS); return f"00:00:{s:02d}:{int(f % FPS):02d}"


def stc(x): f = round(x * 24000 / 1001); return f"{f // 24 // 60:02d}:{f // 24 % 60:02d}:{f % 24:02d}"


EVENTOS = []
try:
    _ev = json.load(open(os.path.join(out, os.path.splitext((P.get("sfx") or {}).get("arquivo", "x.wav"))[0] + "_eventos.json")))
    EVENTOS = [f"{tc(round(t * FPS))} — {tipo} ({c})" for tipo, c, t in sorted(_ev, key=lambda e: e[2])]
except Exception:
    pass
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

## 4. Câmera lenta (filtro Time Remap no XML — confira)
""" + ("\n".join(f"- [ ] V{q['n']} {q['clipe']}: velocidade **{q['velocidade'] * 100:.1f}%** (Clique direito → Velocidade/Duração). Precisa cobrir 00:00:00:00 → {tc(DUR)}." for q in Q if q.get('velocidade', 1) < 1) or "- Nenhuma.") + f"""
- Se a importação falhar, use **`sequencia_sem_camera_lenta.xml`** e aplique essas velocidades à mão (os clipes lentos vão chegar mais curtos na timeline).

## 5. Áudio
- **A1** música ({M['volume_db']} dB) · **A2/A3** ambiente real do salão ({', '.join((P.get('ambiente') or {}).get('clipes', []))}, {(P.get('ambiente') or {}).get('volume_db')} dB) · **A4** efeitos `{(P.get('sfx') or {}).get('arquivo')}`.
- [ ] Copie **`{(P.get('sfx') or {}).get('arquivo')}`** (entregue junto) para a pasta dos vídeos antes de importar, para o Link Media achar.
- [ ] **Os efeitos são SINTETIZADOS** (os clipes não captaram mastigação nem "hmm"): mordida crocante em cada quadro, mastigação em metade deles e 3 "hmm". Se algum não convencer, troque por um efeito gravado (Adobe Stock / banco de SFX) no mesmo ponto:
""" + "\n".join(f"      - {e}" for e in EVENTOS) + """
- Se as trilhas de áudio extras travarem a importação, use **`sequencia_so_musica.xml`** e arraste o `sfx_mordidas.wav` para uma trilha começando em 00:00:00:00.

## 6. Textos
- Sem texto na tela (o direcional não pede), então não há .srt.

## 7. Cor (não vai no XML)
- [ ] Os clipes vêm de lugares diferentes (salão interno, área externa, fundo rosa). Lumetri por trilha para igualar temperatura e exposição; o mosaico fica mais limpo com o tom parecido entre os quadros.
"""
open(os.path.join(out, "checklist_premiere.md"), "w").write(C)
print("ok")
