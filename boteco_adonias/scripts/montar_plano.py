"""plano.json: cada plano dura N batidas; trecho escolhido automaticamente na janela (nitidez/tremor/exposição),
ou fixo (in_fixo) quando a fala manda. Planos com som=true levam o áudio do clipe (fala) numa trilha própria,
com ganho para ~-16 dB e a música baixando nos trechos 'voz'.
Uso: python3 -I montar_plano.py dados/escolhas.json dados/orientacao.json dados/mapa_batidas_musica.json pasta_proxies pasta_originais plano.json [--fixar plano_antigo.json]
(as métricas de imagem são medidas nos proxies 720p; durações/fps vêm dos originais)"""
import sys, json, subprocess
import numpy as np, cv2
args = sys.argv[1:]; fix = {}
if "--fixar" in args:
    i = args.index("--fixar")
    for p in json.load(open(args[i + 1]))["planos"]: fix[(p["clipe"], tuple(p["janela"]), p["batidas"])] = p["in_s"]
    del args[i:i + 2]
esc_p, ori_p, mus_p, prox, orig, saida = args
E = json.load(open(esc_p)); O = json.load(open(ori_p)); MU = json.load(open(mus_p))
FPS, W, H = E["fps"], E["largura"], E["altura"]; ALVO = -16.0
todas = np.array(MU["batidas"]); m0 = float(todas[np.argmin(abs(todas - E["musica"]["inicio_aprox"]))])
beats = todas[todas >= m0 - 1e-6] - m0


def probe(a):
    j = json.loads(subprocess.run(["ffprobe", "-v", "error", "-select_streams", "v:0", "-show_entries", "stream=width,height,r_frame_rate:format=duration",
                                   "-of", "json", a], capture_output=True, text=True).stdout)
    s = j["streams"][0]; n, d = map(int, s["r_frame_rate"].split("/")); return {"w": s["width"], "h": s["height"], "fps": f"{n}/{d}", "dur": float(j["format"]["duration"])}


def pcm(a, t0, d):
    b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t0:.3f}", "-t", f"{d:.3f}", "-i", a, "-ac", "1", "-ar", "16000", "-f", "s16le", "-"], capture_output=True).stdout
    return np.frombuffer(b, np.int16).astype(np.float32) / 32768


def metricas(arq, a, b):
    cap = cv2.VideoCapture(arq); ts, sh, sk, br = [], [], [], []; prev = None; t = a
    while t <= b:
        cap.set(cv2.CAP_PROP_POS_MSEC, t * 1000); ok, fr = cap.read()
        if not ok: break
        g = cv2.cvtColor(fr, cv2.COLOR_BGR2GRAY); s = cv2.resize(g, (320, 180)).astype(np.float32)
        ts.append(t); sh.append(cv2.Laplacian(g, cv2.CV_64F).var()); br.append(s.mean())
        sk.append(0.0 if prev is None else float(np.hypot(*cv2.phaseCorrelate(prev, s)[0]))); prev = s; t += 1 / 8
    return np.array(ts), np.array(sh), np.array(sk), np.array(br)


