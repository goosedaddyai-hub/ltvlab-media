# 쇼츠: 2027년 1월부터 바뀌는 주담대·전세대출 4가지 + 12~1월 줍줍·청약 보너스 (2026-12-02)
# 스타일: rate-outlook 계열(어두운 실사 + 상단 로고 + 칩·헤드라인 + 하단 자막), 나레이션 Supertonic M1 1.36배, BGM countdown
# 사용: python3 make_hike.py ig|yt tts | snap | render [n...] | build
import sys, os, re, json, subprocess, wave
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

V = sys.argv[1]; CMD = sys.argv[2] if len(sys.argv) > 2 else 'render'
ONLY = [int(x) for x in sys.argv[3:] if x.isdigit()]
W, H, FPS = 1080, 1920, 30
NAVY = (14, 24, 48); WHITE = (255, 255, 255); ORG = (255, 138, 40); RED = (240, 72, 66)
BLUE = (84, 160, 255); GRAY = (170, 182, 205); GREEN = (52, 210, 140); YEL = (255, 201, 40)
TOOLS = os.path.dirname(os.path.abspath(__file__))
FD = f'{TOOLS}/../fonts'; BLACK = f'{FD}/Pretendard-Black.otf'; XB = f'{FD}/Pretendard-ExtraBold.otf'; BOLD = f'{FD}/Pretendard-Bold.otf'
RAW = f'{TOOLS}/../../_raw'
IMGS = {**{k: f'{RAW}/2026-11-11_rate-compare/{k}.jpg' for k in ['c1','c3','c5','c8','c9','c10','c11','c12']}, **{f'j{k}': f'{RAW}/2026-10-26_jeonse-ban/img{k}.png' for k in range(5)}}
WORK = '/home/claude/y27'; OUT = f'{WORK}/out_{V}'; TTS = f'{WORK}/tts_{V}'
os.makedirs(OUT, exist_ok=True); os.makedirs(TTS, exist_ok=True)
_fc = {}
def F(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]
ease = lambda x: 1 - (1 - max(0.0, min(1.0, x))) ** 3
COL = {'o': ORG, 'r': RED, 'b': BLUE, 'g': GREEN, 'y': YEL, 'w': WHITE}
SUBX = 480          # 자막 중심 (오른쪽 버튼 구간 회피)


def segs(s, base):
    return [(m.group(3), base) if m.group(3) else (m.group(2), COL[m.group(1)])
            for m in re.finditer(r'\[([a-z])\](.*?)\[/\]|([^\[]+)', s)]


def ctext(d, cx, y, s, path, size, maxw, base=WHITE, stroke=0, alpha=255):
    sg = segs(s, base)
    while size > 22 and sum(d.textlength(a, font=F(path, size)) for a, _ in sg) > maxw: size -= 2
    f = F(path, size); tw = sum(d.textlength(a, font=f) for a, _ in sg); x = cx - tw / 2
    for a, c in sg:
        if stroke: d.text((x, y), a, font=f, fill=c + (alpha,), stroke_width=stroke, stroke_fill=(10, 16, 34, alpha))
        else: d.text((x, y), a, font=f, fill=c + (alpha,))
        x += d.textlength(a, font=f)
    return f


def with_alpha(L, a):
    if a >= 1: return L
    r, g, b, al = L.split(); return Image.merge('RGBA', (r, g, b, al.point(lambda v: int(v * a))))


# ---------- 배경 ----------
_grad = None
def grad():
    global _grad
    if _grad is None:
        a = np.zeros((H,), np.float32)
        for y in range(H):
            a[y] = 0.62 + 0.30 * max(0, (y - 700) / 1220) + 0.12 * max(0, 1 - y / 500)
        a = np.clip(a, 0, 0.97)
        A = (np.repeat(a[:, None], W, 1) * 255).astype(np.uint8)
        _grad = Image.merge('RGBA', [Image.new('L', (W, H), c) for c in NAVY] + [Image.fromarray(A)])
    return _grad


_src = {}
def bg(name, t, dur, dirn=1):
    if name not in _src:
        _src[name] = Image.open(IMGS[name]).convert('RGB').resize((W + 120, H + 214)).filter(ImageFilter.GaussianBlur(3))
    src = _src[name]; z = 1 + 0.06 * t / dur
    cw, ch = src.width / z, src.height / z
    x0 = (src.width - cw) / 2 + dirn * (src.width - cw) * 0.35; y0 = (src.height - ch) / 2
    fr = src.crop((x0, y0, x0 + cw, y0 + ch)).resize((W, H), Image.BILINEAR).convert('RGBA')
    fr.alpha_composite(grad()); return fr


# ---------- 공통 ----------
def logo(d):
    x, y = 64, 92
    d.line((x, y + 22, x + 22, y + 2, x + 44, y + 22), fill=WHITE, width=5, joint='curve')
    d.line((x + 7, y + 17, x + 7, y + 44, x + 37, y + 44, x + 37, y + 17), fill=WHITE, width=5)
    d.rectangle((x + 17, y + 30, x + 27, y + 44), fill=WHITE)
    d.text((x + 58, y + 2), 'LTV연구소', font=F(XB, 36), fill=WHITE)


def header(d, chip, lines, y0=270, chipcol=RED, a=255):
    y = y0
    if chip:
        tag, rest = chip if isinstance(chip, tuple) else (chip, '')
        cf = F(XB, 36); tw = d.textlength(tag, font=cf); rw = d.textlength(rest, font=cf) if rest else 0
        tot = tw + 48 + (rw + 18 if rest else 0); x = (W - tot) / 2
        d.rounded_rectangle((x, y, x + tw + 48, y + 62), 31, fill=chipcol + (a,))
        d.text((x + 24, y + 9), tag, font=cf, fill=WHITE + (a,))
        if rest: d.text((x + tw + 66, y + 9), rest, font=cf, fill=WHITE + (a,))
        y += 96
    for s in lines:
        f = ctext(d, W / 2, y, s, BLACK, 84, W - 110, alpha=a); y += f.size + 20
    return y


def subtitle(d, s, a=255):
    lines = s.split('\n'); y = 1370 - (len(lines) - 1) * 34
    for ln in lines:
        f = ctext(d, SUBX, y, ln, XB, 50, 850, stroke=5, alpha=a); y += f.size + 18


def foot(d, s, y=1250, x=80):
    d.text((x, y), s, font=F(BOLD, 26), fill=GRAY)


def handle(d):
    h = '@ltv_lab_kr' if V == 'yt' else '@ltv.lab'
    d.text((W - 64 - d.textlength(h, font=F(BOLD, 30)), 98), h, font=F(BOLD, 30), fill=(210, 218, 235))


