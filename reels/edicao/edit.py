import sys, os, subprocess, wave, math, re
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.abspath(__file__))
SRC = S + '/src'
W, H, FPS, SR = 1080, 1920, 30, 48000
GREEN = (10, 59, 36); NEON = (222, 255, 0); WHITE = (255, 255, 255); BLACK = (0, 0, 0)
FD = '/usr/share/fonts/opentype/inter/'
F_HL = FD + 'InterDisplay-BlackItalic.otf'
F_SUB = FD + 'Inter-ExtraBold.otf'
F_TAG = FD + 'Inter-Bold.otf'
TONEMAP = ("zscale=t=linear:npl=100,format=gbrpf32le,zscale=p=bt709,"
           "tonemap=tonemap=mobius:param=0.3:desat=0,zscale=t=bt709:m=bt709:r=tv,"
           "format=yuv420p,eq=saturation=1.06:contrast=1.03")
_fc = {}
def font(p, s):
    k = (p, s)
    if k not in _fc: _fc[k] = ImageFont.truetype(p, s)
    return _fc[k]

# ---------------------------------------------------------------- text rendering
def rich_line(line, base, accent):
    """split '*neon*' markup into [(text,color)]"""
    out, on = [], False
    for i, part in enumerate(line.split('*')):
        if part: out.append((part, accent if on else base))
        on = not on
    return out

def render_rich(text, fp, size, base, accent, stroke=0, stroke_col=BLACK, spacing=1.12, align='center'):
    f = font(fp, size)
    lines = [rich_line(l, base, accent) for l in text.split('\n')]
    widths = [sum(f.getlength(t) for t, _ in l) for l in lines]
    asc, desc = f.getmetrics()
    lh = int(size * spacing)
    w = int(max(widths)) + 2 * stroke + 8
    h = lh * (len(lines) - 1) + asc + desc + 2 * stroke + 4
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - widths[i]) / 2 if align == 'center' else stroke + 4
        y = stroke + i * lh
        for t, c in l:
            d.text((x, y), t, font=f, fill=c + (255,), stroke_width=stroke, stroke_fill=stroke_col + (255,))
            x += f.getlength(t)
    return im

def card(text, style='hl', size=None, maxw=1000):
    a = _card(text, style, size)
    if a.shape[1] > maxw:
        k = maxw / a.shape[1]
        a = cv2.resize(a, (maxw, int(a.shape[0] * k)), interpolation=cv2.INTER_AREA)
    return a

def _card(text, style='hl', size=None):
    if style == 'hl':        # dark green box, white text, neon accents, neon edge
        t = render_rich(text, F_HL, size or 76, WHITE, NEON)
        px, py, bg, edge = 40, 26, GREEN, NEON
    elif style == 'neon':    # neon box, dark green text
        t = render_rich(text, F_HL, size or 96, GREEN, WHITE)
        px, py, bg, edge = 44, 24, NEON, None
    elif style == 'item':    # checklist item
        t = render_rich(text, F_HL, size or 58, WHITE, NEON)
        px, py, bg, edge = 30, 16, GREEN, NEON
    elif style == 'tag':
        t = render_rich(text, F_TAG, size or 30, WHITE, NEON)
        px, py, bg, edge = 22, 10, GREEN, None
    tw, th = t.size
    extra = 70 if style == 'item' else 0
    w, h = tw + 2 * px + extra, th + 2 * py
    sh = 14
    im = Image.new('RGBA', (w + sh * 2, h + sh * 2), (0, 0, 0, 0))
    shadow = Image.new('RGBA', im.size, (0, 0, 0, 0))
    ImageDraw.Draw(shadow).rounded_rectangle((sh + 6, sh + 10, sh + w + 6, sh + h + 10), 22, fill=(0, 0, 0, 120))
    im = Image.alpha_composite(im, shadow.filter(ImageFilter.GaussianBlur(8)))
    d = ImageDraw.Draw(im)
    r = 18 if style != 'tag' else h // 2
    d.rounded_rectangle((sh, sh, sh + w, sh + h), r, fill=bg + (242 if style != 'neon' else 255,))
    if edge: d.rounded_rectangle((sh, sh, sh + 12, sh + h), 6, fill=edge + (255,))
    if style == 'tag':
        d.ellipse((sh + 14, sh + h / 2 - 7, sh + 28, sh + h / 2 + 7), fill=NEON + (255,))
        im.alpha_composite(t, (sh + px + 14, sh + py - 2))
        return np.array(im)
    if style == 'item':      # neon check badge
        cx, cy, rr = sh + px + 26, sh + h / 2, 24
        d.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=NEON + (255,))
        d.line([(cx - 11, cy + 1), (cx - 3, cy + 10), (cx + 12, cy - 9)], fill=GREEN + (255,), width=7, joint='curve')
        im.alpha_composite(t, (sh + px + extra, sh + py - 4))
    else:
        im.alpha_composite(t, (sh + px + (6 if edge else 0), sh + py - 6))
    return np.array(im)

