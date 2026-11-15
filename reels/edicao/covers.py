import numpy as np, cv2, os, sys
from PIL import Image, ImageDraw, ImageFont, ImageFilter

S = os.path.dirname(os.path.abspath(__file__))
U = '/root/.claude/uploads/e2d16e51-6b1f-5d11-8842-f9324aab2239'
W, H = 1080, 1920
MATA = (5, 44, 20); SOL = (247, 187, 10); FOLHA = (171, 223, 114); BRANCO = (252, 252, 252)
FB = S + '/fonts/BarlowCondensed-BlackItalic.ttf'
FS = S + '/fonts/BarlowCondensed-Bold.ttf'
FACE_BOXES = {}

def logo(width):
    im = Image.open(S + '/brand/logo.png').convert('RGBA')
    a = np.array(im); al = a[:, :, 3].astype(np.float32)
    a[:, :, 3] = np.clip((al - 200) * 255 / 55, 0, 255).astype(np.uint8)   # drop the manual's mock-up shadow
    im = Image.fromarray(a); im = im.crop(im.getbbox())
    return im.resize((width, int(im.height * width / im.width)), Image.LANCZOS)

def illustration(color):
    im = np.array(Image.open(S + '/brand/ilus_raw-1.png').convert('RGB'))[330:1452, 172:1870].astype(np.float32)
    d = np.linalg.norm(im - np.array(FOLHA, np.float32), axis=2)
    m = np.clip((90 - d) / 40, 0, 1)
    out = np.zeros(im.shape[:2] + (4,), np.uint8); out[:, :, :3] = color; out[:, :, 3] = (m * 255).astype(np.uint8)
    return Image.fromarray(out)

def cover_fill(img, cx=0.5, cy=0.5):
    w, h = img.size; s = max(W / w, H / h)
    img = img.resize((int(w * s + 0.5), int(h * s + 0.5)), Image.LANCZOS)
    x = int((img.width - W) * cx); y = int((img.height - H) * cy)
    return img.crop((x, y, x + W, y + H))

def grad(y0, y1, color, a0, a1):
    g = np.zeros((H, W, 4), np.uint8); g[:, :, :3] = color
    ys = np.arange(H); k = np.clip((ys - y0) / max(1, y1 - y0), 0, 1)
    k = k * k * (3 - 2 * k)
    g[:, :, 3] = (255 * (a0 + (a1 - a0) * k))[:, None]
    return Image.fromarray(g, 'RGBA')

def presenter(key, scale, top_y, cx):
    im = Image.open(f'{S}/cover/p_{key}.png').convert('RGBA')
    im.putalpha(Image.open(f'{S}/cover/mask_{key}.png').convert('L'))
    im = im.crop(im.getbbox())
    im = im.resize((int(im.width * scale), int(im.height * scale)), Image.LANCZOS)
    x = int(cx - im.width / 2)
    return im, (x, top_y)

def text_block(lines, size, y, canvas, fill=BRANCO, accent=SOL, track=0, line_h=0.92):
    """lines with *accent* markup, centered; returns bottom y"""
    f = ImageFont.truetype(FB, size); d = ImageDraw.Draw(canvas)
    for ln in lines:
        parts, on = [], False
        for p in ln.split('*'):
            if p: parts.append((p, accent if on else fill))
            on = not on
        wd = sum(f.getlength(p) for p, _ in parts); x = (W - wd) / 2
        for p, c in parts:
            d.text((x, y), p, font=f, fill=c); x += f.getlength(p)
        y += int(size * line_h)
    return y

def chip(text, y, canvas, bg=SOL, fg=MATA, size=56, pad=(34, 12)):
    f = ImageFont.truetype(FB, size); tw = f.getlength(text)
    asc, desc = f.getmetrics(); h = asc + desc - 8
    x0 = (W - tw) / 2 - pad[0]; d = ImageDraw.Draw(canvas)
    # slanted parallelogram, matching the italic lettering of the brand
    sk = 18
    d.polygon([(x0 + sk, y), (x0 + tw + 2 * pad[0] + sk, y), (x0 + tw + 2 * pad[0] - sk, y + h + 2 * pad[1]), (x0 - sk, y + h + 2 * pad[1])], fill=bg)
    d.text(((W - tw) / 2, y + pad[1] - 6), text, font=f, fill=fg)
    return y + h + 2 * pad[1]

def race_bg(path, cx=0.5, cy=0.5, blur=4.5, tint=0.36, crop=None):
    src = Image.open(path).convert('RGB')
    if crop: src = src.crop(crop)
    bg = cover_fill(src, cx, cy)
    a = np.array(bg).astype(np.float32)
    a = cv2.GaussianBlur(a, (0, 0), blur)
    gray = a.mean(2, keepdims=True); a = a * 0.75 + gray * 0.25          # calm the colors a bit
    a = a * (1 - tint) + np.array(MATA, np.float32) * tint
    return Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)).convert('RGBA')