def panel(x0, y0, x1, y1, fill=(20, 34, 66, 225)):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    d.rounded_rectangle((x0, y0, x1, y1), 30, fill=fill); return L, d


# ---------- 장면 정의: (배경, 방향, [(자막, 읽기)], draw(t, T)) ----------
SC = []
def scene(bgname, dirn, chunks):
    def deco(fn): SC.append((bgname, dirn, chunks, fn)); return fn
    return deco

def stamp_img(txt, col, size, rot):
    sf = F(BLACK, size); tmp = ImageDraw.Draw(Image.new('RGBA', (10, 10)))
    tw = tmp.textlength(txt, font=sf); w, h = int(tw + 80), int(size * 1.55)
    st = Image.new('RGBA', (w, h)); sd = ImageDraw.Draw(st)
    sd.rounded_rectangle((6, 6, w - 6, h - 6), 24, outline=col, width=12)
    sd.text((w / 2 - tw / 2, h / 2 - size * .62), txt, font=sf, fill=col)
    return st.rotate(rot, expand=True, resample=Image.BICUBIC)

def put_stamp(L, st, t0, t, cx, cy):
    if t < t0: return
    q = ease((t - t0) / 0.25); sc = 1.6 - 0.6 * q
    s2 = with_alpha(st.resize((int(st.width * sc), int(st.height * sc))), q)
    L.alpha_composite(s2, (int(cx - s2.width / 2), int(cy - s2.height / 2)))

def card(L, x0, y0, x1, y1, r, fill=(255, 255, 255, 242), dx=60):
    B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
    bd.rounded_rectangle((x0, y0, x1, y1), 28, fill=fill)
    return B, bd

def paste(L, B, r, dx=60):
    L.alpha_composite(with_alpha(B, r), (int(dx * (1 - r)), 0))

def check(bd, x, y, col=GREEN, s=72):
    bd.ellipse((x, y, x + s, y + s), fill=col)
    bd.line((x + s * .25, y + s * .52, x + s * .44, y + s * .72, x + s * .77, y + s * .3), fill=WHITE, width=9)

def xmark(bd, x, y, col=RED, s=72):
    bd.ellipse((x, y, x + s, y + s), fill=col); m = s * .3
    bd.line((x + m, y + m, x + s - m, y + s - m), fill=WHITE, width=9); bd.line((x + s - m, y + m, x + m, y + s - m), fill=WHITE, width=9)


CTA_IG = [("댓글에 '[o]한도[/]' 남기면", '댓글에 한도 남기면,'),
          ('우리 집 [o]최대 한도[/]랑\n[o]부족한 금액[/]까지 DM으로', '우리 집 최대 한도랑 부족한 금액까지 디엠으로 보내드려요.')]
CTA_YT = [('[o]채널 이름[/] 누르고 프로필 링크', '채널 이름 누르고 프로필 링크에서,'),
          ('우리 집 [o]최대 한도[/]·[o]부족한 금액[/]\n1분이면 확인돼요', '우리 집 최대 한도랑 부족한 금액, 일 분이면 확인돼요.')]