planos = []; ib = 0
for k, p in enumerate(E["planos"]):
    c = p["clipe"]; arq = f"{orig}/{c}.MP4"; info = probe(arq)
    f0, f1 = round(beats[ib] * FPS), round(beats[ib + p["batidas"]] * FPS); ib += p["batidas"]; d = (f1 - f0) / FPS
    key = (c, tuple(p["janela"]), p["batidas"])
    if "in_fixo" in p: ins, nota = p["in_fixo"], "entrada fixa (fala)"
    elif key in fix: ins, nota = fix[key], "fixado do plano anterior"
    else:
        a, b = p["janela"][0], min(p["janela"][1], info["dur"] - 0.05) - d
        if b < a - 1e-6: raise SystemExit(f"ERRO: plano {k + 1} ({c}) precisa de {d:.2f}s e a janela {p['janela']} não cabe")
        if b - a < 1 / 8: ins, nota = a, "janela justa"
        else:
            ts, sh, sk, br = metricas(f"{prox}/{c}.mp4", a, b + d); best, ins = -1e9, a
            for s0 in np.arange(a, b + 1e-6, 1 / 8):
                m = (ts >= s0) & (ts <= s0 + d)
                if m.sum() < 2: continue
                sc = np.log1p(sh[m]).mean() - 0.35 * sk[m].mean() - 0.02 * abs(br[m].mean() - 70)
                if sc > best: best, ins = sc, float(s0)
            nota = "melhor trecho por nitidez/tremor/exposição"
    if ins + d > info["dur"] - 0.02: raise SystemExit(f"ERRO: plano {k + 1} ({c}) passa do fim do clipe")
    som = bool(p.get("som", False)); ganho = 0.0
    if som and p.get("voz"):
        y = np.concatenate([pcm(arq, a, b - a) for a, b in p["voz"]]); n = 400
        r = np.array([np.sqrt((y[i:i + n] ** 2).mean()) for i in range(0, len(y) - n, n)])
        ganho = round(max(-12, min(12, ALVO - float(np.median(20 * np.log10(r[r > r.max() * 0.1] + 1e-9))))), 1)
    s_ = int(f0 / FPS)
    planos.append({"n": k + 1, "cena": p["cena"], "clipe": c, "arquivo": c + ".MP4", "janela": p["janela"], "batidas": p["batidas"],
                   "timeline_in_f": f0, "timeline_out_f": f1, "timeline_in_tc": f"00:00:{s_:02d}:{round(f0 - s_ * FPS):02d}",
                   "in_s": round(ins, 3), "out_s": round(ins + d, 3), "rotacao": "cw" if c in O["cw"] else ("ccw" if c in O["ccw"] else "none"),
                   "zoom": False, "zoom_fim": 1.0, "som": som, "ganho_fala_db": ganho, "voz_s": p.get("voz", []) if som else [],
                   "transicao_entrada": p.get("transicao_entrada", "corte"), "fade_out": p.get("fade_out", False),
                   "texto": p.get("texto", ""), "motivo": p["motivo"], "nota_escolha": nota, "src": info})
    print(f"{k + 1:2d} {f0 / FPS:6.2f}s {c} in={ins:6.2f} dur={d:.2f} {'SOM ' + str(ganho) + 'dB ' if som else ''}{nota}")
if "conteudo_s" in E:  # fim do conteúdo travado (ex.: logo nos últimos 3 s); ajuste limitado na última batida (o fim é um fade, não um corte seco)
    fc = round(E["conteudo_s"] * FPS); ult = planos[-1]
    if abs(fc - ult["timeline_out_f"]) > E.get("tolerancia_fim_f", 3): raise SystemExit(f"ERRO: a última batida ({ult['timeline_out_f']} q) está longe do fim do conteúdo ({fc} q); ajuste as batidas")
    ult["timeline_out_f"] = fc; ult["out_s"] = round(ult["in_s"] + (fc - ult["timeline_in_f"]) / FPS, 3)
conteudo_f = planos[-1]["timeline_out_f"]
tot = round(E["duracao_total_s"] * FPS) if "duracao_total_s" in E else conteudo_f; M = E["musica"]
falas = [[pl["timeline_in_f"] + max(0, round((a - pl["in_s"]) * FPS)), pl["timeline_in_f"] + min(pl["timeline_out_f"] - pl["timeline_in_f"], round((b - pl["in_s"]) * FPS))]
         for pl in planos for a, b in pl["voz_s"]]
json.dump({"sequencia": {"nome": E["nome"], "largura": W, "altura": H, "fps": FPS, "duracao_f": tot, "duracao_s": round(tot / FPS, 3),
                         "fonte": "definida com a usuária (sem referência)"},
           "musica": {"arquivo": M["arquivo"], "in_s": round(m0, 3), "out_s": round(m0 + tot / FPS, 3), "volume_fala_db": M["volume_fala_db"],
                      "volume_livre_db": M["volume_livre_db"], "fade_out_s": M["fade_out_s"], "falas_f": falas,
                      "bpm": round(60 / np.diff(MU["batidas"]).mean(), 2)},
           "fade_video_f": round(E.get("fade_video_s", 0.5) * FPS), "nota_texto": E.get("nota_texto", ""),
           "conteudo_f": conteudo_f, "logo": ({**E["logo"], "in_f": conteudo_f, "out_f": tot, "fade_in_f": round(E["logo"]["fade_in_s"] * FPS)} if E.get("logo") else None),
           "planos": planos},
          open(saida, "w"), ensure_ascii=False, indent=1)
print(f"conteúdo {conteudo_f / FPS:.2f}s | total {tot / FPS:.2f}s ({tot} q) | música a partir de {m0:.3f}s")