KEYS = {'5', '5º', 'PREMIUM', '6,', '11,', '11', '15', 'KM', '22', 'PRIMEIRO', 'LOTE', 'LOTE,', 'LOTE.',
        'BIO.', 'BONÉ?', 'BONÉ,', 'PÓDIO', '28', '2027,', 'COMPETIR?', 'WARNOW.', 'WARNOW', 'KIDS.', 'CORRIDA,',
        'CAMINHADA,', 'LARGADA?', 'DIFERENCIAL', 'TERCEIRO', 'PREMIUM?', 'BÁSICO', 'KIT', 'SACOCHILA,',
        'TÉRMICO', 'OFICIAL', 'INSCRIÇÃO,', 'INSCRIÇÃO', 'INSCREVA', 'TRAJETO'}
def subtitle(text):
    words = text.upper().split()
    marked = ' '.join(('*' + w + '*') if w in KEYS else w for w in words).replace('* *', ' ')
    # wrap to max 2 lines of ~22 chars
    if len(text) > 24:
        ws = marked.split(' '); best = None
        for i in range(1, len(ws)):
            a, b = ' '.join(ws[:i]), ' '.join(ws[i:])
            sc = abs(len(a.replace('*', '')) - len(b.replace('*', '')))
            if best is None or sc < best[0]: best = (sc, a, b)
        a, b = best[1], best[2]
        # keep markup balanced on both lines
        if a.count('*') % 2: a += '*'; b = '*' + b
        marked = a + '\n' + b
    im = render_rich(marked, F_SUB, 64, WHITE, NEON, stroke=7, spacing=1.15)
    # soft shadow
    big = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0))
    a = np.array(im)[:, :, 3]
    sh = Image.fromarray(np.dstack([np.zeros_like(a)] * 3 + [(a * 0.55).astype(np.uint8)]), 'RGBA')
    big.alpha_composite(sh, (19, 21)); big = big.filter(ImageFilter.GaussianBlur(6))
    big.alpha_composite(im, (15, 15))
    return np.array(big)

# ---------------------------------------------------------------- compositing
def ease_out_back(x):
    c1, c3 = 1.70158, 2.70158
    return 1 + c3 * (x - 1) ** 3 + c1 * (x - 1) ** 2
def ease_io(x): return 0.5 - 0.5 * math.cos(math.pi * min(max(x, 0), 1))

def blit(frame, img, cx, cy, alpha=1.0, scale=1.0):
    if alpha <= 0.01: return
    if abs(scale - 1) > 0.005:
        img = cv2.resize(img, (max(1, int(img.shape[1] * scale)), max(1, int(img.shape[0] * scale))), interpolation=cv2.INTER_LINEAR)
    h, w = img.shape[:2]
    x0, y0 = int(cx - w / 2), int(cy - h / 2)
    fx0, fy0, fx1, fy1 = max(0, x0), max(0, y0), min(W, x0 + w), min(H, y0 + h)
    if fx1 <= fx0 or fy1 <= fy0: return
    sub = img[fy0 - y0:fy1 - y0, fx0 - x0:fx1 - x0]
    a = sub[:, :, 3:4].astype(np.float32) / 255 * alpha
    reg = frame[fy0:fy1, fx0:fx1].astype(np.float32)
    frame[fy0:fy1, fx0:fx1] = (reg * (1 - a) + sub[:, :, :3] * a).astype(np.uint8)