# 0. 인트로 — 어두운 방 노트북 화면 키네틱 타이포 (애플 광고 느낌, 컷마다 글리치)
SW, SH = 880, 550; SX, SY = (W - SW) // 2, 560
_lap = {}
def lap_base():
    if _lap: return _lap
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    # 배경: 거의 검정 + 화면 쪽이 아주 살짝 밝은 비네팅
    r = np.sqrt(((xx - W / 2) / 900) ** 2 + ((yy - 900) / 1100) ** 2)
    base = np.clip(0.07 - 0.06 * r, 0.006, 1)[..., None] * np.array([1.0, 0.92, 0.88])
    # 키보드 데크(사다리꼴) 마스크 + 키 패턴(알베도)
    top, bot = SY + SH + 46, 1640
    def edge(y):  # y에서 데크 좌우 x
        k = (y - top) / (bot - top); return 70 - 120 * k, W - 70 + 120 * k
    deck = np.zeros((H, W), np.float32); alb = np.zeros((H, W), np.float32)
    im = Image.new('L', (W, H)); dd = ImageDraw.Draw(im)
    dd.polygon([(edge(top)[0], top), (edge(top)[1], top), (edge(bot)[1], bot), (edge(bot)[0], bot)], fill=255)
    deck = np.asarray(im, np.float32) / 255
    ka = Image.new('L', (W, H)); kd = ImageDraw.Draw(ka)
    rows = 6; ky0, ky1 = top + 30, top + 30 + 0.62 * (bot - top)
    for rr in range(rows):
        y0 = ky0 + (ky1 - ky0) * (rr / rows) ** 0.92; y1 = ky0 + (ky1 - ky0) * ((rr + 1) / rows) ** 0.92
        cols = 14 if rr < 5 else 9
        for c in range(cols):
            def X(y, f):
                a, b = edge(y); a += 70; b -= 70; return a + (b - a) * f
            f0, f1 = c / cols + 0.006, (c + 1) / cols - 0.006
            if rr == 5:  # 스페이스바 줄
                ws = [1, 1, 1.2, 5, 1.2, 1, 1, 1, 1]; tot = sum(ws); acc = sum(ws[:c]); f0, f1 = acc / tot + .006, (acc + ws[c]) / tot - .006
            g = 4 + rr * 1.2
            kd.polygon([(X(y0 + g, f0), y0 + g), (X(y0 + g, f1), y0 + g), (X(y1 - g, f1), y1 - g), (X(y1 - g, f0), y1 - g)], fill=255)
    keys = np.asarray(ka, np.float32) / 255
    # 트랙패드
    tp = Image.new('L', (W, H)); td = ImageDraw.Draw(tp)
    ty0 = ky1 + 40; ty1 = bot - 30
    td.polygon([(W / 2 - 230 - (ty0 - top) * .1, ty0), (W / 2 + 230 + (ty0 - top) * .1, ty0), (W / 2 + 290, ty1), (W / 2 - 290, ty1)], fill=255)
    pad = np.asarray(tp.filter(ImageFilter.GaussianBlur(1.2)), np.float32) / 255
    alb = deck * 0.10 + keys * 0.10 + pad * 0.05
    # 화면에서 멀어질수록 빛 감쇠
    fall = np.clip(1 - (yy - top) / (bot - top + 200), 0, 1) ** 1.6 * np.exp(-((xx - W / 2) / 700) ** 2)
    _lap.update(base=base.astype(np.float32), alb=alb, fall=fall.astype(np.float32), keys=keys, top=top)
    # 그레인 타일
    rng_ = np.random.default_rng(3); _lap['grain'] = [rng_.normal(0, 1, (H // 2, W // 2)).astype(np.float32) for _ in range(6)]
    return _lap

def scr_text(txt, fg, bg_, size=330, dot=None, strike=0.0, y_off=0):
    im = Image.new('RGB', (SW, SH), bg_); d = ImageDraw.Draw(im)
    while size > 60 and d.textlength(txt, font=F(BLACK, size)) > SW - 90: size -= 8
    f = F(BLACK, size); tw = d.textlength(txt, font=f); x = (SW - tw) / 2; asc, desc = f.getmetrics(); y = (SH - asc - desc * 0.3) / 2 + y_off
    d.text((x, y), txt, font=f, fill=fg)
    if dot:
        r = size * 0.12; d.ellipse((x + tw + 8, y + asc - r * 2.1, x + tw + 8 + r * 2, y + asc - r * 0.1), fill=dot)
    if strike > 0:   # 빨간 손글씨 취소선 (지글지글)
        cy = y + asc * 0.62; L_ = int((tw + 60) * min(1, strike))
        rr = np.random.default_rng(int(strike * 7))
        for k in range(3):
            pts = [(x - 30 + j, cy + rr.normal(0, 5) + k * 14 - 14) for j in range(0, L_, 24)]
            if len(pts) > 1: d.line(pts, fill=RED, width=18, joint='curve')
    return im

def glitch(im, amt, seed):
    a = np.asarray(im).copy(); rr = np.random.default_rng(seed); h = a.shape[0]
    for _ in range(int(6 * amt) + 2):
        y0 = rr.integers(0, h - 20); hh = rr.integers(8, 60); sh = int(rr.normal(0, 60 * amt))
        a[y0:y0 + hh] = np.roll(a[y0:y0 + hh], sh, axis=1)
    o = int(14 * amt); a[..., 0] = np.roll(a[..., 0], o, axis=1); a[..., 2] = np.roll(a[..., 2], -o, axis=1)
    return Image.fromarray(a)

def intro_cards(T, dur):
    d0 = T[1] - T[0]; d1 = dur - T[1]
    return [(0.0, 'dot'), (T[0] + 0.22, ('2027', WHITE, (6, 6, 8), None, 0)),
            (T[0] + 0.5 * d0, ('1월 1일', (12, 12, 14), (246, 244, 240), None, 0)),
            (T[1], ('대출 규칙', WHITE, (214, 40, 36), None, 0)),
            (T[1] + 0.28 * d1, ('그대로?', (12, 12, 14), (246, 244, 240), None, 1)),
            (T[1] + 0.56 * d1, ('다 바뀐다', WHITE, (200, 30, 28), None, 0))]

def screen_at(t, T, dur):
    cards = intro_cards(T, dur); k = max(j for j, (s, _) in enumerate(cards) if t >= s)
    s0, c = cards[k]; lt = t - s0
    if c == 'dot':
        im = Image.new('RGB', (SW, SH), (4, 4, 6)); d = ImageDraw.Draw(im)
        q = 0.5 + 0.5 * np.sin(lt * 14); r = 10 + 8 * q
        d.ellipse((SW / 2 - r, SH / 2 - r, SW / 2 + r, SH / 2 + r), fill=(int(150 + 100 * q), 30, 30))
        return im, (60, 10, 10)
    txt, fg, b, dot, stk = c
    pop = 1.0 + 0.10 * (1 - ease(lt / 0.18))      # 툭 튀어나오는 스케일
    im = scr_text(txt, fg, b, dot=dot, strike=(ease((lt - 0.12) / 0.22) if stk else 0))
    if pop > 1.001:
        z = im.resize((int(SW * pop), int(SH * pop)), Image.BILINEAR); ox, oy = (z.width - SW) // 2, (z.height - SH) // 2
        im = z.crop((ox, oy, ox + SW, oy + SH))
    if lt < 0.08 and k > 0: im = glitch(im, 1 - lt / 0.08, int(s0 * 100))
    if stk and 0.3 < lt < 0.38: im = glitch(im, 0.6, 99)
    return im, b

def intro_frame(t, T, dur):
    B = lap_base(); scr, bcol = screen_at(t, T, dur)
    a = np.asarray(scr, np.float32) / 255; mean = a.reshape(-1, 3).mean(0)
    img = B['base'].copy()
    # 화면 빛: 블룸 + 키보드 반사
    big = Image.new('RGB', (W, H)); big.paste(scr, (SX, SY))
    bloom = np.asarray(big.resize((W // 8, H // 8), Image.BILINEAR).filter(ImageFilter.GaussianBlur(14)).resize((W, H), Image.BILINEAR), np.float32) / 255
    img += bloom * 0.55
    img += (B['alb'] * 1.0 + B['keys'] * 0.0)[..., None] * 0.35 + (B['alb'][..., None] * 5.5 * B['fall'][..., None]) * mean[None, None, :]
    # 베젤 + 화면
    img[SY - 22:SY + SH + 26, SX - 22:SX + SW + 22] = 0.012
    img[SY - 24:SY - 21, SX - 22:SX + SW + 22] = 0.10; img[SY - 22:SY + SH + 26, SX - 24:SX - 21] = 0.07; img[SY - 22:SY + SH + 26, SX + SW + 21:SX + SW + 24] = 0.07
    img[SY + SH + 26:SY + SH + 46, SX - 60:SX + SW + 60] = 0.03 + 0.25 * mean[None, None, :]   # 힌지
    img[SY:SY + SH, SX:SX + SW] = a * 0.96 + 0.02
    # 화면 위 반사 살짝
    img[SY:SY + SH, SX:SX + SW] += np.linspace(0.05, 0, SH)[:, None, None] * 0.6
    img = np.clip(img, 0, 1)
    # 핸드헬드 푸시인 + 마지막 줌인 전환
    end = dur - t; zin = ease((0.36 - end) / 0.36) if end < 0.36 else 0
    z = 1.0 + 0.045 * t / dur + 2.6 * zin ** 2
    cx = W / 2 + 6 * np.sin(t * 1.3); cy = (SY + SH / 2) * (0.25 + 0.75 * min(1, z - 1)) + 900 * (1 - (0.25 + 0.75 * min(1, z - 1))) + 5 * np.cos(t * 1.7)
    im = Image.fromarray((img * 255).astype(np.uint8))
    cw, ch = W / z, H / z
    im = im.crop((cx - cw / 2, cy - ch / 2, cx + cw / 2, cy + ch / 2)).resize((W, H), Image.BILINEAR)
    g = B['grain'][int(t * 30) % 6]
    arr = np.asarray(im, np.float32) + np.repeat(np.repeat(g, 2, 0), 2, 1)[..., None] * 7
    if zin > 0.55: arr = arr + (255 - arr) * ((zin - 0.55) / 0.45) ** 1.5    # 흰 플래시
    im = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8)).convert('RGBA')
    d = ImageDraw.Draw(im)
    if zin < 0.3:
        al = int(255 * min(1, t / 0.3) * (1 - zin / 0.3))
        ctext(d, W / 2, 330, '2027 대출 규칙 × 12~1월 줍줍', XB, 46, 900, alpha=al)
    return im


@scene(None, 0, [('[o]2027년 1월 1일[/]부터', '이천이십칠 년 일월 일일부터,'),
                 ('[r]대출 규칙[/]이 바뀌어요', '대출 규칙이 싹 바뀌어요.')])
def s0(t, T):
    return None

# 1. 훅 — D-30
@scene('c8', 1, [('모르면 [r]한도 깎이는[/] 4가지 + [o]줍줍[/] 보너스', '모르면 한도 깎이는 네 가지, 줍줍 보너스까지!')])
def s1(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('D-30', '2027.1.1 시행'), ['내년부터 [r]대출 규칙[/]', '이렇게 바뀝니다'])
    # 달력 카드: 2026.12 → 2027.1 플립
    p = ease((t - 0.05) / 0.5)
    B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
    x0, y0, x1, y1 = 330, 640, 750, 1040
    bd.rounded_rectangle((x0, y0, x1, y1), 34, fill=(255, 255, 255, 245))
    bd.rounded_rectangle((x0, y0, x1, y0 + 120), 34, fill=RED); bd.rectangle((x0, y0 + 80, x1, y0 + 120), fill=RED)
    for rx in (x0 + 110, x1 - 110): bd.rounded_rectangle((rx - 12, y0 - 26, rx + 12, y0 + 30), 10, fill=(60, 70, 95))
    flip = t > 0.3
    top = '2027 · JAN' if flip else '2026 · DEC'; num = '1' if flip else '2'
    f1 = F(BLACK, 52); bd.text(((x0 + x1) / 2 - bd.textlength(top, font=f1) / 2, y0 + 30), top, font=f1, fill=WHITE)
    f2 = F(BLACK, 250); bd.text(((x0 + x1) / 2 - bd.textlength(num, font=f2) / 2, y0 + 120), num, font=f2, fill=NAVY)
    sq = abs(np.cos(np.pi * max(0, min(1, (t - 0.05) / 0.5))))
    if 0 < p < 1:  # 넘김 효과: 세로 찌그러짐
        crop = B.crop((x0, y0 - 30, x1, y1)); hh = max(2, int(crop.height * sq))
        B = Image.new('RGBA', (W, H)); B.alpha_composite(crop.resize((crop.width, hh)), (x0, int((y0 - 30 + y1) / 2 - hh / 2)))
    L.alpha_composite(B)
    d = ImageDraw.Draw(L)
    put_stamp(L, stamp_img('D-30', RED, 96, -10), 0.75, t, 790, 1030)
    if t > 1.3:
        q = ease((t - 1.3) / 0.3); s = '한도·전세 4가지 + 줍줍 보너스'; f = F(XB, 40); sw = d.textlength(s, font=f)
        d.rounded_rectangle((540 - sw / 2 - 28, 1105, 540 + sw / 2 + 28, 1177), 36, fill=ORG + (int(255 * q),))
        d.text((540 - sw / 2, 1115), s, font=f, fill=WHITE + (int(255 * q),))
    foot(d, '※ 2026.12.2 기준 · 금융위 8.13 대책 등 발표 내용 정리', 1235)
    return L


# 2. ① DSR 소득 평균
@scene('c11', -1, [('첫째, [o]DSR 소득[/] 계산법', '첫째, 디에스알 소득 계산법.'),
                   ('소득이 [r]20%[/] 넘게 뛰면 [o]2년 평균[/]', '소득이 이십 퍼센트 넘게 뛰면 이 년,'),
                   ('[r]30%[/] 넘게 뛰면 [o]3년 평균[/]으로 봐요', '삼십 퍼센트 넘으면 삼 년 평균으로 봐요.'),
                   ('[r]성과급 한도 뻥튀기[/]는 이제 끝', '성과급 한도 뻥튀기는 이제 끝.')])
def s2(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('①', 'DSR 소득 계산'), ['[r]성과급[/] 받은 분 주의'], chipcol=(70, 96, 150))
    rows = [('상승률 20% 이하', '최근 1년 소득', BLUE, 0), ('20% 초과', '최근 2년 평균', ORG, 1), ('30% 초과', '최근 3년 평균', RED, 2)]
    for k, (a, b, col, ci) in enumerate(rows):
        r = ease((t - T[ci] - 0.15) / 0.35)
        if r <= 0: continue
        y = 492 + k * 128
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, y, 910, y + 112), 26, fill=(255, 255, 255, 242))
        bd.rectangle((90, y + 22, 102, y + 90), fill=col)
        bd.text((130, y + 28), a, font=F(XB, 44), fill=NAVY)
        f = F(BLACK, 48); bd.text((880 - bd.textlength(b, font=f), y + 26), b, font=f, fill=col)
        paste(L, B, r)
    # 예시
    q = ease((t - T[3] + 0.6) / 0.4)
    if q > 0:
        P, _ = panel(90, 893, 910, 1195); L.alpha_composite(with_alpha(P, q)); d = ImageDraw.Draw(L); a = int(255 * q)
        d.text((125, 912), '예) 연봉 5천 → 5천 → 성과급으로 7천 (+40%)', font=F(XB, 34), fill=(225, 230, 242, a))
        bars = [('지금', 7000, GRAY), ('2027~', 5667, RED)]
        for k, (lb, v, col) in enumerate(bars):
            y = 978 + k * 96; bw = int(560 * v / 7000 * q)
            d.text((125, y + 8), lb, font=F(BLACK, 40), fill=WHITE + (a,))
            d.rounded_rectangle((290, y, 290 + bw, y + 70), 16, fill=col + (a,))
            s = f'{v:,}만'; d.text((300 + bw - d.textlength(s, font=F(BLACK, 40)) - 22, y + 10), s, font=F(BLACK, 40), fill=WHITE + (a,))
    d = ImageDraw.Draw(L)
    foot(d, '※ 3년 평균 예시 단순 계산 · 소득이 줄면 최근 1년 기준 / 출처: 금융위 8.13 대책', 1225)
    return L


# 3. ② 비거주 1주택자 전세대출
@scene('j1', 1, [('둘째, 수도권·규제지역에 [o]아파트 한 채[/] 있는데', '둘째, 수도권 규제지역 아파트 한 채 있는데,'),
                 ('그 집에 [r]한 번도 안 살고[/] 세 줬다면', '한 번도 안 살고 세 줬다면,'),
                 ('전세대출 [r]신규도 연장도[/] 막혀요', '전세대출 신규도, 연장도 막혀요.')])
def s3(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('②', '1주택자 전세대출'), ['[r]안 살아본 집[/] 있으면', '전세대출 [r]막혀요[/]'], chipcol=(70, 96, 150))
    items = [('수도권·규제지역 아파트 1채', '부부 합산 기준', 0), ('그 집은 세 주는 중', '임대 중', 1), ('부부 모두 실거주 이력 없음', '한 번도 안 살았다면', 1)]
    for k, (a, b, ci) in enumerate(items):
        r = ease((t - T[ci] - 0.15 - (k - 1 if ci == 1 else 0) * 0.45) / 0.35)
        if r <= 0: continue
        y = 628 + k * 140
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, y, 910, y + 128), 26, fill=(255, 255, 255, 242))
        check(bd, 120, y + 28, ORG)
        bd.text((220, y + 16), a, font=F(BLACK, 44), fill=NAVY); bd.text((222, y + 76), b, font=F(BOLD, 30), fill=(100, 110, 135))
        paste(L, B, r)
    put_stamp(L, stamp_img('신규·연장 불가', RED, 80, -7), T[2] + 0.1, t, 520, 1125)
    d = ImageDraw.Draw(L)
    foot(d, '※ 셋 다 해당할 때 · 부모·자녀에게 임대는 예외 / 출처: 금융위 8.13 대책', 1240)
    return L


