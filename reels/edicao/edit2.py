"""Reels Desafio Caminhos do Warnow 2027 — v2 (manual de marca)."""
import os, subprocess, math
import edit
edit.TONEMAP = ("zscale=t=linear:npl=140,format=gbrpf32le,zscale=p=bt709,tonemap=tonemap=hable:desat=0,"
                "zscale=t=bt709:m=bt709:r=tv,format=yuv420p,eq=contrast=1.12:brightness=0.025:saturation=1.08,"
                "vibrance=intensity=0.18,colorbalance=rm=0.02:bm=-0.02")
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from edit import (S, SRC, W, H, FPS, SR, decode, zoomed, blit, El, ease_io, ease_out_back,
                  synth_music, sfx_whoosh, sfx_pop, sfx_impact, sfx_riser, readwav, wave_write)

U = '/root/.claude/uploads/e2d16e51-6b1f-5d11-8842-f9324aab2239'
MATA = (5, 44, 20); SOL = (247, 187, 10); FOLHA = (171, 223, 114); BRANCO = (252, 252, 252)
F_HL = S + '/fonts/BarlowCondensed-BlackItalic.ttf'
F_SUB = S + '/fonts/BarlowCondensed-Bold.ttf'
F_SEMI = S + '/fonts/BarlowCondensed-SemiBold.ttf'
_fc = {}
def font(p, s):
    if (p, s) not in _fc: _fc[(p, s)] = ImageFont.truetype(p, s)
    return _fc[(p, s)]

# ------------------------------------------------------------------ brand assets
def _load_logo():
    im = Image.open(S + '/brand/logo.png').convert('RGBA'); a = np.array(im)
    a[:, :, 3] = np.clip((a[:, :, 3].astype(np.float32) - 200) * 255 / 55, 0, 255).astype(np.uint8)  # no shadow (manual)
    im = Image.fromarray(a); return im.crop(im.getbbox())
LOGO = _load_logo()
def logo(w): return np.array(LOGO.resize((w, int(LOGO.height * w / LOGO.width)), Image.LANCZOS))
def asset(name, w, box=None):
    im = Image.open(f'{S}/brand/{name}.png').convert('RGBA')
    if box: im = im.crop(box)
    im = im.crop(im.getbbox())
    return np.array(im.resize((w, int(im.height * w / im.width)), Image.LANCZOS))
DATE = lambda w=520: asset('data', w)
MODAL_ROWS = [(0, 0, 674, 172), (0, 172, 674, 362), (0, 362, 674, 577)]
def modal_row(i, w): return asset('modal', w, MODAL_ROWS[i])
def illustration(color, alpha):
    im = np.array(Image.open(S + '/brand/ilus_raw-1.png').convert('RGB'))[330:1452, 172:1870].astype(np.float32)
    m = np.clip((90 - np.linalg.norm(im - np.array(FOLHA, np.float32), axis=2)) / 40, 0, 1)
    out = np.zeros(im.shape[:2] + (4,), np.uint8); out[:, :, :3] = color; out[:, :, 3] = (m * 255 * alpha).astype(np.uint8)
    return out

# ------------------------------------------------------------------ typography
def rich(line, base, acc):
    out, on = [], False
    for p in line.split('*'):
        if p: out.append((p, acc if on else base))
        on = not on
    return out

def text_img(text, fp, size, base, acc, stroke=0, scol=MATA, lh=1.0):
    f = font(fp, size); lines = [rich(l, base, acc) for l in text.split('\n')]
    ws = [sum(f.getlength(t) for t, _ in l) for l in lines]; asc, desc = f.getmetrics()
    lhp = int(size * lh); w = int(max(ws)) + 2 * stroke + 16; h = lhp * (len(lines) - 1) + asc + desc + 2 * stroke
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i, l in enumerate(lines):
        x = (w - ws[i]) / 2
        for t, c in l:
            d.text((x, stroke + i * lhp), t, font=f, fill=c + (255,), stroke_width=stroke, stroke_fill=scol + (255,)); x += f.getlength(t)
    return im.crop(im.getbbox())

def fit(a, maxw=980):
    if a.shape[1] <= maxw: return a
    k = maxw / a.shape[1]; return cv2.resize(a, (maxw, int(a.shape[0] * k)), interpolation=cv2.INTER_AREA)