class El:
    def __init__(s, t0, t1, img, cx, cy, anim='pop', delay=0):
        s.t0, s.t1, s.img, s.cx, s.cy, s.anim = t0, t1, img, cx, cy, anim
    def draw(s, fr, t):
        if t < s.t0 or t >= s.t1: return
        a, sc, dy = 1.0, 1.0, 0
        k = (t - s.t0) / 0.22
        if s.anim == 'pop' and k < 1:
            sc = 0.6 + 0.4 * ease_out_back(k); a = min(1, k * 2.2)
        elif s.anim == 'slide' and k < 1:
            dy = (1 - ease_out_back(k)) * 60; a = min(1, k * 2)
        elif s.anim == 'sub':
            kk = (t - s.t0) / 0.10
            if kk < 1: sc = 0.92 + 0.08 * kk; a = kk
        out = (s.t1 - t) / 0.12
        if s.anim != 'sub' and out < 1: a *= out
        blit(fr, s.img, s.cx, s.cy + dy, a, sc)

# ---------------------------------------------------------------- video IO
def decode(src, a, n):
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.3f' % a, '-i', f'{SRC}/{src}.mov', '-frames:v', str(n),
           '-vf', TONEMAP + f',scale={W}:{H}', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE, bufsize=10 ** 8)
    last = None
    for i in range(n):
        b = p.stdout.read(W * H * 3)
        if len(b) < W * H * 3: break
        last = np.frombuffer(b, np.uint8).reshape(H, W, 3)
        yield last
    p.stdout.close(); p.wait()

def zoomed(fr, z, cx, cy):
    if z <= 1.001: return fr.copy()
    cw, ch = W / z, H / z
    x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
    M = np.float32([[z, 0, -x0 * z], [0, z, -y0 * z]])
    return cv2.warpAffine(fr, M, (W, H), flags=cv2.INTER_LINEAR)

def readwav(p):
    w = wave.open(p); return np.frombuffer(w.readframes(w.getnframes()), np.int16).astype(np.float32) / 32768