# 4. ③ 보증비율
@scene('j2', -1, [('셋째, 1주택자 [o]전세 보증비율[/]도 줄어요', '셋째, 일주택자 전세 보증비율도 줄어요.'),
                  ('수도권 [o]80[/]→[r]70%[/], 그 외 [o]90[/]→[r]80%[/]', '수도권 팔십에서 칠십, 그 외 구십에서 팔십 퍼센트.'),
                  ('은행 부담↑ → [r]심사 깐깐[/]해져요', '그만큼 심사가 깐깐해져요.')])
def s4(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('③', '1주택자 전세 보증'), ['보증비율 [r]10%p[/] 다운'], chipcol=(70, 96, 150))
    P, _ = panel(90, 492, 910, 1110); L.alpha_composite(P); d = ImageDraw.Draw(L)
    groups = [('수도권·규제지역', 80, 70), ('그 외 지역', 90, 80)]
    base = 1000
    for g, (nm, a0, a1) in enumerate(groups):
        cx = 300 + g * 400
        r0 = ease((t - T[0] - 0.2 - g * 0.2) / 0.5); r1 = ease((t - T[1] - 0.1 - g * 0.35) / 0.5)
        for j, (v, col, rr) in enumerate(((a0, (120, 132, 160), r0), (a1, RED, r1))):
            if rr <= 0: continue
            x = cx - 120 + j * 130; h = int(v * 4.6 * rr)
            d.rounded_rectangle((x, base - h, x + 105, base), 16, fill=col)
            s = f'{v}%'; f = F(BLACK, 44); d.text((x + 52 - d.textlength(s, font=f) / 2, base - h - 58), s, font=f, fill=WHITE)
        f = F(XB, 36); d.text((cx - 55 - d.textlength(nm, font=f) / 2 + 52, base + 22), nm, font=f, fill=(225, 230, 242))
    lg = F(BOLD, 28)
    d.rounded_rectangle((130, 522, 156, 548), 6, fill=(120, 132, 160)); d.text((166, 518), '지금', font=lg, fill=GRAY)
    d.rounded_rectangle((260, 522, 286, 548), 6, fill=RED); d.text((296, 518), '2027.1.1~', font=lg, fill=GRAY)
    d = ImageDraw.Draw(L)
    foot(d, '※ 무주택자는 현행 유지 / 출처: 금융위 8.13 대책', 1135)
    return L


