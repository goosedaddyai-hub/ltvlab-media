# 'Countdown' BGM — 새해 카운트다운 느낌: 시계 틱 + 첼레스타 인트로 → 드롭 → 118BPM 하우스(사이드체인 패드·오프비트 베이스·글로켄) → 리프트에서 반짝이 레이어 추가
# (자체 합성, 저작권 없음)  사용: python3 bgm_countdown.py out.wav 초 드롭초 리프트초 [seed] [sfx 종류:초,...]
import sys, numpy as np, wave
from scipy.signal import fftconvolve, butter, sosfilt

SR = 44100
out = sys.argv[1]; DUR = float(sys.argv[2]); DROP = float(sys.argv[3]); LIFT = float(sys.argv[4])
seed = int(sys.argv[5]) if len(sys.argv) > 5 else 27
SFX = [tuple(map(float, s.split(':'))) for s in (sys.argv[6].split(',') if len(sys.argv) > 6 and sys.argv[6] else [])]
rng = np.random.default_rng(seed)
BPM = 118.0; beat = 60 / BPM; bar = beat * 4
N = int(SR * (DUR + 3))
mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
ML, MR = np.zeros(N), np.zeros(N); RL, RR = np.zeros(N), np.zeros(N)
PL, PR = np.zeros(N), np.zeros(N)   # 사이드체인 걸 패드 버스


def add(sig, t0, pan=0.0, rev=0.0, bus='m'):
    i = int(t0 * SR); n = min(len(sig), N - i)
    if n <= 0 or i < 0: return
    l, r = np.sqrt(0.5 * (1 - pan)), np.sqrt(0.5 * (1 + pan))
    if bus == 'p': PL[i:i + n] += sig[:n] * l; PR[i:i + n] += sig[:n] * r
    else: ML[i:i + n] += sig[:n] * l; MR[i:i + n] += sig[:n] * r
    if rev: RL[i:i + n] += sig[:n] * l * rev; RR[i:i + n] += sig[:n] * r * rev


def celesta(m, vel, dec=3.2):
    n = int(SR * 1.8); t = np.arange(n) / SR; f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + .35 * np.sin(2 * np.pi * f * 4.01 * t) * np.exp(-t * 9) + .15 * np.sin(2 * np.pi * f * 2 * t)
    return s * np.exp(-t * dec) * np.minimum(1, t / .002) * vel


def glock(m, vel):
    n = int(SR * 1.4); t = np.arange(n) / SR; f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + .5 * np.sin(2 * np.pi * f * 2.76 * t) * np.exp(-t * 7) + .25 * np.sin(2 * np.pi * f * 5.4 * t) * np.exp(-t * 14)
    return s * np.exp(-t * 4.5) * np.minimum(1, t / .001) * vel


def saw_pad(ms, dur, vel):
    n = int(SR * (dur + .4)); t = np.arange(n) / SR; s = np.zeros(n)
    for m in ms:
        for d in (-.12, -.04, .05, .13):
            f = mtof(m) * 2 ** (d / 12); ph = (f * t + rng.random()) % 1
            s += 2 * ph - 1
    s = sosfilt(butter(2, 2600, 'low', fs=SR, output='sos'), s)
    e = np.minimum(1, t / .06) * np.where(t > dur, np.exp(-(t - dur) * 8), 1)
    return s * e * vel / (len(ms) * 4)


def bass(m, dur, vel=.5):
    n = int(SR * (dur + .04)); t = np.arange(n) / SR; f = mtof(m)
    s = np.sin(2 * np.pi * f * t) + .3 * np.sin(2 * np.pi * 2 * f * t)
    return np.tanh(1.8 * s) * np.minimum(1, t / .004) * np.where(t > dur, np.exp(-(t - dur) * 70), np.exp(-t * 2)) * vel


def kick(vel=1.0):
    n = int(SR * .45); t = np.arange(n) / SR
    f = 48 + 120 * np.exp(-t * 35); s = np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 7)
    return np.tanh(1.5 * s) * vel


def clap(vel=.45):
    n = int(SR * .3); t = np.arange(n) / SR
    nz = sosfilt(butter(2, [900, 5500], 'band', fs=SR, output='sos'), rng.standard_normal(n))
    e = sum(np.exp(-np.maximum(0, t - o) * 60) * (t >= o) for o in (0, .01, .02)) / 3 + np.exp(-t * 14) * (t > .02)
    return nz * e * vel


def hat(vel=.08, op=False):
    n = int(SR * (.25 if op else .05)); t = np.arange(n) / SR
    nz = sosfilt(butter(2, 7500, 'high', fs=SR, output='sos'), rng.standard_normal(n))
    return nz * np.exp(-t * (14 if op else 85)) * vel


def tick(vel=.25, hi=True):   # 시계 초침
    n = int(SR * .06); t = np.arange(n) / SR
    nz = sosfilt(butter(2, [2500, 7000] if hi else [1500, 4500], 'band', fs=SR, output='sos'), rng.standard_normal(n))
    return nz * np.exp(-t * 160) * vel


def riser(dur, vel=.3):
    n = int(SR * dur); t = np.arange(n) / SR; nz = rng.standard_normal(n); o = np.zeros(n); blk = 2048
    for i in range(0, n, blk):
        fc = 500 + 9000 * (i / n) ** 2
        o[i:i + blk] = sosfilt(butter(2, min(fc, 18000), 'high', fs=SR, output='sos'), nz[i:i + blk])
    return o * (t / dur) ** 2 * vel


