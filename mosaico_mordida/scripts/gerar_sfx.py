"""Sintetiza os efeitos sonoros do mosaico (NÃO são gravações: os clipes não captaram mastigação nem 'hmm').
Gera um WAV 48 kHz estéreo do tamanho da sequência, com:
  - mordida: estalo crocante (transiente + estalidos agudos + batida grave) no instante da mordida de cada quadro;
  - mastigação: mordidas suaves e úmidas em ritmo de ~2,4/s depois de cada mordida (só em parte dos quadros, para não embolar);
  - 'hmm': murmúrio nasal vozeado (pulsos glotais + formante nasal), voz feminina ou masculina, nos instantes de reação.
Posição estéreo pela coluna do quadro (esquerda/direita).
Uso: python3 -I gerar_sfx.py plano.json saida.wav [semente]"""
import sys, json, wave
import numpy as np
from scipy.signal import butter, sosfilt, lfilter
P = json.load(open(sys.argv[1])); saida = sys.argv[2]; rng = np.random.default_rng(int(sys.argv[3]) if len(sys.argv) > 3 else 7)
SR = 48000; N = int(round(P["sequencia"]["duracao_s"] * SR)) + SR // 10
L = np.zeros(N); R = np.zeros(N)


def bp(x, lo, hi): return sosfilt(butter(4, [lo, hi], btype="band", fs=SR, output="sos"), x)


def lp(x, f): return sosfilt(butter(4, f, btype="low", fs=SR, output="sos"), x)


def hp(x, f): return sosfilt(butter(4, f, btype="high", fs=SR, output="sos"), x)


def por(sinal, t, pan, ganho=1.0):
    i = int(t * SR); n = min(len(sinal), N - i)
    if n <= 0: return
    gl, gr = np.cos((pan + 1) * np.pi / 4), np.sin((pan + 1) * np.pi / 4)
    L[i:i + n] += sinal[:n] * ganho * gl; R[i:i + n] += sinal[:n] * ganho * gr


def mordida():
    d = 0.38; t = np.arange(int(d * SR)) / SR
    trans = bp(rng.standard_normal(len(t)), 1200, 9000) * np.exp(-t / 0.012)
    crack = np.zeros(len(t))
    for _ in range(rng.integers(18, 30)):                       # estalidos do pão/alface
        c = int(rng.uniform(0, 0.26) * SR); w = int(rng.uniform(0.001, 0.004) * SR)
        crack[c:c + w] += rng.standard_normal(min(w, len(t) - c)) * rng.uniform(0.2, 1.0) * np.exp(-c / SR / 0.12)
    crack = hp(crack, 2500)
    thump = np.sin(2 * np.pi * 110 * t) * np.exp(-t / 0.035) * 0.5
    s = trans * 0.9 + crack * 0.7 + thump
    return s / np.max(np.abs(s))


def mastigada():
    d = 0.16; t = np.arange(int(d * SR)) / SR
    env = np.minimum(t / 0.012, 1) * np.exp(-t / 0.05)
    s = bp(rng.standard_normal(len(t)), 250, 2200) * env
    s += hp(rng.standard_normal(len(t)), 3000) * env * 0.15     # umidade
    return s / np.max(np.abs(s))


def hmm(voz):
    # parâmetros testados no reconhecedor de fala (Whisper transcreve como "Hmm"/"Hummm")
    fem = voz == "feminina"
    d = 1.0 if fem else 0.85; n = int(d * SR); t = np.arange(n) / SR
    f_ini, f_pico, f_fim = (200, 240, 175) if fem else (115, 140, 100)
    f0 = np.where(t < 0.3, f_ini + (f_pico - f_ini) * t / 0.3, f_pico + (f_fim - f_pico) * (t - 0.3) / (d - 0.3))
    f0 *= 1 + 0.01 * np.sin(2 * np.pi * 5.5 * t) + 0.004 * rng.standard_normal(n).cumsum() / np.sqrt(n)
    fase = 2 * np.pi * np.cumsum(f0) / SR
    src = sum(np.sin(k * fase) / k ** (1.4 if fem else 1.6) for k in range(1, 30))  # pulsos glotais com inclinação espectral
    src += 0.03 * rng.standard_normal(n)                          # sopro
    def ress(x, fc, bw):                                          # formante (ressonador de 2 polos)
        r = np.exp(-np.pi * bw / SR); th = 2 * np.pi * fc / SR
        return lfilter([1 - r], [1, -2 * r * np.cos(th), r * r], x)
    s = ress(src, 300 if fem else 230, 100 if fem else 70) * 1.0 + ress(src, 1100, 200) * 0.12 + ress(src, 2400, 300) * 0.05
    s = lp(s, 1200 if fem else 1800)
    env = np.minimum(t / 0.07, 1) * np.minimum((d - t) / 0.18, 1); env = np.clip(env, 0, 1) ** 1.2
    s *= env
    return s / np.max(np.abs(s))


eventos = []
for q in P["quadros"]:
    pan = -0.45 if q["coluna"] == 0 else 0.45
    tb = q["mordida_edicao_s"]
    por(mordida(), tb, pan, rng.uniform(0.55, 0.8)); eventos.append(("mordida", q["clipe"], round(tb, 2)))
    if q["n"] % 2 == 1:                                           # mastigação em metade dos quadros
        t = tb + 0.55
        for _ in range(rng.integers(5, 8)):
            por(mastigada(), t, pan, rng.uniform(0.18, 0.3)); t += rng.uniform(0.36, 0.48)
        eventos.append(("mastigação", q["clipe"], round(tb + 0.55, 2)))
    for h in q["hmm_edicao_s"]:
        por(hmm(q["voz"]), h, pan * 0.6, 0.55); eventos.append(("hmm", q["clipe"], round(h, 2)))
x = np.stack([L, R], 1); pico = np.max(np.abs(x)); x = x / pico * 10 ** (-3 / 20)   # pico em -3 dBFS
with wave.open(saida, "wb") as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((x * 32767).astype("<i2").tobytes())
json.dump(eventos, open(saida.rsplit(".", 1)[0] + "_eventos.json", "w"), ensure_ascii=False, indent=1)
for e in sorted(eventos, key=lambda e: e[2]): print(f"{e[2]:5.2f}s {e[0]:11s} {e[1]}")