# 5. ④ 지방 스트레스 DSR
@scene('j0', 1, [('넷째, [o]지방 주담대[/] 스트레스 DSR 유예가', '넷째, 지방 주담대 스트레스 디에스알 유예가'),
                 ('[r]12월 31일[/]로 끝나요', '십이월 삼십일일로 끝나요.'),
                 ('연장 안 되면 가산금리 [o]0.75[/]→[r]1.5%[/]', '연장 안 되면 가산금리가 두 배, 일 점 오 퍼센트.'),
                 ('지방 매수 예정이면 [o]연내 계약[/] 체크!', '지방 매수 예정이면 연내 계약부터 체크하세요.')])
def s5(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('④', '지방 주담대 (서울·경기·인천 제외)'), ['유예 [r]12월 31일[/] 종료'], chipcol=(70, 96, 150))
    # 0.75 → 1.5?
    fa, fb = F(BLACK, 110), F(BLACK, 150)
    wa, wb = d.textlength('0.75%', font=fa), d.textlength('1.5%', font=fb); x = (W - (wa + 120 + wb)) / 2
    p0 = ease((t - T[1]) / 0.4)
    d.text((x, 520), '0.75%', font=fa, fill=WHITE + (int(255 * max(p0, .35)),))
    d.text((x, 655), '지금 (2단계)', font=F(XB, 32), fill=GRAY)
    p = ease((t - T[2]) / 0.4)
    if p > 0:
        a = int(255 * p)
        d.line((x + wa + 22, 588, x + wa + 76, 588), fill=GRAY + (a,), width=10); d.polygon(((x + wa + 76, 568), (x + wa + 102, 588), (x + wa + 76, 608)), fill=GRAY + (a,))
        d.text((x + wa + 120, 490), '1.5%', font=fb, fill=RED + (a,), stroke_width=6, stroke_fill=(10, 16, 34, a))
        d.text((x + wa + 130, 655), '연장 안 되면 (3단계)', font=F(XB, 32), fill=(255, 170, 160, a))
    q = ease((t - T[3]) / 0.35)
    if q > 0:
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, 760, 910, 1130), 28, fill=(255, 255, 255, 245))
        bd.text((130, 790), '그동안 유예 연장 때는', font=F(XB, 38), fill=(100, 110, 135))
        rows = ['연내 매매계약 + 계약금 납부', '→ 종전(2단계) 규정 적용']
        bd.text((130, 860), rows[0], font=F(BLACK, 50), fill=NAVY); bd.text((130, 935), rows[1], font=F(BLACK, 50), fill=GREEN)
        bd.text((130, 1030), '연장 여부는 이달 발표 확인 필수', font=F(XB, 38), fill=RED)
        paste(L, B, q)
    d = ImageDraw.Draw(L)
    foot(d, '※ 변동형 기준, 고정·주기형은 더 낮게 반영 / 출처: 금융위·은행연합회 (2026.6)', 1170)
    return L


