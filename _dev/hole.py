import os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.dirname(HERE)
import cv2, numpy as np
im = cv2.imread(os.path.join(HERE,'flyer.jpg')); Hh, Ww = im.shape[:2]
yy, xx = np.mgrid[0:Hh, 0:Ww].astype(np.float32)

def sell(cx, cy, a, b, deg, n=2.5):
    ang = np.deg2rad(deg); dx, dy = xx - cx, yy - cy
    u = dx*np.cos(ang) + dy*np.sin(ang); v = -dx*np.sin(ang) + dy*np.cos(ang)
    return (np.abs(u/a)**n + np.abs(v/b)**n) <= 1

m = (sell(778,1010,545,745,10) | sell(700,600,490,430,10,2.2) | sell(830,1460,500,350,10,2.2)
     | sell(420,1570,150,140,0,2)).astype(np.uint8)*255
def rrect(c, w, h, an):
    box = cv2.boxPoints(((c[0],c[1]),(w,h),an)).astype(np.int32); cv2.fillPoly(m,[box],255)
rrect((578,205),540,150,-10); rrect((858,1800),520,180,-10)
cv2.line(m,(430,150),(470,0),255,40); cv2.line(m,(700,140),(640,0),255,40)
m = cv2.dilate(m, np.ones((29,29),np.uint8))
hsv = cv2.cvtColor(im, cv2.COLOR_BGR2HSV); H,S,V = [hsv[...,i].astype(int) for i in range(3)]
core = np.zeros_like(m); cv2.ellipse(core,(765,1000),(430,680),-10,0,360,255,-1)
plant = (((H>=35)&(H<80)&(S>45))|((H>=18)&(H<35)&(S>70))).astype(np.uint8)*255
calla = (((H>=165)|(H<=5))&(S>110)).astype(np.uint8)*255
keep = cv2.bitwise_and(cv2.bitwise_or(plant,calla), cv2.bitwise_not(core))
keep = cv2.morphologyEx(keep, cv2.MORPH_OPEN, np.ones((5,5),np.uint8))
n, lab, st, _ = cv2.connectedComponentsWithStats(keep)
k2 = np.zeros_like(keep)
for i in range(1,n):
    if st[i,4] > 1500: k2[lab==i] = 255
keep = cv2.dilate(k2, np.ones((7,7),np.uint8))
lanterncol = ((H>=82)&(H<=155)&(S>22)).astype(np.uint8)*255
for (x0,y0,x1,y1) in [(955,560,1210,860),(1020,1230,1430,1720),(120,330,355,800)]:
    box = np.zeros_like(m); cv2.rectangle(box,(x0,y0),(x1,y1),255,-1)
    prot = cv2.bitwise_and(box, cv2.bitwise_not(lanterncol))
    prot = cv2.bitwise_and(prot, (S>40).astype(np.uint8)*255)
    prot = cv2.morphologyEx(prot, cv2.MORPH_OPEN, np.ones((5,5),np.uint8))
    prot = cv2.morphologyEx(prot, cv2.MORPH_CLOSE, np.ones((9,9),np.uint8))
    keep = cv2.bitwise_or(keep, prot)
srect = np.zeros_like(m); cv2.rectangle(srect,(20,1690),(860,2048),255,-1)
red = ((((H<=10)|(H>=170))&(S>90)&(V<215))).astype(np.uint8)*255
keep = cv2.bitwise_or(keep, cv2.dilate(cv2.bitwise_and(red,srect), np.ones((5,5),np.uint8)))
rep = cv2.bitwise_and(m, cv2.bitwise_not(keep))
d = np.minimum(np.minimum(xx,Ww-1-xx), np.minimum(yy,Hh-1-yy))
w = np.clip(1-(d-5)/130,0,1)**2.2
white = np.array([240,239,242],np.float32); pink = np.array([110,58,228],np.float32)
fill = white*(1-w[...,None]) + pink*w[...,None] + np.random.normal(0,9,(Hh,Ww,1))
fill = np.clip(fill,0,255).astype(np.uint8)
alpha = cv2.GaussianBlur(rep,(0,0),2)
out = np.dstack([fill,alpha])[59:59+1931]
cv2.imwrite(os.path.join(HERE,'hole.png'), cv2.resize(out,(768,1024),interpolation=cv2.INTER_AREA))
prev = im[59:59+1931].astype(np.float32); a = out[...,3:4]/255.0
prev = (prev*(1-a)+out[...,:3]*a).astype(np.uint8)
cv2.imwrite(os.path.join(HERE,'hole_preview.jpg'), cv2.resize(prev,None,fx=.4,fy=.4))

# convert for the page
from PIL import Image
Image.open(os.path.join(HERE,'hole.png')).save(os.path.join(OUT,'hole.webp'),'WEBP',quality=82,method=6)
os.remove(os.path.join(HERE,'hole.png'))
