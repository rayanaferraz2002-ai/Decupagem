"""checklist_premiere.md + tabela_planos.md do Reel. Uso: python3 -I gerar_docs.py plano.json pasta_saida"""
import json, sys, os, re
P = json.load(open(sys.argv[1])); out = sys.argv[2]; S = P["sequencia"]; FPS = S["fps"]; DUR = S["duracao_f"]; M = P["musica"]; pl = P["planos"]
POS = json.load(open(os.path.join(out, "posicoes_premiere.json"))) if os.path.exists(os.path.join(out, "posicoes_premiere.json")) else {}


def tc(f): s = int(f // FPS); return f"00:00:{s:02d}:{int(f % FPS):02d}"


def stc(x): f = round(x * 24000 / 1001); return f"{f // 24 // 60:02d}:{f // 24 % 60:02d}:{f % 24:02d}"


def seguro(n): b, e = os.path.splitext(n); return re.sub(r"_+", "_", re.sub(r"[^A-Za-z0-9._-]+", "_", b)).strip("_") + e


T = ["| # | Cena | Timeline | Dur. | Batidas | Arquivo original | Entrada → saída no original | Enquadramento | Transição | Motivo |", "|---|---|---|---|---|---|---|---|---|---|"]
for p in pl:
    d = (p["timeline_out_f"] - p["timeline_in_f"]) / FPS
    enq = "horizontal, inteiro" if p["rotacao"] == "none" else f"gravado em pé, girado; faixa 16:9 em {p['y_centro']:.0%} da altura"
    T.append(f"| {p['n']} | {p['cena']} | {tc(p['timeline_in_f'])} | {d:.2f}s | {p['batidas']} | {p['arquivo']} | {p['in_s']:.2f}s → {p['out_s']:.2f}s "
             f"({stc(p['in_s'])} → {stc(p['out_s'])}) | {enq} | {p['transicao_entrada']}{' + fade' if p.get('fade_out') else ''} | {p['motivo']} |")
open(os.path.join(out, "tabela_planos.md"), "w").write("\n".join(T) + "\n")
DF = P["dissolve_f"]; fv = P["fade_video_f"]; fo = round(M["fade_out_s"] * FPS)
empe = [p for p in pl if p["rotacao"] != "none"]
C = f"""# Checklist — o que conferir/aplicar no Premiere

Sequência **{S['largura']}×{S['altura']} (horizontal), {FPS} fps, {S['duracao_s']} s ({DUR} quadros)**. V1 = planos · A1 = música.

## 1. Importar
- [ ] **Antes:** renomeie a música `{M['arquivo']}` para **`{seguro(M['arquivo'])}`** (o Premiere recusa XML com "&"/parênteses no nome).
- [ ] Arquivo → Importar → `sequencia.xml`. No "Link Media", aponte a pasta dos originais ({', '.join(sorted({p['arquivo'] for p in pl}))}) com *Align by: File Name*.

## 2. Clipes gravados em pé (girados e recortados em 16:9)
""" + "\n".join(f"- [ ] #{p['n']} {p['clipe']} ({tc(p['timeline_in_f'])}): Rotation **{'90' if p['rotacao'] == 'cw' else '−90'}**, Scale **{100 * S['largura'] / 1080:.2f}%**, Position **{POS.get(str(p['n']), [S['largura'] / 2, S['altura'] / 2])[0]:.0f}, {POS.get(str(p['n']), [0, S['altura'] / 2])[1]:.0f}**."
                for p in empe) + f"""
- Se vierem de cabeça para baixo, inverta o sinal da rotação (90 ↔ −90). Se a faixa mostrada não for a da prévia, ajuste a Position vertical.
- Clipes horizontais: Scale **{100 * S['largura'] / 1920:.2f}%**, Position {S['largura'] // 2}, {S['altura'] // 2} (centro).
- Dica: para exportar em 1920×1080, mude a sequência e multiplique os Scales por 1,5.

## 3. Transições
""" + "\n".join(f"- [ ] Cross Dissolve de {DF} quadros centrado em {tc(p['timeline_in_f'])} (entrada do #{p['n']}, {p['cena']})." for p in pl if p["transicao_entrada"] == "dissolve") + f"""
- [ ] Fade para preto: {tc(DUR - fv)} → {tc(DUR)}.
- Demais cortes: secos, na batida (cada 4 ou 6 batidas, 144 BPM).

## 4. Música
- [ ] Começa em {M['in_s']:.3f} s da faixa (XML: quadro {round(M['in_s'] * FPS)} = {round(M['in_s'] * FPS) / FPS:.3f} s). Volume {M['volume_fala_db']} dB.
- [ ] Fade-out: Cross Fade de {M['fade_out_s']} s em {tc(DUR - fo)} → {tc(DUR)}. Se não vier, keyframes de volume.
- Áudio de câmera não entra (sem fala; só ruído).

## 5. Velocidade / textos
- Sem alteração de velocidade, sem texto (o direcional não pede), sem .srt.

## 6. Cor (não vai no XML)
- [ ] Material noturno e quente. Para atmosfera: Lumetri na sequência com leve contraste, pretos um pouco abertos e tom âmbar consistente; brilho medido na prévia (0–255): #1 59, #2 48, #3 19, #4 57, #5 48, #6 43, #7 40, #8 30. O #3 (fachada, 19) e o #8 (clientes, 30) pedem +exposição; o #1 (selo) e o #4 (luminária) são os mais claros.
"""
open(os.path.join(out, "checklist_premiere.md"), "w").write(C)
print("ok")