# 6. 그대로 + 새로
@scene('c12', -1, [('반대로 [o]그대로[/]인 것도 있어요', '반대로 그대로인 것.'),
                   ('수도권 주담대 [o]최대 6억[/], 규제지역 [o]LTV 40%[/]', '수도권 주담대 최대 육억, 규제지역 엘티비 사십,'),
                   ('DSR 은행 [o]40%[/]·2금융 [o]50%[/]도 유지', '디에스알 사십, 오십 퍼센트도 그대로.'),
                   ('39세 이하는 [g]청년미래보금자리론[/] 1월 출시 목표', '대신 서른아홉 살 이하는 청년미래보금자리론이 일월 출시 목표예요.')])
def s6(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('유지', '안 바뀌는 것'), ['이건 [o]그대로[/]'], chipcol=(70, 96, 150))
    tiles = [('최대 6억', '수도권·규제 주담대', 1), ('LTV 40%', '규제지역', 1), ('DSR 40%', '은행권', 2), ('DSR 50%', '2금융권', 2)]
    for k, (a, b, ci) in enumerate(tiles):
        r = ease((t - T[ci] - 0.1 - (k % 2) * 0.3) / 0.35)
        if r <= 0: continue
        x = 90 + (k % 2) * 420; y = 495 + (k // 2) * 190
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((x, y, x + 400, y + 178), 26, fill=(255, 255, 255, 242))
        f = F(BLACK, 62); bd.text((x + 200 - bd.textlength(a, font=f) / 2, y + 22), a, font=f, fill=NAVY)
        f2 = F(BOLD, 32); bd.text((x + 200 - bd.textlength(b, font=f2) / 2, y + 112), b, font=f2, fill=(100, 110, 135))
        paste(L, B, r, dx=0)
    q = ease((t - T[3]) / 0.35)
    if q > 0:
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, 880, 910, 1150), 28, fill=GREEN + (240,))
        bd.text((125, 902), 'NEW  청년미래보금자리론', font=F(BLACK, 46), fill=WHITE)
        bd.text((125, 975), '만 39세 이하 생애최초 · 소득 7천 이하', font=F(XB, 34), fill=WHITE)
        bd.text((125, 1030), '4억 이하 비아파트 LTV 최대 80% (잠정)', font=F(XB, 34), fill=WHITE)
        bd.text((125, 1088), '2027년 1월 출시 목표 · 주금공', font=F(BOLD, 28), fill=(225, 255, 240))
        paste(L, B, q)
    d = ImageDraw.Draw(L)
    foot(d, '※ 6억은 주택가격 구간별로 더 낮을 수 있음 / 출처: 금융위·KB 8.13 정리', 1180)
    return L


# 7. 보너스 줍줍 막차
@scene('c9', 1, [('보너스! [o]줍줍[/], 지금이 [r]막차[/]일 수도', '보너스! 줍줍, 지금이 막차일 수도 있어요.'),
                 ('수도권 규제지역 줍줍을 [r]LH가 먼저 사서[/]', '수도권 규제지역 줍줍을 엘에이치가 먼저 사서'),
                 ('[o]공공임대[/]로 돌리는 걸 추진 중이거든요', '공공임대로 돌리는 걸 추진 중이거든요.'),
                 ('오늘 청량리 줍줍 [o]8.2억[/] vs 거래가 [r]15억대[/]', '오늘 청량리 줍줍이 팔 점 이억, 거래가는 십오억 대.')])
def s7(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('BONUS', '12~1월 줍줍'), ['[r]줍줍 막차[/]일 수도?'], chipcol=ORG)
    # 흐름도: 잔여물량 → (지금) 무주택 추첨 / (추진) LH 매입 → 공공임대
    r = ease((t - T[1]) / 0.4)
    if r > 0:
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, 492, 910, 852), 28, fill=(20, 34, 66, 230))
        bd.text((130, 512), '수도권 규제지역 잔여·취소 물량', font=F(XB, 36), fill=(225, 230, 242))
        bd.rounded_rectangle((130, 575, 470, 720), 22, fill=(255, 255, 255, 240))
        bd.text((155, 588), '지금', font=F(XB, 32), fill=(100, 110, 135)); bd.text((155, 636), '무주택 추첨', font=F(BLACK, 46), fill=NAVY)
        rr = ease((t - T[1] - 0.5) / 0.4)
        if rr > 0:
            a = int(255 * rr)
            bd.line((490, 647, 540, 647), fill=WHITE + (a,), width=10); bd.polygon(((540, 627), (566, 647), (540, 667)), fill=WHITE + (a,))
            bd.rounded_rectangle((580, 575, 870, 720), 22, fill=RED + (a,))
            bd.text((605, 588), '추진', font=F(XB, 32), fill=(255, 220, 215, a)); bd.text((605, 636), 'LH 우선매입', font=F(BLACK, 44), fill=WHITE + (a,))
        r3 = ease((t - T[2]) / 0.4)
        if r3 > 0:
            a = int(255 * r3)
            bd.text((130, 770), '→ 보편형 [공공임대]로 공급 (법령 개정 12월 추진)', font=F(XB, 32), fill=(255, 201, 40, a))
        paste(L, B, r, dx=0)
    q = ease((t - T[3]) / 0.4)
    if q > 0:
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, 880, 910, 1160), 28, fill=(255, 255, 255, 245))
        bd.text((125, 892), '청량리 롯데캐슬 하이루체 59㎡ · 1세대', font=F(XB, 36), fill=NAVY)
        bd.text((125, 952), '분양가', font=F(XB, 34), fill=(100, 110, 135)); bd.text((125, 994), '8.2억', font=F(BLACK, 80), fill=NAVY)
        bd.text((520, 952), '최근 거래가', font=F(XB, 34), fill=(100, 110, 135)); bd.text((520, 994), '15억대', font=F(BLACK, 80), fill=RED)
        bd.text((395, 1010), '→', font=F(BLACK, 70), fill=GRAY)
        paste(L, B, q)
    d = ImageDraw.Draw(L)
    foot(d, '※ 12/2 접수 · 서울 무주택 세대주 / 출처: 국토부 8월 공급대책, 청약홈·언론 보도', 1180)
    return L