def card(text, style='hl', size=None):
    if style == 'hl':      # verde-mata block, white lettering, amarelo-sol accents + bar
        t = text_img(text, F_HL, size or 96, BRANCO, SOL, lh=0.95); bg, bar, px, py = MATA, SOL, 40, 26
    elif style == 'sol':   # amarelo-sol block, verde-mata lettering
        t = text_img(text, F_HL, size or 104, MATA, BRANCO, lh=0.95); bg, bar, px, py = SOL, None, 42, 22
    elif style == 'tag':
        t = text_img(text, F_SUB, size or 34, MATA, MATA); bg, bar, px, py = SOL, None, 18, 10
    tw, th = t.size; w, h = tw + 2 * px + (14 if bar else 0), th + 2 * py
    im = Image.new('RGBA', (w, h), bg + (255,)); d = ImageDraw.Draw(im)
    if bar: d.rectangle((0, 0, 13, h), fill=bar + (255,))
    im.alpha_composite(t, ((14 if bar else 0) + px, py))
    return fit(np.array(im))

def row(left, right, w=640, check=False):
    """row in the style of the manual's modality block: verde-mata square + white field"""
    h = int(w * (0.17 if check else 0.25)); lw = h if check else int(w * 0.36); k = h / 132
    im = Image.new('RGBA', (w, h), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    d.rounded_rectangle((lw - 20, 0, w, h), int(18 * k), fill=BRANCO + (255,)); d.rectangle((0, 0, lw, h), fill=MATA + (255,))
    if check:
        cx, cy = lw / 2, h / 2
        d.line([(cx - 30 * k, cy + 2 * k), (cx - 9 * k, cy + 24 * k), (cx + 32 * k, cy - 22 * k)], fill=SOL + (255,), width=int(16 * k), joint='curve')
    else:
        t = text_img(left, F_HL, int(84 * k), SOL, SOL); im.alpha_composite(t, (int((lw - t.width) / 2), int((h - t.height) / 2)))
    t = text_img(right, F_HL, int(64 * k), MATA, MATA); room = w - lw - int(50 * k)
    if t.width > room: t = t.resize((room, int(t.height * room / t.width)), Image.LANCZOS)
    im.alpha_composite(t, (lw + int(30 * k), int((h - t.height) / 2)))
    return np.array(im)

KEYS = {'5', '5º', 'PREMIUM', 'PREMIUM?', '6,', '11', '15', 'KM', '22', 'PRIMEIRO', 'LOTE', 'LOTE,', 'LOTE.', 'BIO.',
        'BONÉ?', 'BONÉ,', 'PÓDIO', '28', '2027,', 'COMPETIR?', 'WARNOW.', 'WARNOW', 'KIDS.', 'CORRIDA,', 'CAMINHADA,',
        'LARGADA?', 'DIFERENCIAL', 'TERCEIRO', 'BÁSICO', 'KIT', 'SACOCHILA,', 'TÉRMICO', 'OFICIAL', 'TRAJETO', 'PROVA.'}
def subtitle(text):
    ws = text.upper().split()
    m = ' '.join(('*' + w + '*') if w in KEYS else w for w in ws).replace('* *', ' ')
    if len(text) > 22:
        parts = m.split(' '); best = None
        for i in range(1, len(parts)):
            a, b = ' '.join(parts[:i]), ' '.join(parts[i:]); sc = abs(len(a) - len(b))
            if best is None or sc < best[0]: best = (sc, a, b)
        a, b = best[1:]
        if a.count('*') % 2: a += '*'; b = '*' + b
        m = a + '\n' + b
    im = text_img(m, F_SUB, 76, BRANCO, SOL, stroke=8, scol=MATA, lh=1.02)
    big = Image.new('RGBA', (im.width + 30, im.height + 30), (0, 0, 0, 0)); a = np.array(im)[:, :, 3]
    sh = Image.fromarray(np.dstack([np.zeros_like(a)] * 3 + [(a * 0.5).astype(np.uint8)]), 'RGBA')
    big.alpha_composite(sh, (18, 20)); big = big.filter(ImageFilter.GaussianBlur(5)); big.alpha_composite(im, (15, 15))
    return np.array(big)

def make(spec):
    kind = spec[0]
    if kind == 'logo': return logo(spec[1])
    if kind == 'date': return DATE(spec[1])
    if kind == 'modal': return modal_row(spec[1], spec[2])
    if kind == 'row': return row(*spec[1:])
    return card(*spec)

# ------------------------------------------------------------------ face analysis
_det = None
def faces(src, a, n, zfun, cfun):
    """returns list of (t_rel, x0,y0,x1,y1) face boxes in output coords (incl. cap above forehead)"""
    global _det
    if _det is None: _det = cv2.FaceDetectorYN.create(S + '/yunet.onnx', '', (270, 480), 0.55)
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.3f' % a, '-i', f'{SRC}/{src}.mov', '-frames:v', str(n),
           '-vf', 'scale=270:480', '-pix_fmt', 'bgr24', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout; out = []
    for k in range(0, len(raw) // (270 * 480 * 3), 3):
        fr = np.frombuffer(raw[k * 388800:(k + 1) * 388800], np.uint8).reshape(480, 270, 3)
        _, f = _det.detect(fr)
        if f is None: continue
        x, y, w, h = (f[0, :4] * 4)
        y_top = y - 0.6 * h; x -= 0.18 * w; w *= 1.36           # include the cap
        z = zfun(k / FPS); cx, cy = cfun(k / FPS)
        cw, ch = W / z, H / z; x0 = min(max(cx - cw / 2, 0), W - cw); y0 = min(max(cy - ch / 2, 0), H - ch)
        out.append((k / FPS, (x - x0) * z, (y_top - y0) * z, (x + w - x0) * z, (y + h - y0) * z))
    return out

# ------------------------------------------------------------------ transitions
def wipe(fr, k, n=9):
    """diagonal amarelo-sol band sweeping across (brand transition)"""
    if k >= n: return fr
    p = k / (n - 1); x = -700 + p * (W + 1400); sk = 500
    poly = np.array([[x, 0], [x + 420, 0], [x + 420 - sk, H], [x - sk, H]], np.int32)
    cv2.fillPoly(fr, [poly], SOL)
    poly2 = poly + np.array([[-120, 0]] * 4); poly2[1, 0] = poly2[0, 0] + 60; poly2[2, 0] = poly2[3, 0] + 60
    cv2.fillPoly(fr, [poly2.astype(np.int32)], MATA)
    return fr

# ------------------------------------------------------------------ b-roll (edição anterior)
def broll_frames(name, t, n, cx=0.5):
    path = [f for f in os.listdir(U) if f.endswith(name + '.mp4')][0]
    cmd = ['ffmpeg', '-v', 'error', '-ss', '%.3f' % t, '-i', f'{U}/{path}', '-frames:v', str(n),
           '-vf', 'scale=-2:960', '-pix_fmt', 'rgb24', '-f', 'rawvideo', '-']
    raw = subprocess.run(cmd, capture_output=True).stdout
    sw = len(raw) // (960 * 3 * n) if n else 720
    frs = []
    for k in range(n):
        fr = np.frombuffer(raw[k * sw * 960 * 3:(k + 1) * sw * 960 * 3], np.uint8).reshape(960, sw, 3)
        x0 = int((sw - 540) * cx); frs.append(fr[:, x0:x0 + 540])
    aud = subprocess.run(['ffmpeg', '-v', 'error', '-ss', '%.3f' % t, '-i', f'{U}/{path}', '-t', '%.3f' % (n / FPS),
                          '-ac', '1', '-ar', str(SR), '-f', 's16le', '-'], capture_output=True).stdout
    return frs, np.frombuffer(aud, np.int16).astype(np.float32) / 32768

def broll_render(small, k, n):
    z = 1.0 + 0.07 * k / max(1, n - 1)
    fr = cv2.resize(small, (W, H), interpolation=cv2.INTER_CUBIC)
    fr = zoomed(fr, z, W / 2, H / 2)
    f = fr.astype(np.float32); g = f.mean(2, keepdims=True)
    f = f * 0.9 + g * 0.1; f = f * 0.92 + np.array(MATA, np.float32) * 0.08
    return np.clip(f, 0, 255).astype(np.uint8)

# ------------------------------------------------------------------ build
SUB_Y = 1400; MARGIN = 40; SUB_MAX = 1575
def build(name, segs, end):
    t = 0; els = []; voice = []; amb = []; sfx = []; vad = []; srt = []; report = []
    logo_small = logo(180); LOGO_BOX = (44, 176, 224, 176 + logo_small.shape[0])
    tag_prev = card('EDIÇÃO ANTERIOR', 'tag', 40)
    for sg in segs:
        n = int(round((sg['b'] - sg['a']) * FPS)); sg['n'] = n; sg['o'] = t
        z0, z1 = sg.get('z', (1.0, 1.05)); zd = sg.get('zd'); cc = sg.get('c', (540, 760))
        sg['zf'] = (lambda tl, z0=z0, z1=z1, zd=zd, n=n: z0 + (z1 - z0) * (ease_io(tl / zd) if zd else min(1, tl * FPS / max(1, n - 1))))
        sg['cf'] = (lambda tl, cc=cc: cc(tl) if callable(cc) else cc)
        fb = faces(sg['src'], sg['a'], n, sg['zf'], sg['cf'])
        # b-roll windows: no face there
        sg['br'] = []
        for (bn, bt, r0, r1, bcx) in sg.get('broll', []):
            k0, k1 = int(round((r0 - sg['a']) * FPS)), int(round((r1 - sg['a']) * FPS))
            frs, au = broll_frames(bn, bt, k1 - k0, bcx); sg['br'].append((k0, k1, frs, au))
            fb = [f for f in fb if not (k0 / FPS <= f[0] < k1 / FPS)]
        if sg.get('freeze') is not None: fb = [f for f in fb if f[0] <= sg['freeze'] - sg['a'] + 0.1]
        sg['faces'] = fb
        def chin(r0, r1, sg=sg):  # max chin y (output) in relative window
            v = [f[4] for f in sg['faces'] if r0 - 0.15 <= f[0] <= r1 + 0.15]
            return max(v) if v else 0
        sg['logo_hit'] = [f[0] for f in fb if f[1] < LOGO_BOX[2] + 15 and f[2] < LOGO_BOX[3] + 15]
        m = lambda s, sg=sg: sg['o'] + (s - sg['a'])
        # cards: shift each group below the chin
        cards = []
        for c in sg.get('cards', []):
            s0, s1, spec, y = c[:4]; anim = c[4] if len(c) > 4 else 'pop'; grp = c[5] if len(c) > 5 else id(c)
            s1 = sg['b'] if s1 is None else s1
            img = make(spec); cards.append([s0, s1, img, y, anim, grp, spec])
        shifts = {}
        for s0, s1, img, y, anim, grp, spec in cards:
            top = y - img.shape[0] / 2; need = chin(s0 - sg['a'], min(s1, sg['b']) - sg['a']) + MARGIN - top
            shifts[grp] = max(shifts.get(grp, 0), need, 0)
        placed = []
        for s0, s1, img, y, anim, grp, spec in cards:
            yy = y + shifts[grp]; placed.append((s0, s1, yy + img.shape[0] / 2))
            els.append(El(m(s0), m(s1), img, W / 2, yy, anim))
            sfx.append((m(s0), 'pop' if spec[0] in ('sol', 'date', 'logo') else 'whoosh'))
            if shifts[grp] > 0: report.append(f"{name}:{sg['src']} card {str(spec)[:28]} -> +{shifts[grp]:.0f}px")
        for (s0, s1, txt) in sg.get('subs', []):
            s1c = min(s1, sg['b']); vad.append((m(s0), m(s1c)))
            if not txt: continue
            im = subtitle(txt); hh = im.shape[0]
            low = max([b for (a0, a1, b) in placed if a0 < s1c and a1 > s0] + [chin(s0 - sg['a'], s1c - sg['a'])])
            y = max(sg.get('sub_y', SUB_Y), low + 22 + hh / 2)
            if y > SUB_MAX: report.append(f'!! {name}:{sg["src"]} subtitle "{txt}" at {y:.0f}'); y = SUB_MAX
            els.append(El(m(s0), m(s1c), im, W / 2, y, 'sub')); srt.append((m(s0), m(s1c), txt))
        # audio
        src = readwav(f"{SRC}/{sg['src']}.wav"); L = int(n / FPS * SR)
        seg = src[int(sg['a'] * SR):int(sg['a'] * SR) + L]; seg = np.pad(seg, (0, L - len(seg)))
        f = int(0.012 * SR); seg[:f] *= np.linspace(0, 1, f); seg[-f:] *= np.linspace(1, 0, f)
        ab = np.zeros(L, np.float32)
        for k0, k1, frs, au in sg['br']:
            i0 = int(k0 / FPS * SR); au = au[:L - i0].copy(); fl = min(len(au), int(0.15 * SR))
            if fl: au[:fl] *= np.linspace(0, 1, fl); au[-fl:] *= np.linspace(1, 0, fl)
            ab[i0:i0 + len(au)] += au
            els.append(El(m(sg['a'] + k0 / FPS), m(sg['a'] + k1 / FPS), tag_prev, 50 + tag_prev.shape[1] / 2,
                          LOGO_BOX[3] + 50, 'slide'))
        voice.append(seg); amb.append(ab); t += n / FPS
    end_t0 = t; end_n = int(end['dur'] * FPS); total = t + end_n / FPS
    voice.append(np.zeros(int(end_n / FPS * SR), np.float32)); amb.append(np.zeros(int(end_n / FPS * SR), np.float32))
    voice = np.concatenate(voice); amb = np.concatenate(amb)
    # ---- audio mix
    os.makedirs(S + '/out2', exist_ok=True)
    vp, vp2 = f'{S}/out2/{name}_v.wav', f'{S}/out2/{name}_vp.wav'; wave_write(vp, voice[:, None])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', vp, '-af',
                    'highpass=f=90,afftdn=nf=-28:nr=10,equalizer=f=3000:t=q:w=1.2:g=2.5,'
                    'acompressor=threshold=-20dB:ratio=3.5:attack=8:release=120:makeup=4,loudnorm=I=-15:TP=-2:LRA=7',
                    '-ar', str(SR), vp2], check=True)
    v = readwav(vp2)[:len(voice)]; v = np.pad(v, (0, len(voice) - len(v)))
    mus = synth_music(total + 0.5)[:len(voice)]
    env = np.full(len(voice), 0.30, np.float32)
    for (s0, s1) in vad: env[int(s0 * SR):int(s1 * SR)] = 0.11
    env[int(end_t0 * SR):] = 0.55
    kk = int(SR * 0.15); env = np.convolve(env, np.ones(kk) / kk, mode='same')
    env[:int(SR * .6)] *= np.linspace(0, 1, int(SR * .6)); env[-int(SR * .8):] *= np.linspace(1, 0, int(SR * .8))
    dry = np.repeat((v * 0.95 + amb * 0.16)[:, None], 2, axis=1)
    mix = mus * env[:, None] + dry
    Wh, Po, Im = sfx_whoosh(), sfx_pop(), sfx_impact()
    def put(sig, ts, g):
        i = max(0, int(ts * SR)); sig = sig[:max(0, len(mix) - i)]; mix[i:i + len(sig)] += sig[:, None] * g; dry[i:i + len(sig)] += sig[:, None] * g
    for ts, k in sfx: put(Wh if k == 'whoosh' else Po, ts - 0.08, 0.10 if k == 'whoosh' else 0.15)
    for sg in segs:
        if sg.get('wipe'): put(Wh, sg['o'] - 0.12, 0.12)
    put(sfx_riser(0.9), end_t0 - 0.9, 0.08); put(Im, end_t0, 0.28)
    mp = f'{S}/out2/{name}_mix.wav'; wave_write(mp, mix); dp = f'{S}/out2/{name}_dry.wav'; wave_write(dp, dry)
    # ---- video
    outp = f'{S}/out2/{name}.mp4'
    enc = subprocess.Popen(['ffmpeg', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS),
                            '-i', '-', '-i', mp, '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', '48000',
                            '-c:v', 'libx264', '-preset', 'medium', '-crf', '18', '-profile:v', 'high', '-pix_fmt', 'yuv420p',
                            '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709',
                            '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', '-shortest', outp], stdin=subprocess.PIPE)
    last = None
    for si, sg in enumerate(segs):
        for k, fr in enumerate(decode(sg['src'], sg['a'], sg['n'])):
            tl = k / FPS; cx, cy = sg['cf'](tl)
            fz = sg.get('freeze')
            if fz is not None:
                if tl <= fz - sg['a']: held = fr
                else: fr = held
            f2 = zoomed(fr, sg['zf'](tl), cx, cy)
            for k0, k1, frs, au in sg['br']:
                if k0 <= k < k1 and k - k0 < len(frs): f2 = broll_render(frs[k - k0], k - k0, k1 - k0)
            last = f2
            dmin = min([abs(tl - h) for h in sg['logo_hit']] + [9])
            lv = min(1.0, max(0.0, (dmin - 0.2) / 0.2))
            if sg['br'] and any(k0 <= k < k1 for k0, k1, _, _ in sg['br']): lv = 1.0
            if lv > 0: blit(f2, logo_small, LOGO_BOX[0] + logo_small.shape[1] / 2, LOGO_BOX[1] + logo_small.shape[0] / 2, lv)
            for e in els: e.draw(f2, sg['o'] + tl)
            if sg.get('wipe'): f2 = wipe(f2, k)
            enc.stdin.write(f2.tobytes())
        got = k + 1
        for _ in range(sg['n'] - got): enc.stdin.write(last.tobytes())
    # ---- end card: verde-mata + official illustration + brasão + official info
    bg0 = np.zeros((H, W, 3), np.uint8); bg0[:] = MATA
    il = illustration(FOLHA, 0.16); il = cv2.resize(il, (1500, int(il.shape[0] * 1500 / il.shape[1])), interpolation=cv2.INTER_AREA)
    items = [(dl, make(spec), spec) for dl, spec in end['items']]
    gap = 34; tot = sum(i[1].shape[0] for i in items) + gap * (len(items) - 1)
    y = max(200, (220 + 1560) / 2 - tot / 2); ends = []
    for dl, img, spec in items:
        ends.append(El(dl, 99, img, W / 2, y + img.shape[0] / 2, 'pop' if spec[0] == 'logo' else 'slide')); y += img.shape[0] + gap
    cta = ends.pop(); cta_t = items[-1][0]
    blur = cv2.GaussianBlur(last, (0, 0), 25)
    for k in range(end_n):
        tl = k / FPS; a = min(1, tl / 0.3)
        bgc = bg0.copy(); blit(bgc, il, W / 2 + 60 - 120 * tl / end['dur'], H - il.shape[0] / 2 + 40)
        fr = cv2.addWeighted(blur, 1 - a, bgc, a, 0)
        for e in ends: e.draw(fr, tl)
        if tl < cta_t + 0.22: cta.draw(fr, tl)
        else:
            ph = tl - cta_t - 0.22; sc = 1 + 0.045 * (0.5 - 0.5 * math.cos(2 * math.pi * ph / 1.2)) if ph > 0.8 else 1.0
            blit(fr, cta.img, cta.cx, cta.cy, 1.0, sc)
        fr = wipe(fr, k)
        enc.stdin.write(fr.tobytes())
    enc.stdin.close(); enc.wait()
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', outp, '-i', dp, '-map', '0:v', '-map', '1:a', '-c:v', 'copy',
                    '-af', 'loudnorm=I=-16:TP=-1.5:LRA=9', '-ar', '48000', '-c:a', 'aac', '-b:a', '192k',
                    '-movflags', '+faststart', '-shortest', f'{S}/out2/{name}_SEM_TRILHA.mp4'], check=True)
    def ts(x): return '%02d:%02d:%02d,%03d' % (x // 3600, x % 3600 // 60, int(x % 60), int(round((x % 1) * 1000)) % 1000)
    with open(f'{S}/out2/{name}.srt', 'w') as fh:
        for i, (a, b, txt) in enumerate(srt, 1): fh.write(f'{i}\n{ts(a)} --> {ts(b)}\n{txt}\n\n')
    print(name, 'ok', round(total, 2), 's'); print('\n'.join(report))