# ---------------------------------------------------------------- music + sfx
def synth_music(dur, bpm=124, seed=3):
    rng = np.random.default_rng(seed)
    n = int(dur * SR) + SR; out = np.zeros((n, 2), np.float32)
    beat = 60 / bpm; t = np.arange(int(SR * 0.5)) / SR
    kick = np.sin(2 * np.pi * (45 * t + 90 * (1 - np.exp(-t * 28)) / 28 * 1.0) ) * np.exp(-t * 9)
    kick = np.sin(2 * np.pi * np.cumsum(48 + 110 * np.exp(-t * 30)) / SR) * np.exp(-t * 8)
    noise = rng.standard_normal(int(SR * 0.3)).astype(np.float32)
    hat = np.diff(noise[:int(SR * 0.05)], prepend=0) * np.exp(-np.arange(int(SR * 0.05)) / SR * 90) * 0.25
    cl_t = np.arange(int(SR * 0.25)) / SR
    clap = (cv2.GaussianBlur(noise[:len(cl_t)].reshape(-1, 1), (1, 3), 0).ravel() - noise[:len(cl_t)] * 0.3) * np.exp(-cl_t * 22) * 0.5
    prog = [(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])]  # Am F C G
    mtof = lambda m: 440 * 2 ** ((m - 69) / 12)
    def add(sig, pos, gain=1.0, pan=0.0):
        i = int(pos * SR)
        if i >= n: return
        sig = sig[:n - i]
        out[i:i + len(sig), 0] += sig * gain * (1 - pan); out[i:i + len(sig), 1] += sig * gain * (1 + pan)
    nbeats = int(dur / beat) + 2
    for b in range(nbeats):
        tb = b * beat; bar = b // 4; root, chord = prog[bar % 4]
        intro = b < 4
        add(kick, tb, 0.9 if not intro else 0.0)
        if b % 2 == 1 and not intro: add(clap, tb, 0.55)
        add(hat, tb + beat / 2, 0.6, 0.3); add(hat, tb + beat * 0.25, 0.25, -0.3); add(hat, tb + beat * 0.75, 0.25, -0.3)
        # offbeat bass
        bt = np.arange(int(SR * beat * 0.45)) / SR; f = mtof(root - 12)
        bass = sum(np.sin(2 * np.pi * f * k * bt) / k for k in range(1, 6)) * np.minimum(1, bt * 200) * np.exp(-bt * 5)
        add(bass.astype(np.float32), tb + beat / 2, 0.22)
        # pluck arp 16ths
        for s in range(4):
            m = chord[(b * 4 + s) % 3] + (12 if s % 2 else 0)
            pt = np.arange(int(SR * 0.18)) / SR; fp = mtof(m + 12)
            pl = (np.sin(2 * np.pi * fp * pt) + 0.4 * np.sin(4 * np.pi * fp * pt)) * np.exp(-pt * 22)
            add(pl.astype(np.float32), tb + s * beat / 4, 0.07, 0.5 * (1 if s % 2 else -1))
        # pad on bar start
        if b % 4 == 0:
            pt = np.arange(int(SR * beat * 4)) / SR
            pad = sum(np.sin(2 * np.pi * mtof(m) * pt + np.sin(2 * np.pi * 0.3 * pt)) for m in chord)
            env = np.minimum(1, pt * 3) * np.minimum(1, (pt[-1] - pt) * 4)
            add((pad * env).astype(np.float32), tb, 0.035)
    # sidechain pump
    tt = np.arange(n) / SR; ph = (tt % beat) / beat
    out *= (0.55 + 0.45 * np.minimum(1, ph * 4))[:, None]
    out /= np.abs(out).max() + 1e-9
    return out[:int(dur * SR)]

def sfx_whoosh(d=0.32, seed=1):
    rng = np.random.default_rng(seed); n = int(SR * d); x = rng.standard_normal(n).astype(np.float32)
    t = np.arange(n) / n; out = np.zeros(n, np.float32); y = 0
    cut = 0.02 + 0.5 * np.sin(np.pi * t) ** 2
    for i in range(n): y += cut[i] * (x[i] - y); out[i] = y
    out = out * np.sin(np.pi * t) ** 1.5
    return out / np.abs(out).max()
def sfx_pop():
    t = np.arange(int(SR * 0.09)) / SR
    return (np.sin(2 * np.pi * np.cumsum(900 * np.exp(-t * 30) + 300) / SR) * np.exp(-t * 45)).astype(np.float32)
def sfx_impact():
    t = np.arange(int(SR * 1.2)) / SR
    boom = np.sin(2 * np.pi * np.cumsum(40 + 90 * np.exp(-t * 12)) / SR) * np.exp(-t * 3.5)
    rng = np.random.default_rng(5); nz = rng.standard_normal(len(t)) * np.exp(-t * 18) * 0.3
    return (boom + nz).astype(np.float32) / 1.2
def sfx_riser(d=1.0):
    rng = np.random.default_rng(9); n = int(SR * d); x = rng.standard_normal(n).astype(np.float32)
    t = np.arange(n) / n; out = np.zeros(n, np.float32); y = 0
    for i in range(n): y += (0.01 + 0.4 * t[i] ** 2) * (x[i] - y); out[i] = y
    return out * t ** 2 / (np.abs(out).max() + 1e-9)