def build(name, bg, pres, title, title_size, title_y, chip_txt, extra=None):
    can = bg
    can.alpha_composite(grad(0, 560, MATA, 0.72, 0.0))                    # top, under logo
    pim, pos = pres
    sh = Image.new('RGBA', can.size, (0, 0, 0, 0))                        # soft contact shadow for depth
    a = np.array(pim)[:, :, 3]; sm = np.zeros((H, W), np.uint8)
    x, y = pos; y2 = min(H, y + pim.height); x0, x1 = max(0, x), min(W, x + pim.width)
    sm[y:y2, x0:x1] = a[:y2 - y, x0 - x:x1 - x]
    sm = cv2.GaussianBlur(sm, (0, 0), 18)
    sh = Image.fromarray(np.dstack([np.zeros((H, W, 3), np.uint8), (sm * 0.45).astype(np.uint8)]), 'RGBA')
    can.alpha_composite(sh, (14, 20))
    can.alpha_composite(pim, pos) if x >= 0 else can.alpha_composite(pim.crop((-x, 0, pim.width, pim.height)), (0, y))
    can.alpha_composite(grad(title_y - 260, title_y + 60, MATA, 0.0, 0.94))   # body fades into brand green
    lg = logo(330); can.alpha_composite(lg, ((W - lg.width) // 2, 255))
    yb = text_block(title, title_size, title_y, can)
    yb = chip(chip_txt, yb + 26, can)
    if extra: extra(can, yb)
    # face guard: report overlap between the face box and any text/graphics zone
    fx0, fy0, fx1, fy1 = FACE_BOXES[name]
    assert fy1 < title_y and fy0 > 255 + lg.height - 5, (name, 'face overlap', FACE_BOXES[name], title_y, 255 + lg.height)
    os.makedirs(S + '/covers_out', exist_ok=True)
    can.convert('RGB').save(f'{S}/covers_out/{name}_CAPA.jpg', quality=94)
    return can

def date_line(can, y):
    f = ImageFont.truetype(FS, 44); d = ImageDraw.Draw(can)
    t = '28 DE FEVEREIRO DE 2027  •  INDAIAL/SC'
    d.text(((W - f.getlength(t)) / 2, y + 22), t, font=f, fill=BRANCO)

def face_box(key, scale, top_y, cx, face_frac):
    m = np.array(Image.open(f'{S}/cover/mask_{key}.png').convert('L'))
    ys, xs = np.where(m > 128); x0, y0 = xs.min(), ys.min()
    hh = (ys.max() - y0) * face_frac * scale
    w = (xs.max() - x0) * scale
    return (cx - w / 2, top_y, cx + w / 2, top_y + hh)

if __name__ == '__main__':
    # --- TROFEUS: finish arch of last year's race
    sc, ty = 1.36, 600
    FACE_BOXES['REELS_TROFEUS'] = face_box('7885', sc, ty, 540, 0.205)
    build('REELS_TROFEUS',
          race_bg(f'{S}/bgc/DdHymJVlgkr_11_9.png', cx=0.5, cy=0.5, crop=(0, 330, 720, 960)),
          presenter('7885', sc, ty, 540),
          ['PREMIAÇÃO', 'ATÉ O *5º LUGAR!*'], 172, 1185, 'GERAL E POR FAIXA ETÁRIA', date_line)
    # --- LARGADA: crowd at last year's start
    sc, ty = 1.34, 600
    FACE_BOXES['REELS_LARGADA'] = face_box('7890', sc, ty, 540, 0.205)
    build('REELS_LARGADA',
          race_bg(f'{S}/bgc/DdHymJVlgkr_2_48.png', cx=0.5, cy=0.3),
          presenter('7890', sc, ty, 540),
          ['SUA PRÓXIMA LARGADA', '*PODE SER AQUI!*'], 118, 1250, '6K • 11K • 15K • CAMINHADA • KIDS', date_line)
    # --- KIT PREMIUM: brand yellow + official illustration, presenter touching the cap
    bg = Image.new('RGBA', (W, H), SOL + (255,))
    il = illustration(MATA); il = il.resize((1500, int(il.height * 1500 / il.width)), Image.LANCZOS)
    ila = np.array(il); ila[:, :, 3] = (ila[:, :, 3] * 0.22).astype(np.uint8); il = Image.fromarray(ila)
    bg.alpha_composite(il, ((W - il.width) // 2, 560))
    sc, ty = 1.30, 600
    FACE_BOXES['REELS_KIT_PREMIUM'] = face_box('7896', sc, ty, 610, 0.215)
    build('REELS_KIT_PREMIUM', bg, presenter('7896', sc, ty, 610),
          ['GOSTOU DESSE', '*BONÉ?*'], 176, 1185, 'ELE É DO KIT PREMIUM!', date_line)
    print('ok')
