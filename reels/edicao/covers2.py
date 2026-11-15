"""Capas v3 — pôster esportivo no padrão do manual de marca."""
import os, sys, math
import numpy as np, cv2
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
MATA = (5, 44, 20); SOL = (247, 187, 10); FOLHA = (171, 223, 114); BRANCO = (252, 252, 252)
FB = S + '/fonts/BarlowCondensed-BlackItalic.ttf'; FX = S + '/fonts/BarlowCondensed-ExtraBoldItalic.ttf'
DET = cv2.FaceDetectorYN.create(S + '/yunet.onnx', '', (270, 480), 0.6)

def font(p, s): return ImageFont.truetype(p, s)

def logo(w):
    im = Image.open(S + '/brand/logo.png').convert('RGBA'); a = np.array(im)
    a[:, :, 3] = np.clip((a[:, :, 3].astype(np.float32) - 200) * 255 / 55, 0, 255).astype(np.uint8)
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

def asset(name, w):
    im = Image.open(f'{S}/brand/{name}.png').convert('RGBA'); im = im.crop(im.getbbox())
    return im.resize((w, int(im.height * w / im.width)), Image.LANCZOS)

def illustration(color, alpha):
    im = np.array(Image.open(S + '/brand/ilus_raw-1.png').convert('RGB'))[330:1452, 172:1870].astype(np.float32)
    m = np.clip((90 - np.linalg.norm(im - np.array(FOLHA, np.float32), axis=2)) / 40, 0, 1)
    out = np.zeros(im.shape[:2] + (4,), np.uint8); out[:, :, :3] = color; out[:, :, 3] = (m * 255 * alpha).astype(np.uint8)
    return Image.fromarray(out)

def fill(img, cx=0.5, cy=0.5):
    w, h = img.size; s = max(W / w, H / h)
    img = img.resize((int(w * s + .5), int(h * s + .5)), Image.LANCZOS)
    x, y = int((img.width - W) * cx), int((img.height - H) * cy)
    return img.crop((x, y, x + W, y + H))

def graded_photo(path, crop=None, cx=0.5, cy=0.5):
    im = Image.open(path).convert('RGB')
    if crop: im = im.crop(crop)
    a = np.array(fill(im, cx, cy)).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), 9)
    l = (a @ np.array([0.299, 0.587, 0.114], np.float32) / 255)[..., None] ** 0.9
    duo = np.array(MATA, np.float32) * (1 - l) + np.array((96, 150, 84), np.float32) * l      # verde-mata → verde-folha
    a = a * 0.28 + duo * 0.72
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def vignette(strength=0.55):
    y, x = np.mgrid[0:H, 0:W]; d = np.sqrt(((x - W / 2) / (W * .75)) ** 2 + ((y - H * .42) / (H * .62)) ** 2)
    a = np.clip((d - 0.55) / 0.6, 0, 1) * 255 * strength
    v = np.zeros((H, W, 4), np.uint8); v[..., :3] = (2, 20, 9); v[..., 3] = a.astype(np.uint8)
    return Image.fromarray(v, 'RGBA')

def grain(amount=7):
    n = np.random.default_rng(1).normal(0, amount, (H, W, 1)).astype(np.float32)
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = np.clip(128 + n, 0, 255).astype(np.uint8); g[..., 3] = 22
    return Image.fromarray(g, 'RGBA')

def grad(y0, y1, a0, a1, color=MATA):
    ys = np.arange(H); k = np.clip((ys - y0) / max(1, y1 - y0), 0, 1); k = k * k * (3 - 2 * k)
    g = np.zeros((H, W, 4), np.uint8); g[..., :3] = color; g[..., 3] = (255 * (a0 + (a1 - a0) * k))[:, None]
    return Image.fromarray(g, 'RGBA')

def band(can, x_bottom, width, angle_dx, color=SOL, alpha=235):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(lay)
    d.polygon([(x_bottom, H), (x_bottom + width, H), (x_bottom + width + angle_dx, 0), (x_bottom + angle_dx, 0)], fill=color + (alpha,))
    can.alpha_composite(lay)

