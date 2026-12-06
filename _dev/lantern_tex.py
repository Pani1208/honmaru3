import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
import cv2, numpy as np
rng = np.random.default_rng(7)
im = cv2.imread(os.path.join(HERE,'flyer.jpg'))
CX, CY = 778, 1010
M = cv2.getRotationMatrix2D((CX, CY), -10, 1)
r = cv2.warpAffine(im, M, (im.shape[1], im.shape[0]), borderMode=cv2.BORDER_REFLECT)
A, B, N = 545, 745, 2.5
TOP, BOT = CY - 715, CY + 715          # body rows (between caps) in rotated image
hsv = cv2.cvtColor(r, cv2.COLOR_BGR2HSV); H, S, V = [hsv[..., i].astype(int) for i in range(3)]
plant = ((H >= 30) & (H < 80) & (S > 45)) | ((H >= 15) & (H < 30) & (S > 60))
pinkl = ((H >= 160) | (H <= 8)) & (S > 70)
calla = np.zeros_like(plant); calla[1220:1820, 990:1420] = True
plant = plant | calla
bad = plant | pinkl

def hw(v):
    return A * np.clip(1 - np.abs(v / B) ** N, 0, 1) ** (1 / N)

TW, TH = 2048, 1024
rows = np.linspace(TOP, BOT, TH)
# per-row background colour: median of clean lantern pixels across the body
bg = np.zeros((TH, 3), np.float32)
for i, y in enumerate(rows.astype(int)):
    w = max(40, int(hw(y - CY) * .85))
    seg = r[y, CX - w:CX + w].astype(np.float32); ok = ~bad[y, CX - w:CX + w]
    bg[i] = np.median(seg[ok], axis=0) if ok.sum() > 20 else (bg[i - 1] if i else (200, 220, 160))
bg = cv2.GaussianBlur(bg.reshape(TH, 1, 3), (1, 0), sigmaX=0.1, sigmaY=25).reshape(TH, 3)

def procedural():
    t = np.repeat(bg[:, None, :], TW, axis=1)
    # watercolour blotches in the flyer's lantern palette (BGR)
    pal = [(235, 170, 120), (210, 225, 150), (170, 235, 240), (225, 140, 170), (240, 200, 200)]
    lay = np.zeros((TH, TW, 3), np.float32); wsum = np.zeros((TH, TW, 1), np.float32)
    for k in range(90):
        cx, cy = rng.uniform(0, TW), rng.uniform(0, TH); rad = rng.uniform(60, 220)
        blob = np.zeros((TH, TW), np.float32)
        cv2.circle(blob, (int(cx), int(cy)), int(rad), 1, -1)
        for dx in (-TW, TW):
            cv2.circle(blob, (int(cx + dx), int(cy)), int(rad), 1, -1)
        blob = cv2.GaussianBlur(blob, (0, 0), rad * .5)[..., None] * rng.uniform(.15, .35)
        lay += blob * np.array(pal[k % len(pal)], np.float32); wsum += blob
    t = (t * (1 - np.clip(wsum, 0, .6)) + lay / np.maximum(wsum, 1e-3) * np.clip(wsum, 0, .6))
    return t

def finish(t):
    # bamboo rib lines + paper grain
    for y in range(18, TH, 40):
        t[y:y + 3] *= 1.07
        t[y + 3:y + 5] *= .95
    # paper grain is added in the shader (BODY_FS) so the files stay small
    return np.clip(t, 0, 255).astype(np.uint8)

blank = procedural()
cv2.imwrite(os.path.join(OUT,'lantern_blank.webp'), finish(blank.copy()), [cv2.IMWRITE_WEBP_QUALITY, 82])

# front: flyer painting warped onto the cylinder so it reads correctly face-on
tex = blank.copy()
cols = np.arange(TW)
theta = (cols / TW - .5) * 2 * np.pi          # u=.5 faces the viewer
front = np.abs(theta) < np.pi / 2
s = np.sin(theta)
mapx = np.zeros((TH, TW), np.float32); mapy = np.zeros((TH, TW), np.float32)
for i, y in enumerate(rows):
    mapx[i] = CX + s * hw(y - CY) * .98
    mapy[i] = y
paint = cv2.remap(r, mapx, mapy, cv2.INTER_LINEAR).astype(np.float32)
badw = cv2.remap(bad.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR)
# alpha: strong in the centre strip, feathered out before the plants at the sides
a = np.clip((0.55 - np.abs(s)) / 0.2, 0, 1) * front
a = np.repeat(a[None, :], TH, axis=0)
plantw = cv2.remap(plant.astype(np.float32), mapx, mapy, cv2.INTER_LINEAR)
plantw = cv2.GaussianBlur(cv2.dilate(plantw, np.ones((15, 15))), (0, 0), 8)
a = a * (1 - np.clip(plantw * 1.5, 0, 1))
a = cv2.GaussianBlur(a, (0, 0), 6)[..., None]
tex = tex * (1 - a) + paint * a
cv2.imwrite(os.path.join(OUT,'lantern_title.webp'), finish(tex), [cv2.IMWRITE_WEBP_QUALITY, 82])
cv2.imwrite(os.path.join(HERE,'tex_prev.jpg'), cv2.resize(finish(tex.copy()), None, fx=.35, fy=.35))
print('bg top/mid/bot', bg[0].astype(int), bg[TH // 2].astype(int), bg[-1].astype(int))

# saturation boost applied after generation
for f in ['lantern_title.webp','lantern_blank.webp']:
    p=os.path.join(OUT,f); im=cv2.imread(p); hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV).astype(np.float32)
    hsv[...,1]=np.clip(hsv[...,1]*1.45,0,255); hsv[...,2]=np.clip((hsv[...,2]-128)*1.08+128-6,0,255)
    cv2.imwrite(p,cv2.cvtColor(hsv.astype(np.uint8),cv2.COLOR_HSV2BGR),[cv2.IMWRITE_WEBP_QUALITY, 82])