def boom(vel=.85):
    n = int(SR * 1.8); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(36 + 70 * np.exp(-t * 16)) / SR) * np.exp(-t * 2.2)
    nz = sosfilt(butter(2, 2200, 'low', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t * 5) * .45
    return np.tanh(1.5 * (s + nz)) * vel


def thud(vel=.8):
    n = int(SR * .5); t = np.arange(n) / SR
    s = np.sin(2 * np.pi * np.cumsum(70 + 120 * np.exp(-t * 40)) / SR) * np.exp(-t * 12)
    nz = sosfilt(butter(2, [300, 3000], 'band', fs=SR, output='sos'), rng.standard_normal(n)) * np.exp(-t * 30)
    return np.tanh(2 * (s + nz)) * vel


def ding(vel=.35):   # 알림 '딩'
    return celesta(88, vel, 2.5) + celesta(95, vel * .6, 3)


def swish(vel=.22):
    n = int(SR * .28); t = np.arange(n) / SR
    nz = sosfilt(butter(2, [1500, 9000], 'band', fs=SR, output='sos'), rng.standard_normal(n))
    return nz * np.sin(np.pi * t / t[-1]) ** 2 * vel


# ---------- 인트로: 시계 틱 + 첼레스타 (D장조, 살짝 긴장) ----------
t = 0.0; motif = [81, 78, 74, 78, 81, 83, 81, 76]
while t < DROP - 1e-3:
    for j in range(8):
        tt = t + j * beat / 2
        if tt >= DROP: break
        add(tick(.22 if j % 2 == 0 else .14, j % 2 == 0), tt, .5 if j % 2 else -.5)
        add(celesta(motif[j], .11), tt, .3 * np.sin(j), rev=.7)
    add(bass(38, bar * .95, .22), t)
    t += bar
add(riser(min(DROP, 3.0)), max(0, DROP - 3.0))
add(boom(), DROP, rev=.4)

# ---------- 드롭: 118BPM 하우스 ----------
prog = [(38, [62, 66, 69, 74]), (35, [59, 62, 66, 71]), (43, [67, 71, 74, 79]), (45, [69, 73, 76, 81])]   # D - Bm - G - A
mel = [(0, 78), (.5, 81), (1, 83), (1.5, 81), (2.5, 78), (3, 76), (3.5, 74)]
mel2 = [(0, 76), (.5, 78), (1, 81), (2, 83), (2.5, 85), (3, 86)]
t = DROP; k = 0; kicks = []
while t < DUR + 1:
    root, ch = prog[k % 4]; lift = t >= LIFT - 1e-3
    add(saw_pad(ch, bar * .98, .5), t, 0, rev=.6, bus='p')
    for b_ in range(4):
        add(kick(.95), t + b_ * beat); kicks.append(t + b_ * beat)
        if b_ in (1, 3): add(clap(.4), t + b_ * beat, rev=.25)
        add(hat(.10, op=True), t + b_ * beat + beat / 2, .2)                 # 오프비트 오픈햇
        add(hat(.05), t + b_ * beat + beat / 4 + rng.normal(0, .003), -.25)
        add(hat(.05), t + b_ * beat + 3 * beat / 4 + rng.normal(0, .003), -.25)
        add(bass(root - 12, beat * .32, .48), t + b_ * beat + beat / 2)      # 오프비트 베이스
    m_ = mel if k % 2 == 0 else mel2
    for o, m in m_:
        add(glock(m + (12 if lift else 0) * 0, .12), t + o * beat, -.15, rev=.5)
    if lift:                                                                  # 리프트: 반짝 아르페지오 16분
        for j in range(16):
            add(celesta(ch[j % 4] + 24, .055, 6), t + j * beat / 4, .5 * np.sin(j * .9), rev=.5)
    t += bar; k += 1
add(riser(2.0, .22), LIFT - 2.0)

for kind, at in SFX:
    {1: lambda: add(thud(), at, rev=.2), 2: lambda: add(swish(), at, .3 * np.sin(at)), 3: lambda: add(ding(), at, rev=.5)}[int(kind)]()

# ---------- 믹스 (패드 사이드체인) ----------
sc = np.ones(N)
for kt in kicks:
    i = int(kt * SR); n = min(int(SR * beat), N - i)
    if n > 0: sc[i:i + n] = np.minimum(sc[i:i + n], 1 - .75 * np.exp(-np.arange(n) / SR * 9))
ir_n = int(SR * 2.0); ir_t = np.arange(ir_n) / SR
ir = rng.standard_normal((2, ir_n)) * np.exp(-ir_t * 3.0)
L = ML + PL * sc + fftconvolve(RL, ir[0])[:N] * .05
R = MR + PR * sc + fftconvolve(RR, ir[1])[:N] * .05
mix = sosfilt(butter(1, 30, 'high', fs=SR, output='sos'), np.stack([L, R]))
mix = np.tanh(mix * 1.1)
n = int(SR * DUR); mix = mix[:, :n]; mix *= .89 / (np.abs(mix).max() + 1e-9)
fade = int(SR * 1.5); mix[:, -fade:] *= np.linspace(1, 0, fade)
with wave.open(out, 'wb') as w:
    w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix.T * 32767).astype(np.int16).tobytes())
print('bgm', out, DUR)