def giant(text, size, color, outline=0, rotate=0):
    f = font(FB, size); bb = f.getbbox(text, stroke_width=outline)
    im = Image.new('RGBA', (bb[2] - bb[0] + 40, bb[3] - bb[1] + 40), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    if outline: d.text((20 - bb[0], 20 - bb[1]), text, font=f, fill=(0, 0, 0, 0), stroke_width=outline, stroke_fill=color + (255,))
    else: d.text((20 - bb[0], 20 - bb[1]), text, font=f, fill=color + (255,))
    return im.rotate(rotate, expand=True, resample=Image.BICUBIC) if rotate else im

def presenter(key, face_h, face_cx, face_cy):
    """scale/position the cut-out so the detected face has the given height and centre"""
    src = Image.open(f'{S}/cover/p_{key}.png').convert('RGBA'); src.putalpha(Image.open(f'{S}/cover/mask_{key}.png').convert('L'))
    sm = cv2.resize(cv2.cvtColor(np.array(src.convert('RGB')), cv2.COLOR_RGB2BGR), (270, 480))
    _, f = DET.detect(sm); x, y, w, h = f[0, :4] * 4
    k = face_h / h; im = src.resize((int(src.width * k), int(src.height * k)), Image.LANCZOS)
    ox, oy = face_cx - (x + w / 2) * k, face_cy - (y + h / 2) * k
    face = (face_cx - w * k / 2, face_cy - h * k / 2 - 0.55 * h * k, face_cx + w * k / 2, face_cy + h * k / 2)  # incl. cap
    return im, (int(ox), int(oy)), face

def rim_and_shadow(can, pim, pos):
    lay = Image.new('RGBA', (W, H), (0, 0, 0, 0)); lay.alpha_composite(pim, (max(pos[0], 0), pos[1])) if pos[0] >= 0 else lay.alpha_composite(pim.crop((-pos[0], 0, pim.width, pim.height)), (0, pos[1]))
    a = np.array(lay)[..., 3]
    sh = cv2.GaussianBlur(a, (0, 0), 22); s = np.zeros((H, W, 4), np.uint8); s[..., 3] = (sh * 0.55).astype(np.uint8)
    can.alpha_composite(Image.fromarray(s, 'RGBA'), (18, 26))
    can.alpha_composite(lay)
    edge = cv2.subtract(a, cv2.erode(a, np.ones((9, 9), np.uint8)))
    edge = cv2.GaussianBlur(edge, (0, 0), 3)
    r = np.zeros((H, W, 4), np.uint8); r[..., :3] = SOL; r[..., 3] = (edge * 0.38).astype(np.uint8)
    can.alpha_composite(Image.fromarray(r, 'RGBA'))

def title(can, lines, size, y, accent=SOL):
    f = font(FB, size); d = ImageDraw.Draw(can); boxes = []
    for ln in lines:
        parts, on = [], False
        for p in ln.split('*'):
            if p: parts.append((p, accent if on else BRANCO))
            on = not on
        wd = sum(f.getlength(p) for p, _ in parts); x = (W - wd) / 2
        sh = Image.new('RGBA', (W, int(size * 1.2)), (0, 0, 0, 0)); ds = ImageDraw.Draw(sh); xx = x
        for p, c in parts: ds.text((xx, 0), p, font=f, fill=(0, 0, 0, 150)); xx += f.getlength(p)
        can.alpha_composite(sh.filter(ImageFilter.GaussianBlur(10)), (6, int(y) + 10))
        for p, c in parts: d.text((x, y), p, font=f, fill=c); x += f.getlength(p)
        boxes.append((0, y, W, y + size)); y += int(size * 0.9)
    return y, boxes

def chip(can, text, y, size=58, bg=SOL, fg=MATA):
    f = font(FB, size); tw = f.getlength(text); asc, desc = f.getmetrics(); h = asc + desc - 6
    px, py, sk = 34, 12, 18; x0 = (W - tw) / 2 - px; d = ImageDraw.Draw(can)
    d.polygon([(x0 + sk, y), (x0 + tw + 2 * px + sk, y), (x0 + tw + 2 * px - sk, y + h + 2 * py), (x0 - sk, y + h + 2 * py)], fill=bg)
    d.text(((W - tw) / 2, y + py - 6), text, font=f, fill=fg)
    return y + h + 2 * py

def info_strip(can, y):
    dt = asset('data', 300); f = font(FB, 64); d = ImageDraw.Draw(can)
    t1 = '1º LOTE ATÉ 22/11'; t2 = 'INDAIAL • SC'
    tw = max(f.getlength(t1), font(FX, 46).getlength(t2)); gap = 34; tot = dt.width + gap + tw
    x0 = (W - tot) / 2; can.alpha_composite(dt, (int(x0), int(y)))
    tx = x0 + dt.width + gap
    d.text((tx, y + 4), t1, font=f, fill=BRANCO); d.text((tx, y + 82), t2, font=font(FX, 46), fill=SOL)
    return y + dt.height

def finish(can, name, face, text_boxes):
    fx0, fy0, fx1, fy1 = face
    for (x0, y0, x1, y1) in text_boxes:
        assert y0 > fy1 + 20 or y1 < fy0 - 10 or x1 < fx0 or x0 > fx1, (name, 'TEXT OVER FACE', face, (x0, y0, x1, y1))
    can.alpha_composite(grain())
    os.makedirs(S + '/covers3', exist_ok=True)
    can.convert('RGB').save(f'{S}/covers3/{name}_CAPA.jpg', quality=95)

# ------------------------------------------------------------------ TROFEUS
def trofeus():
    can = graded_photo(f'{S}/bgc/DdHymJVlgkr_11_9.png', crop=(0, 330, 720, 960))
    band(can, -260, 190, 900)
    g = giant('5º', 720, SOL); can.alpha_composite(g, (W - g.width - 10, 400))
    pim, pos, face = presenter('7885', 290, 360, 770)
    rim_and_shadow(can, pim, pos)
    can.alpha_composite(vignette()); can.alpha_composite(grad(0, 520, 0.6, 0)); can.alpha_composite(grad(1020, 1330, 0, 0.96))
    lg = logo(250); can.alpha_composite(lg, (60, 200)); boxes = [(60, 200, 310, 200 + lg.height)]
    y, b = title(can, ['PREMIAÇÃO ATÉ', 'O *5º LUGAR!*'], 176, 1235); boxes += b
    y = chip(can, 'GERAL • MASCULINO E FEMININO • FAIXA ETÁRIA', y + 22, 46); boxes.append((0, y - 80, W, y))
    y = info_strip(can, y + 40); boxes.append((0, y - 140, W, y))
    finish(can, 'REELS_TROFEUS', face, boxes)

# ------------------------------------------------------------------ LARGADA
def largada():
    can = graded_photo(f'{S}/bgc/DdHymJVlgkr_2_48.png', cy=0.3)
    band(can, 640, 170, 820)
    g = giant('LARGADA', 250, SOL, outline=5, rotate=90); can.alpha_composite(g, (W - g.width - 20, 230))
    pim, pos, face = presenter('7890', 290, 450, 770)
    rim_and_shadow(can, pim, pos)
    can.alpha_composite(vignette()); can.alpha_composite(grad(0, 520, 0.6, 0)); can.alpha_composite(grad(1020, 1330, 0, 0.96))
    lg = logo(250); can.alpha_composite(lg, (60, 200)); boxes = [(60, 200, 310, 200 + lg.height)]
    y, b = title(can, ['SUA PRÓXIMA LARGADA', '*PODE SER AQUI!*'], 128, 1250); boxes += b
    y = chip(can, 'CORRIDA 6K • 11K • 15K  |  CAMINHADA 6K  |  KIDS', y + 26, 42); boxes.append((0, y - 80, W, y))
    y = info_strip(can, y + 40); boxes.append((0, y - 140, W, y))
    finish(can, 'REELS_LARGADA', face, boxes)

# ------------------------------------------------------------------ KIT PREMIUM
def kit():
    can = Image.new('RGBA', (W, H), SOL + (255,))
    il = illustration(MATA, 0.16); il = il.resize((1700, int(il.height * 1700 / il.width)), Image.LANCZOS)
    can.alpha_composite(il, ((W - il.width) // 2 - 80, 620))
    band(can, -320, 150, 980, color=MATA, alpha=255)
    pim, pos, face = presenter('7896', 310, 520, 790)
    rim_and_shadow(can, pim, pos)
    # call-out ring on the cap + label on the free side (never over the face)
    fx0, fy0, fx1, fy1 = face; capx, capy = (fx0 + fx1) / 2 - 20, fy0 + 150
    d = ImageDraw.Draw(can); r = 175
    d.ellipse((capx - r, capy - r * 0.58, capx + r, capy + r * 0.58), outline=MATA + (255,), width=9)
    lx = capx + r * 0.92; ly = capy - r * 0.35
    d.line([(lx, ly), (lx + 70, ly - 80), (lx + 120, ly - 80)], fill=MATA + (255,), width=8)
    f = font(FB, 62); lab = 'KIT PREMIUM'; tw = f.getlength(lab)
    bx0, by0 = min(W - tw - 60, lx + 120), ly - 80 - 46
    d.rectangle((bx0, by0, bx0 + tw + 40, by0 + 88), fill=MATA + (255,)); d.text((bx0 + 20, by0 + 4), lab, font=f, fill=SOL)
    can.alpha_composite(grad(1030, 1330, 0, 0.97))
    lg = logo(250); can.alpha_composite(lg, (60, 200)); boxes = [(60, 200, 310, 200 + lg.height), (bx0, by0, bx0 + tw + 40, by0 + 88)]
    y, b = title(can, ['GOSTOU DESSE', '*BONÉ?*'], 180, 1220); boxes += b
    y = chip(can, 'ELE FAZ PARTE DO KIT PREMIUM', y + 22, 56); boxes.append((0, y - 80, W, y))
    y = info_strip(can, y + 40); boxes.append((0, y - 140, W, y))
    finish(can, 'REELS_KIT_PREMIUM', face, boxes)

if __name__ == '__main__':
    trofeus(); largada(); kit(); print('ok')