# 8. 12~1월 캘린더
@scene('j3', -1, [('12월엔 [o]디에이치 반포124[/] 일반분양 [o]1,801가구[/]', '십이월엔 디에이치 반포 일이사, 일반분양만 천팔백 가구.'),
                  ('강북 [o]북서울 하늘채 시그니프[/]도 대기 중', '강북 북서울 하늘채 시그니프도 대기 중.'),
                  ('포기분은 [r]1~2월 줍줍[/]으로! [o]알림[/] 켜두세요', '포기분은 일이월 줍줍으로 나올 수 있으니, 청약홈 알림 켜두세요.')])
def s8(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    header(d, ('캘린더', '12월 ~ 1월'), ['이번 겨울 [o]체크할 단지[/]'], chipcol=ORG)
    rows = [('12월', '디에이치 반포124', '서초 · 일반분양 1,801가구', RED, 0),
            ('12월', '북서울 하늘채 시그니프', '강북 번동 · 모아타운', ORG, 1),
            ('12월', '서초 롯데캐슬 아트팰리스', '서초', ORG, 1),
            ('1~2월', '미계약·취소분 → 줍줍', '무순위 공고 수시 확인', GREEN, 2)]
    for k, (m, a, b, col, ci) in enumerate(rows):
        r = ease((t - T[ci] - 0.1 - (k - 1 if ci == 1 else 0) * 0.35) / 0.35)
        if r <= 0: continue
        y = 492 + k * 150
        B = Image.new('RGBA', (W, H)); bd = ImageDraw.Draw(B)
        bd.rounded_rectangle((90, y, 910, y + 134), 26, fill=(255, 255, 255, 242))
        bd.rounded_rectangle((115, y + 25, 265, y + 109), 20, fill=col)
        f = F(BLACK, 40); bd.text((190 - bd.textlength(m, font=f) / 2, y + 42), m, font=f, fill=WHITE)
        bd.text((295, y + 14), a, font=F(BLACK, 46), fill=NAVY); bd.text((297, y + 80), b, font=F(BOLD, 30), fill=(100, 110, 135))
        paste(L, B, r)
    if t > T[2] + 0.9:
        q = ease((t - T[2] - 0.9) / 0.3); s = '청약홈 알림 ON'; f = F(BLACK, 44); sw = d.textlength(s, font=f)
        d.rounded_rectangle((500 - sw / 2 - 30, 1110, 500 + sw / 2 + 30, 1186), 38, fill=GREEN + (int(255 * q),))
        d.text((500 - sw / 2, 1120), s, font=f, fill=WHITE + (int(255 * q),))
    foot(d, '※ 분양 일정은 바뀔 수 있음 / 출처: 직방·리얼투데이 12월 분양 예정 (11/27~30)', 1222)
    return L


# 9. CTA
@scene('c10', 1, [('줍줍·청약 당첨 후엔 [o]잔금[/]이 관건', '당첨 후엔 잔금이 관건이죠.'),
                  ('저희는 매매자금 [o]최대 65%[/]까지 진행해요', '저희는 매매자금 최대 육십오 퍼센트까지 진행해요.')] + (CTA_IG if V == 'ig' else CTA_YT))
def s9(t, T):
    L = Image.new('RGBA', (W, H)); d = ImageDraw.Draw(L)
    if t < T[2] - 0.05:
        header(d, ('당첨 후', '잔금 고민?'), ['매매자금 [o]최대 65%[/]'], chipcol=GREEN)
        p = ease((t - T[1] + 0.2) / 0.9); v = int(65 * p)
        s = f'{v}%'; f = F(BLACK, 260); tw = d.textlength(s, font=f)
        d.text(((W - tw) / 2, 560), s, font=f, fill=ORG, stroke_width=8, stroke_fill=(10, 16, 34))
        lf = F(XB, 40); lab = '청약·줍줍 당첨 시 실제 진행 가능'; d.text(((W - d.textlength(lab, font=lf)) / 2, 880), lab, font=lf, fill=GRAY)
        foot(d, '※ 개인 소득·신용·담보 조건에 따라 달라요', 1215)
        return L
    tt = t - T[2]
    if V == 'ig':
        header(d, ('팔로우', '+ 댓글'), ["댓글에 '[o]한도[/]'", '남기면 DM으로 보내드려요'], chipcol=ORG)
    else:
        header(d, ('구독', '+ 프로필 링크'), ['[o]채널 이름[/] 누르고', '프로필 링크 클릭'], chipcol=ORG)
    r = ease((tt - 0.1) / 0.4)
    P, pd = panel(100, 620, 900, 1110, fill=(255, 255, 255, 245)); L.alpha_composite(with_alpha(P, r)); d = ImageDraw.Draw(L)
    a = int(255 * r)
    d.text((150, 660), 'LTV연구소에서 확인', font=F(XB, 38), fill=NAVY + (a,))
    for k, s in enumerate(['우리 아파트 최대 한도', '부족한 금액까지', '2027 바뀐 규정 반영']):
        q = ease((tt - 0.4 - k * 0.3) / 0.3)
        if q <= 0: continue
        y = 760 + k * 105; aa = int(255 * q)
        d.ellipse((150, y, 206, y + 56), fill=GREEN + (aa,)); d.line((164, y + 29, 176, y + 41, 194, y + 17), fill=WHITE + (aa,), width=8)
        d.text((232, y + 2), s, font=F(BLACK, 46), fill=NAVY + (aa,))
    return L


# ---------- TTS ----------
def tts_all():
    from supertonic import TTS as T_
    tts = T_(model='supertonic-2'); st = tts.get_voice_style('M1')
    meta = {}
    for i, (_, _, chunks, _) in enumerate(SC):
        for j, (_, say) in enumerate(chunks):
            wav, _d = tts.synthesize(say, voice_style=st, speed=1.36, lang='ko')
            a = np.asarray(wav, np.float32).reshape(-1)
            sr = getattr(tts, 'sample_rate', 44100)
            thr = 0.02 * np.abs(a).max(); idx = np.where(np.abs(a) > thr)[0]
            a = a[max(0, idx[0] - int(0.03 * sr)): idx[-1] + int(0.08 * sr)]
            np.save(f'{TTS}/{i + 1:02d}_{j}.npy', a); meta[f'{i + 1:02d}_{j}'] = len(a) / sr
    meta['sr'] = sr
    json.dump(meta, open(f'{TTS}/meta.json', 'w'), indent=1); print(meta)


GAP, PRE, POST = 0.12, 0.3, 0.45
def timing(i):
    meta = json.load(open(f'{TTS}/meta.json'))
    chunks = SC[i - 1][2]; T = []; t = PRE
    for j in range(len(chunks)):
        T.append(t); t += meta[f'{i:02d}_{j}'] + GAP
    return T, t - GAP + POST


def frame(i, t):
    bgname, dirn, chunks, fn = SC[i - 1]; T, dur = timing(i)
    if bgname is None:
        fr = intro_frame(t, T, dur); d = ImageDraw.Draw(fr); logo(d); handle(d)
        return fr.convert('RGB'), dur
    fr = bg(bgname, t, dur, dirn)
    L = fn(t, T); d = ImageDraw.Draw(L); logo(d); handle(d)
    cur = max([j for j, s in enumerate(T) if t >= s - 0.05] or [0])
    subtitle(d, chunks[cur][0])
    fr.alpha_composite(with_alpha(L, 1 if i == 2 else ease(t / 0.22)))
    if i == 2 and t < 0.25:   # 인트로 흰 플래시에서 이어짐
        fr.alpha_composite(Image.new('RGBA', (W, H), (255, 255, 255, int(255 * (1 - ease(t / 0.25))))))
    return fr.convert('RGB'), dur


def render_scene(i):
    _, dur = timing(i); n = int(round(dur * FPS))
    tmp = f'{OUT}/s{i:02d}.tmp.mp4'; out = f'{OUT}/s{i:02d}.mp4'
    p = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '18', '-pix_fmt', 'yuv420p', '-r', str(FPS), tmp], stdin=subprocess.PIPE)
    for k in range(n):
        im, _ = frame(i, k / FPS); p.stdin.write(im.tobytes())
    p.stdin.close()
    if p.wait() == 0: os.replace(tmp, out)