# ---------------------------------------------------------------- build
SUB_Y = 1395
def build(name, segs, end, cover):
    # timeline
    t = 0; els = []; voice = []; sfx = []; vad = []; srt = []
    for sg in segs:
        n = int(round((sg['b'] - sg['a']) * FPS)); sg['n'] = n; sg['o'] = t
        a = sg['a']; m = lambda s, sg=sg: sg['o'] + (s - sg['a'])
        for (s0, s1, txt) in sg.get('subs', []):
            s1c = min(s1, sg['b'])
            if txt:
                els.append(El(m(s0), m(s1c), subtitle(txt), W / 2, sg.get('sub_y', SUB_Y), 'sub'))
                srt.append((m(s0), m(s1c), txt))
            vad.append((m(s0), m(s1c)))
        for c in sg.get('cards', []):
            s0, s1, txt, st, y = c[:5]; anim = c[5] if len(c) > 5 else 'pop'
            if s1 is None: s1 = sg['b']
            els.append(El(m(s0), m(s1), card(txt, st), W / 2, y, anim))
            sfx.append((m(s0), 'whoosh' if st != 'neon' else 'pop'))
        src = readwav(f"{SRC}/{sg['src']}.wav")
        seg = src[int(a * SR):int(a * SR) + int(n / FPS * SR)]
        seg = np.pad(seg, (0, int(n / FPS * SR) - len(seg)))
        f = int(0.012 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        voice.append(seg); t += n / FPS
    end_t0 = t; end_n = int(end['dur'] * FPS); total = t + end_n / FPS
    voice.append(np.zeros(int(end_n / FPS * SR), np.float32))
    voice = np.concatenate(voice)
    badge = card('DESAFIO *CAMINHOS DO WARNOW* 2027', 'tag')
    # ---- audio processing
    vp = f'{S}/out/{name}_voice.wav'; vp2 = f'{S}/out/{name}_voice_p.wav'
    wave_write(vp, voice[:, None])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vp, '-af',
                    'highpass=f=90,afftdn=nf=-28:nr=10,equalizer=f=3000:t=q:w=1.2:g=2.5,'
                    'acompressor=threshold=-20dB:ratio=3.5:attack=8:release=120:makeup=4,'
                    'loudnorm=I=-15:TP=-2:LRA=7,aresample=48000', '-ar', '48000', vp2], check=True)
    v = readwav(vp2)[:len(voice)]; v = np.pad(v, (0, len(voice) - len(v)))
    mus = synth_music(total + 0.5)[:len(voice)]
    # ducking envelope
    env = np.full(len(voice), 0.30, np.float32)
    for (s0, s1) in vad: env[int(s0 * SR):int(s1 * SR)] = 0.11
    env[int(end_t0 * SR):] = 0.55
    env = np.convolve(env, np.ones(int(SR * 0.15)) / int(SR * 0.15), mode='same')
    fin = int(SR * 0.6); fo = int(SR * 0.8)
    env[:fin] *= np.linspace(0, 1, fin); env[-fo:] *= np.linspace(1, 0, fo)
    mix = mus * env[:, None] + v[:, None] * 0.95
    W_, P_, I_ = sfx_whoosh(), sfx_pop(), sfx_impact()
    def put(sig, ts, g):
        i = int(ts * SR); sig = sig[:max(0, len(mix) - i)]; mix[i:i + len(sig)] += sig[:, None] * g
    for (ts, k) in sfx:
        put(W_ if k == 'whoosh' else P_, max(0, ts - 0.08), 0.10 if k == 'whoosh' else 0.16)
    put(sfx_riser(0.9), end_t0 - 0.9, 0.08); put(I_, end_t0, 0.28)
    for i, (dl, *_r) in enumerate(end['items']): put(W_, end_t0 + dl - 0.06, 0.07)
    mp = f'{S}/out/{name}_mix.wav'; wave_write(mp, mix)
    # ---- video
    outp = f'{S}/out/{name}.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}',
                            '-r', str(FPS), '-i', '-', '-i', mp,
                            '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', outp], stdin=subprocess.PIPE)
    fi = 0; last = None; cover_frame = None
    for si, sg in enumerate(segs):
        z0, z1 = sg.get('z', (1.0, 1.05)); cc = sg.get('c', (540, 800)); zd = sg.get('zd', None)
        for k, fr in enumerate(decode(sg['src'], sg['a'], sg['n'])):
            tl = k / FPS
            if zd: zz = z0 + (z1 - z0) * ease_io(tl / zd)
            else: zz = z0 + (z1 - z0) * (k / max(1, sg['n'] - 1))
            ccx, ccy = cc(tl) if callable(cc) else cc
            f2 = zoomed(fr, zz, ccx, ccy); last = f2
            tg = sg['o'] + tl
            if si == cover.get('seg') and abs(tl - cover['t']) < 0.5 / FPS: cover_frame = f2.copy()
            # flash on segment start (except first)
            if si > 0 and k < 2 and sg.get('flash', False):
                f2 = cv2.addWeighted(f2, 0.55 if k == 0 else 0.8, np.full_like(f2, 255), 0.45 if k == 0 else 0.2, 0)
            if sg.get('badge', True): blit(f2, badge, 60 + badge.shape[1] / 2, 210, 1.0)
            for e in els: e.draw(f2, tg)
            enc.stdin.write(f2.tobytes()); fi += 1
        # pad if decode was short
        while fi < int(round((sg['o'] + sg['n'] / FPS) * FPS)):
            enc.stdin.write(last.tobytes()); fi += 1
    # end card
    bg = cv2.GaussianBlur(last, (0, 0), 28).astype(np.float32)
    tint = np.array(GREEN, np.float32)
    ends = []
    for (dl, txt, st, y) in end['items']:
        ends.append(El(dl, 99, card(txt, st) if st != 'plain' else
                       np.array(render_rich(txt, F_HL, 50, WHITE, NEON)), W / 2, y, 'slide'))
    for k in range(end_n):
        tl = k / FPS; kk = min(1, tl / 0.35)
        fr = (bg * (1 - 0.82 * kk) + tint * 0.82 * kk).astype(np.uint8)
        # neon accent bars
        bw = int(ease_io(tl / 0.5) * 760)
        if bw > 0:
            cv2.rectangle(fr, (W // 2 - bw // 2, 470), (W // 2 + bw // 2, 478), NEON, -1)
            cv2.rectangle(fr, (W // 2 - bw // 2, 1440), (W // 2 + bw // 2, 1448), NEON, -1)
        for e in ends: e.draw(fr, tl)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    # srt
    def ts(x): return '%02d:%02d:%02d,%03d' % (x // 3600, x % 3600 // 60, int(x % 60), int(round((x % 1) * 1000)) % 1000)
    with open(f'{S}/out/{name}.srt', 'w') as fh:
        for i, (a, b, txt) in enumerate(srt, 1): fh.write(f'{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n')
    # cover
    make_cover(name, cover_frame if cover_frame is not None else last, cover)
    print(name, 'done', round(total, 2), 's')

def wave_write(p, x):
    x = np.clip(x, -1, 1); w = wave.open(p, 'wb'); w.setnchannels(x.shape[1]); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((x * 32767).astype(np.int16).tobytes()); w.close()

def make_cover(name, fr, cv):
    im = Image.fromarray(fr).convert('RGBA')
    # gradient bottom for legibility
    g = np.zeros((H, W, 4), np.uint8); ys = np.arange(H)
    a = np.clip((ys - 950) / 500, 0, 1) * 215
    g[:, :, 0], g[:, :, 1], g[:, :, 2] = GREEN; g[:, :, 3] = a[:, None]
    im = Image.alpha_composite(im, Image.fromarray(g, 'RGBA'))
    t = Image.fromarray(card(cv['title'], 'neon', cv.get('size', 104)))
    im.alpha_composite(t, ((W - t.width) // 2, cv.get('y', 1080)))
    if cv.get('sub'):
        s = Image.fromarray(card(cv['sub'], 'hl', 60))
        im.alpha_composite(s, ((W - s.width) // 2, cv.get('y', 1080) + t.height + 4))
    b = Image.fromarray(card('DESAFIO *CAMINHOS DO WARNOW* 2027', 'tag', 34))
    im.alpha_composite(b, ((W - b.width) // 2, 300))
    im.convert('RGB').save(f'{S}/out/{name}_CAPA.jpg', quality=93)
