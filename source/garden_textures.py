"""Pictures for the garden: grass, soil, bark, a sheet of cut-out leaves, and the painted sky.   usage: python garden_textures.py <texdir>"""
import sys, math, random, numpy as np
from PIL import Image, ImageDraw, ImageFilter
OUT = sys.argv[1]; rng = np.random.default_rng(8)
def noise(h, w, beta, wrap=True, ax=1., ay=1.):
    """tileable cloud noise 0..1 with spectrum 1/f^beta"""
    fy, fx = np.fft.fftfreq(h)[:, None]*h*ay, np.fft.fftfreq(w)[None]*w*ax; f = np.hypot(fx, fy); f[0, 0] = 1; a = f**(-beta/2); a[0, 0] = 0
    n = np.fft.ifft2(np.fft.fft2(rng.standard_normal((h, w)))*a).real; r = np.argsort(np.argsort(n.ravel())).reshape(h, w)/n.size; return r
def save(name, rgb, height, rough, k):
    Image.fromarray((np.clip(rgb, 0, 1)*255).astype('uint8')).save(f'{OUT}/{name}_base.png'); gx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))*k; gy = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*k; n = np.dstack([-gx, gy, np.ones_like(gx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
    Image.fromarray(((n*.5+.5)*255).astype('uint8')).save(f'{OUT}/{name}_normal.png'); o = np.dstack([np.ones_like(rough), rough, np.zeros_like(rough)]); Image.fromarray((np.clip(o, 0, 1)*255).astype('uint8')).save(f'{OUT}/{name}_orm.png')
def mix(a, b, t): return np.array(a)*(1-t[..., None])+np.array(b)*t[..., None]
N = 1024
# grass: thousands of short blades drawn with wrap-round
im = Image.new('RGB', (N, N), (46, 62, 22)); hi = Image.new('L', (N, N), 0); d, dh = ImageDraw.Draw(im), ImageDraw.Draw(hi); R = random.Random(3)
for i in range(26000):
    x, y = R.random()*N, R.random()*N; a = R.uniform(0, 2*math.pi); L = R.uniform(10, 30); t = i/26000; k = .45+.75*t*R.uniform(.7, 1.15); c = tuple(int(min(255, v*k)) for v in R.choice(((118, 150, 52), (100, 138, 44), (138, 160, 66), (92, 128, 48), (160, 158, 84))))
    for ox in (0, -N, N):
        for oy in (0, -N, N):
            if -40 < x+ox < N+40 and -40 < y+oy < N+40: q = (x+ox, y+oy, x+ox+L*math.cos(a), y+oy+L*math.sin(a)); d.line(q, fill=c, width=3); dh.line(q, fill=int(60+190*t), width=3)
g = np.asarray(im)/255.; g = g*(.82+.36*noise(N, N, 2.4)[..., None]); save('grass', g, np.asarray(hi)/255., np.full((N, N), .92), 1.6)
# soil and gravel
h = noise(N, N, 1.5); h2 = noise(N, N, .6); save('soil', mix((.50, .42, .33), (.92, .84, .72), .55*h+.45*h2), .6*h+.4*h2, .88+.1*h2, 5.)
# bark: long cracks up the trunk
h = noise(N, N, 1.7, ax=.18, ay=1.); c = 1-np.abs(2*h-1)**.6; e = noise(N, N, 1.1); save('bark', mix((.22, .18, .14), (.86, .80, .72), np.clip((1-c)*1.1+.25*e, 0, 1)), (1-c)+.3*e, .8+.18*e, 4.)
# leaves: 4 x 2 cells, light grey-green so the model can tint them
C = 512*2; sheet = Image.new('RGBA', (2048, 1024)); T = [Image.new('RGBA', (C, C)) for _ in range(8)]
def leaf(d, x, y, a, L, w, col, vein=True):
    P = []; 
    for s in (1, -1):
        for i in range(9) if s > 0 else range(8, -1, -1): t = i/8; b = w*math.sin(math.pi*t**.8)*s; P.append((x+L*t*math.cos(a)-b*math.sin(a), y+L*t*math.sin(a)+b*math.cos(a)))
    d.polygon(P, fill=col); vein and d.line((x, y, x+L*.92*math.cos(a), y+L*.92*math.sin(a)), fill=tuple(int(v*.78) for v in col[:3])+(255,), width=4)
G = lambda k=1.: (int(min(255, 205*k)), int(min(255, 222*k)), int(min(255, 176*k)), 255); STEM = (120, 104, 78, 255)
def spray(d, n, L, w, cols, spread=.40):
    for i in range(n): r = spread*C*math.sqrt(R.random()); t = R.uniform(0, 6.283); x, y = C/2+r*math.cos(t), C/2+r*math.sin(t); a = t+R.uniform(-1.1, 1.1); leaf(d, x-.5*L*math.cos(a), y-.5*L*math.sin(a), a, L*R.uniform(.7, 1.15), w*R.uniform(.8, 1.1), R.choice(cols)(.62+.5*i/n))
D = [ImageDraw.Draw(t) for t in T]
for i in range(7): t = i*.9+.3; D[0].line((C/2, C/2, C/2+.36*C*math.cos(t), C/2+.36*C*math.sin(t)), fill=STEM, width=9)
spray(D[0], 105, 150, 34, [G], .39)                                                       # 0 broad leaves
petal = lambda k: (255, int(214*min(1.1, .5+.5*k)), int(228*min(1.1, .5+.5*k)), 255)
for i in range(6): t = i*1.05; D[1].line((C/2, C/2, C/2+.36*C*math.cos(t), C/2+.36*C*math.sin(t)), fill=(96, 66, 56, 255), width=9)
for i in range(95):                                                                       # 1 blossom
    r = .40*C*math.sqrt(R.random()); t = R.uniform(0, 6.28); x, y = C/2+r*math.cos(t), C/2+r*math.sin(t); s0 = R.uniform(0, 6)
    for k in range(5): a = s0+k*1.2566; D[1].ellipse((x+22*math.cos(a)-21, y+22*math.sin(a)-21, x+22*math.cos(a)+21, y+22*math.sin(a)+21), fill=petal(R.uniform(.7, 1.05)))
    D[1].ellipse((x-9, y-9, x+9, y+9), fill=(226, 150, 120, 255))
D[2].line((C/2, C, C/2, 30), fill=STEM, width=14)                                          # 2 needle branch, base at the bottom
for i in range(15):
    y = C-60-i*62; L = (C*.44)*(1-(i/16)**1.4)*(.75 if i < 2 else 1)
    for s in (1, -1):
        x1, y1 = C/2+s*L, y-L*.55; D[2].line((C/2, y, x1, y1), fill=STEM, width=8)
        for j in range(26): t = j/26; px, py = C/2+(x1-C/2)*t, y+(y1-y)*t; [D[2].line((px, py, px+s*R.uniform(14, 44)*q, py-R.uniform(20, 52)+(60 if q < 0 else 0)), fill=G(R.uniform(.62, 1.05)), width=7) for q in (1, -.4, 1)]
for i in range(5): x = C*(.15+.17*i); D[3].line([(x+30*math.sin(q*.9+i), q*C/10) for q in range(11)], fill=STEM, width=8)
for i in range(120): x, y = R.uniform(.06, .94)*C, R.uniform(.04, .96)*C; a = math.pi/2+R.uniform(-.9, .9); col = G(R.uniform(.6, 1.08)); [leaf(D[3], x, y, a+q, 78*(1 if q == 0 else .8), 24, col, q == 0) for q in (-.8, .8, 0)]      # 3 ivy
def blades(d, n, w, h0, h1, lean, col):
    for i in range(n):
        x = C*R.uniform(.12, .88); h = C*R.uniform(h0, h1); b = R.uniform(-lean, lean)*C; ww = w*R.uniform(.7, 1.2); P = [(x+b*(t/6)**2, C-h*t/6, ww*(1-(t/6)**2)) for t in range(7)]; d.polygon([(a-q, y) for a, y, q in P]+[(a+q, y) for a, y, q in P[::-1]], fill=col(.55+.55*i/n))
blades(D[4], 85, 11, .45, .98, .22, G)                                                    # 4 grass tuft
straw = lambda k: (int(min(255, 238*k)), int(min(255, 200*k)), int(min(255, 118*k)), 255); blades(D[5], 34, 6, .62, .80, .05, straw)
for i in range(30):                                                                      # 5 wheat
    x = C*(.06+.88*i/29); y = C*R.uniform(.16, .36); D[5].line((x, C, x+8, y), fill=straw(.8), width=6)
    for k in range(9): [leaf(D[5], x+8, y+k*15, -math.pi/2+s*.55, 44, 9, straw(R.uniform(.85, 1.08)), False) for s in (1, -1)]
    [D[5].line((x+8, y, x+8+q*9, y-90), fill=straw(1.), width=2) for q in (-3, -1, 1, 3)]
for i in range(9): a = -math.pi/2+(i-4)*.33; leaf(D[6], C/2, C*.98, a, C*(.9-.05*abs(i-4)), 62, G(.7+.05*(9-abs(i-4))), True)     # 6 broad vegetable leaves
blades(D[7], 40, 8, .30, .62, .16, lambda k: (int(96*k), int(140*k), int(56*k), 255))
for i in range(30):                                                                      # 7 meadow flowers
    x, y = C*R.uniform(.08, .92), C*R.uniform(.10, .55); D[7].line((x, y, x+R.uniform(-30, 30), C), fill=(84, 118, 50, 255), width=6); col = R.choice(((250, 246, 236), (250, 206, 60), (226, 70, 58), (150, 110, 222), (246, 150, 190), (86, 130, 230)))+(255,); r = R.uniform(18, 32)
    for k in range(7): a = k*.8976; D[7].ellipse((x+r*math.cos(a)-r*.62, y+r*math.sin(a)-r*.62, x+r*math.cos(a)+r*.62, y+r*math.sin(a)+r*.62), fill=col)
    D[7].ellipse((x-r*.5, y-r*.5, x+r*.5, y+r*.5), fill=(236, 176, 40, 255))
for i, t in enumerate(T):
    a = np.asarray(t).astype('f'); m = a[..., 3:]/255; mean = (a[..., :3]*m).sum((0, 1))/m.sum(); a[..., :3] = a[..., :3]*m+mean*(1-m); t = Image.fromarray(a.astype('uint8'), 'RGBA').resize((512, 512), Image.LANCZOS); sheet.paste(t, ((i % 4)*512, (i//4)*512))
sheet.save(f'{OUT}/leaves_cut.png')
# sky for the walls: tiles sideways, pale at the bottom, plain blue at the top; and one for the ceiling, plain blue at its edges
def sky(h, w, wall):
    n = .74*noise(h, w, 3.4, ay=2.2 if wall else 1.)+.26*noise(h, w, 2.7, ay=1.6 if wall else 1.); v = np.linspace(1, 0, h)[:, None]*np.ones((1, w)); u = np.linspace(-1, 1, w)[None]*np.ones((h, 1)); y = np.linspace(-1, 1, h)[:, None]*np.ones((1, w))
    fade = np.clip((1-v)*2.6, 0, 1) if wall else np.clip((1-np.maximum(abs(u), abs(y)))*3, 0, 1); c = np.clip((n-.54)*4.2, 0, 1)*fade; c = c*c*(3-2*c); sh = np.clip((np.roll(n, h//40, 0)-n)*2.2+.5, 0, 1)
    top = (.20, .43, .80); base = mix((.86, .90, .90), top, np.clip(v*1.5, 0, 1)**.65) if wall else mix(top, top, v); cl = mix((.74, .78, .86), (1, .985, .95), sh); return base*(1-c[..., None])+cl*c[..., None]
def far(a):
    """hazy hills along the bottom of the wall sky"""
    h, w = a.shape[:2]
    for lv, amp, col, b in ((.23, .07, (.60, .72, .78), 2.6), (.15, .06, (.42, .58, .54), 2.2), (.08, .035, (.30, .46, .32), 1.6)):
        r = noise(4, w, b)[0]; q = np.convolve(np.r_[r, r, r], np.ones(41)/41, 'same')[w:2*w]; t = (1-(lv+amp*(q-.5)*2))*h; a = np.where((np.arange(h)[:, None] > t[None])[..., None], np.array(col), a)
    return a
Image.fromarray((np.clip(far(sky(1024, 2048, True)), 0, 1)*255).astype('uint8')).filter(ImageFilter.GaussianBlur(.8)).save(f'{OUT}/skywall_emissive.png'); Image.fromarray((np.clip(sky(1024, 1024, False), 0, 1)*255).astype('uint8')).save(f'{OUT}/skyroof_emissive.png')
