"""plano.json do mosaico: grade de quadros simultâneos, duração = N batidas da música (começa numa batida).
Uso: python3 -I montar_plano.py dados/escolhas.json dados/mapa_batidas_musica.json pasta_originais plano.json"""
import sys, json, subprocess
import numpy as np
esc, mus, orig, saida = sys.argv[1:5]
E = json.load(open(esc)); MU = json.load(open(mus)); FPS = E["fps"]; W, H = E["largura"], E["altura"]
C, L = E["colunas"], E["linhas"]; tw, th = W // C, H // L
b = np.array(MU["batidas"]); m0 = float(b[np.argmin(abs(b - E["musica"]["inicio_aprox"]))])
bb = b[b >= m0 - 1e-6] - m0; dur_f = round(bb[E["batidas"]] * FPS); dur = dur_f / FPS
assert len(E["quadros"]) == C * L, "nº de quadros diferente da grade"
Q = []
for k, q in enumerate(E["quadros"]):
    arq = f"{orig}/{q['clipe']}.MP4"
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                                   "-of", "json", arq], capture_output=True, text=True).stdout)
    s = j["streams"][0]; sw, sh = s["width"], s["height"]; sd = float(j["format"]["duration"])
    if q["entrada"] + dur > sd - 0.02: raise SystemExit(f"ERRO: {q['clipe']} tem {sd:.2f}s; não cobre {dur:.2f}s a partir de {q['entrada']}s")
    esc_ = th / sh                                  # altura do clipe = altura do quadro
    vis_w = tw / esc_                               # largura visível no original (px)
    x0 = min(max(q["x_centro"] * sw - vis_w / 2, 0), sw - vis_w)
    col, lin = k % C, k // C
    Q.append({"n": k + 1, "clipe": q["clipe"], "arquivo": q["clipe"] + ".MP4", "coluna": col, "linha": lin,
              "x": col * tw, "y": lin * th, "w": tw, "h": th, "in_s": q["entrada"], "out_s": round(q["entrada"] + dur, 3),
              "escala": round(esc_, 6), "recorte_x0": round(x0, 1), "recorte_w": round(vis_w, 1),
              "crop_esq_pct": round(100 * x0 / sw, 3), "crop_dir_pct": round(100 * (sw - x0 - vis_w) / sw, 3),
              "motivo": q["motivo"], "src": {"w": sw, "h": sh, "fps": s["r_frame_rate"], "duracao": sd}})
    print(f"{k + 1} {q['clipe']} quadro ({col},{lin}) in={q['entrada']:.2f} out={q['entrada'] + dur:.2f} crop {Q[-1]['crop_esq_pct']:.1f}%/{Q[-1]['crop_dir_pct']:.1f}%")
M = E["musica"]
json.dump({"sequencia": {"nome": E["nome"], "largura": W, "altura": H, "fps": FPS, "duracao_f": dur_f, "duracao_s": round(dur, 3),
                         "grade": [C, L], "fonte": "referência (720x1280, 25 fps); grade 2x4 definida com a usuária"},
           "musica": {"arquivo": M["arquivo"], "in_s": round(m0, 3), "volume_db": M["volume_db"], "fade_out_s": M["fade_out_s"],
                      "batidas": E["batidas"], "bpm": round(60 / np.diff(MU["batidas"]).mean(), 2)},
           "fade_video_s": E["fade_video_s"], "quadros": Q, "descartados": E.get("descartados", {})},
          open(saida, "w"), ensure_ascii=False, indent=1)
print(f"duração {dur:.3f}s ({dur_f} q) | música a partir de {m0:.3f}s")
