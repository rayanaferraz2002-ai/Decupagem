"""Monta plano.json de uma edição só com música: cada plano dura N batidas e o trecho é escolhido
automaticamente dentro de uma janela (nitidez alta, pouco tremor, exposição ~70/255).

Uso: python3 -I montar_plano.py dados/escolhas.json dados/orientacao.json dados/mapa_batidas_musica.json pasta_originais plano.json [--fixar plano_antigo.json]
--fixar mantém as entradas já escolhidas dos planos que não mudaram (troca pontual não mexe no resto).
"""
import sys, json, subprocess
import numpy as np, cv2

args = sys.argv[1:]; fix = {}
if "--fixar" in args:
    i = args.index("--fixar")
    for p in json.load(open(args[i + 1]))["planos"]: fix[(p["clipe"], tuple(p["janela"]), p["batidas"])] = p["in_s"]
    del args[i:i + 2]
esc_p, ori_p, mus_p, orig, saida = args
E = json.load(open(esc_p)); O = json.load(open(ori_p)); MU = json.load(open(mus_p))
FPS, W, H = E["fps"], E["largura"], E["altura"]
todas = np.array(MU["batidas"])
m0 = float(todas[np.argmin(abs(todas - E["musica"]["inicio_aprox"]))])  # começa exatamente numa batida
beats = todas[todas >= m0 - 1e-6] - m0


def probe(a):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries",
                                   "stream=width,height,r_frame_rate:format=duration", "-of", "json", a], capture_output=True, text=True).stdout)
    s = j["streams"][0]; n, d = map(int, s["r_frame_rate"].split("/"))
    return {"w": s["width"], "h": s["height"], "fps": f"{n}/{d}", "dur": float(j["format"]["duration"])}


def metricas(arq, a, b):
    cap = cv2.VideoCapture(arq); ts, sh, sk, br = [], [], [], []; prev = None; t = a
    while t <= b:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(fr, (640, 360)), cv2.COLOR_BGR2GRAY); s = cv2.resize(g, (320, 180)).astype(np.float32)
        ts.append(t); sh.append(cv2.Laplacian(g, cv2.CV_64F).var()); br.append(s.mean())
        sk.append(0.0 if prev is None else float(np.hypot(*cv2.phaseCorrelate(prev, s)[0]))); prev = s; t += 1 / 8
    return np.array(ts), np.array(sh), np.array(sk), np.array(br)


planos = []; ib = 0
for k, p in enumerate(E["planos"]):
    c = p["clipe"]; arq = f"{orig}/{c}.MP4"; info = probe(arq)
    f0, f1 = round(beats[ib] * FPS), round(beats[ib + p["batidas"]] * FPS); ib += p["batidas"]
    d = (f1 - f0) / FPS
    h_ini = 0.17 if p.get("transicao_entrada") == "dissolve" else 0.0          # folga só onde há fusão
    prox = E["planos"][k + 1] if k + 1 < len(E["planos"]) else {}
    h_fim = 0.2 if prox.get("transicao_entrada") == "dissolve" else 0.03
    a, b = max(p["janela"][0], h_ini), min(p["janela"][1], info["dur"] - h_fim) - d
    key = (c, tuple(p["janela"]), p["batidas"])
    if b < a - 1e-6: raise SystemExit(f"ERRO: plano {k + 1} ({c}) precisa de {d:.2f}s e a janela {p['janela']} não cabe")
    if key in fix: ins, nota = fix[key], "fixado do plano anterior"
    elif b - a < 1 / 8: ins, nota = a, "janela justa: início da janela"
    else:
        ts, sh, sk, br = metricas(arq, a, b + d); best, ins = -1e9, a
        for s0 in np.arange(a, b + 1e-6, 1 / 8):
            m = (ts >= s0) & (ts <= s0 + d)
            if m.sum() < 2: continue
            sc = np.log1p(sh[m]).mean() - 0.35 * sk[m].mean() - 0.02 * abs(br[m].mean() - 70)
            if sc > best: best, ins = sc, float(s0)
        nota = "melhor trecho por nitidez/tremor/exposição"
    z = p.get("zoom")
    planos.append({"n": k + 1, "cena": p["cena"], "clipe": c, "arquivo": c + ".MP4", "janela": p["janela"], "batidas": p["batidas"],
                   "timeline_in_f": f0, "timeline_out_f": f1,
                   "timeline_in_tc": f"00:00:{f0 // FPS:02d}:{f0 % FPS:02d}",
                   "in_s": round(ins, 3), "out_s": round(ins + d, 3), "rotacao": "cw" if c in O["cw"] else ("ccw" if c in O["ccw"] else "none"), "y_centro": p.get("y_centro", 0.5),
                   "zoom": bool(z), "zoom_fim": z or 1.0, "som": False, "ganho_fala_db": 0.0, "voz_s": [],
                   "transicao_entrada": p.get("transicao_entrada", "corte"), "fade_out": p.get("fade_out", False),
                   "texto": "", "motivo": p["motivo"], "nota_escolha": nota, "src": info})
    print(f"{k + 1:2d} {planos[-1]['timeline_in_tc']} {c} {planos[-1]['rotacao']:3s} in={ins:6.2f} dur={d:.2f} {'zoom ' if z else ''}{nota}")
tot = planos[-1]["timeline_out_f"]; M = E["musica"]
plano = {"sequencia": {"nome": E["nome"], "largura": W, "altura": H, "fps": FPS, "duracao_f": tot, "duracao_s": round(tot / FPS, 3),
                       "fonte": "definida com a usuária (sem vídeo de referência)"},
         "musica": {"arquivo": M["arquivo"], "in_s": round(m0, 3), "out_s": round(m0 + tot / FPS, 3), "volume_fala_db": M["volume_db"],
                    "volume_livre_db": M["volume_db"], "fade_out_s": M["fade_out_s"], "falas_f": [],
                    "bpm": round(60 / np.diff(MU["batidas"]).mean(), 2)},
         "fade_video_f": round(E.get("fade_video_s", 0.5) * FPS), "dissolve_f": E.get("dissolve_f", 10),
         "nota_texto": E.get("nota_texto", ""), "planos": planos}
json.dump(plano, open(saida, "w"), ensure_ascii=False, indent=1)
print("total", plano["sequencia"]["duracao_s"], "s | música a partir de", round(m0, 3))