def build():
    meta = json.load(open(f'{TTS}/meta.json')); sr = int(meta['sr'])
    OUTRO = os.path.abspath(f'{TOOLS}/../outro/outro_{V}.mp4')
    t0 = 0.0; starts = []; lst = []
    for i in range(1, len(SC) + 1):
        T, dur = timing(i); starts.append((i, t0, T)); lst.append(f"file '{OUT}/s{i:02d}.mp4'")
        # 실제 인코딩 길이 기준
        t0 += round(dur * FPS) / FPS
    main = t0; total = main + 8.0
    open(f'{OUT}/list.txt', 'w').write('\n'.join(lst + [f"file '{OUTRO}'"]))
    # 나레이션 트랙
    voice = np.zeros(int((total + 1) * sr), np.float32)
    for i, s0, T in starts:
        for j, tj in enumerate(T):
            a = np.load(f'{TTS}/{i:02d}_{j}.npy'); k = int((s0 + tj) * sr); voice[k:k + len(a)] += a[:len(voice) - k]
    voice = voice / (np.abs(voice).max() + 1e-9) * 0.92
    # BGM: countdown — 드롭=2장면(①) 시작, 리프트=7장면(줍줍 보너스) 시작, sfx: 도장·딩
    drop = starts[2][1]; lift = starts[7][1]
    T0, d0_ = timing(1); cuts = [c[0] for c in intro_cards(T0, d0_)[1:]]
    sfx = [f'2:{c:.2f}' for c in cuts] + [f'1:{cuts[3] + 0.12:.2f}', f'2:{starts[1][1] - 0.3:.2f}', f'1:{starts[1][1] + 0.75:.2f}', f'1:{starts[3][1] + starts[3][2][2] + 0.2:.2f}', f'3:{starts[7][1] + 0.05:.2f}', f'3:{starts[8][1] + starts[8][2][2] + 0.9:.2f}']
    subprocess.run(['python3', f'{TOOLS}/bgm_countdown.py', f'{OUT}/bgm.wav', f'{total:.2f}', f'{drop:.2f}', f'{lift:.2f}', '127', ','.join(sfx)], check=True)
    with wave.open(f'{OUT}/bgm.wav') as w:
        bsr = w.getframerate(); ch = w.getnchannels()
        b = np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32).reshape(-1, ch) / 32768
    if bsr != sr:
        x = np.linspace(0, len(b) - 1, int(len(b) * sr / bsr)); b = np.stack([np.interp(x, np.arange(len(b)), b[:, c]) for c in range(ch)], 1)
    n = min(len(b), len(voice)); b = b[:n]; v = voice[:n]
    env = np.convolve(np.abs(v), np.ones(int(0.25 * sr)) / int(0.25 * sr), 'same'); env = env / (env.max() + 1e-9)
    duck = np.where(np.arange(n) / sr < main, 0.75 - 0.5 * np.clip(env * 4, 0, 1), 1.0)   # 엔딩은 BGM만
    b = b / (np.abs(b).max() + 1e-9) * 0.55
    mix = b * duck[:, None] + v[:, None]
    mix = mix[:int(total * sr)]; mix = mix / max(1.0, np.abs(mix).max() / 0.97)
    fade = int(1.2 * sr); mix[-fade:] *= np.linspace(1, 0, fade)[:, None]
    with wave.open(f'{OUT}/mix.wav', 'wb') as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr); w.writeframes((mix * 32767).astype(np.int16).tobytes())
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', f'{OUT}/list.txt', '-an', '-vf', f'fps={FPS},scale={W}:{H},setsar=1',
                    '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '20', '-pix_fmt', 'yuv420p', f'{OUT}/video.mp4'], check=True)
    final = f'{OUT}/final_{V}.mp4'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', f'{OUT}/video.mp4', '-i', f'{OUT}/mix.wav', '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-c:a', 'aac', '-b:a', '192k', '-shortest', '-movflags', '+faststart', final], check=True)
    print('built', final, round(total, 2), 'drop', round(drop, 2), 'lift', round(lift, 2))


if __name__ == '__main__':
    if CMD == 'tts': tts_all()
    elif CMD == 'snap':
        for i in (ONLY or range(1, len(SC) + 1)):
            T, dur = timing(i); im, _ = frame(i, dur - 0.1); im.save(f'{OUT}/snap{i:02d}.jpg', quality=88)
    elif CMD == 'render':
        for i in (ONLY or range(1, len(SC) + 1)): render_scene(i); print('scene', i, 'ok', flush=True)
    elif CMD == 'build': build()
