"""Procedural tileable PBR textures for the ship. usage: python textures.py <outdir> [size_scale]"""
import sys, os, numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter
out = sys.argv[1]; os.makedirs(out, exist_ok=True)

def rects(rng, x, y, w, h, mn, res, stop=.12):
    """recursive split into panels"""
    if (w < 2*mn and h < 2*mn) or (rng.random() < stop and max(w, h) < mn*5):
        res.append((x, y, w, h)); return
    if (w > h and w >= 2*mn) or h < 2*mn:
        c = int(rng.integers(mn, w-mn+1)); c = max(mn, (c//8)*8)
        rects(rng, x, y, c, h, mn, res, stop); rects(rng, x+c, y, w-c, h, mn, res, stop)
    else:
        c = int(rng.integers(mn, h-mn+1)); c = max(mn, (c//8)*8)
        rects(rng, x, y, w, c, mn, res, stop); rects(rng, x, y+c, w, h-c, mn, res, stop)

def noise(rng, n, sig):
    a = gaussian_filter(rng.standard_normal((n, n)), sig, mode='wrap'); return a/np.abs(a).max()

def save(name, base, height, rough, metal, strength, emis=None):
    # row 0 of the image is the top, so +v is -row (OpenGL / glTF normal convention)
    dx = (np.roll(height, -1, 1)-np.roll(height, 1, 1))*strength
    dy = (np.roll(height, -1, 0)-np.roll(height, 1, 0))*strength
    n = np.stack([-dx, dy, np.ones_like(dx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)
    im = lambda a: Image.fromarray((np.clip(a, 0, 1)*255+.5).astype(np.uint8))
    im(np.round((n*.5+.5)*127)/127).save(f'{out}/{name}_normal.png', optimize=True)
    if base.ndim == 2: base = np.repeat(base[..., None], 3, -1)
    im(np.round(base*110)/110).save(f'{out}/{name}_base.png', optimize=True)
    im(np.round(np.stack([np.ones_like(rough), rough, metal], -1)*48)/48).save(f'{out}/{name}_orm.png', optimize=True)
    if emis is not None: im(emis).save(f'{out}/{name}_emissive.png', optimize=True)

def panels(rng, n, mn, base, h, rough, amp=.10, line=2):
    r = []; rects(rng, 0, 0, n, n, mn, r)
    for x, y, w, hh in r:
        s = np.s_[y:y+hh, x:x+w]
        base[s] *= 1+rng.uniform(-amp, amp); rough[s] += rng.uniform(-.09, .09); h[s] += rng.choice([0, 0, .5, -.5])
        h[y:y+line, x:x+w] -= 2; h[y:y+hh, x:x+line] -= 2
        base[y:y+line, x:x+w] *= .55; base[y:y+hh, x:x+line] *= .55
    return r

# ---- hull plating: 2048px = 128 m
rng = np.random.default_rng(7); n = 2048
base = np.full((n, n), .80); h = np.zeros((n, n)); ro = np.full((n, n), .52); me = np.full((n, n), .25)
big = panels(rng, n, 96, base, h, ro, .10, 3)
for x, y, w, hh in big:
    if rng.random() < .5:                                   # sub plating
        r = []; rects(rng, 0, 0, w, hh, 32, r, .2)
        for a, b, c, d in r:
            s = np.s_[y+b:y+b+d, x+a:x+a+c]; base[s] *= 1+rng.uniform(-.07, .07); ro[s] += rng.uniform(-.06, .06)
            h[y+b:y+b+2, x+a:x+a+c] -= 1; h[y+b:y+b+d, x+a:x+a+2] -= 1
            base[y+b:y+b+2, x+a:x+a+c] *= .75; base[y+b:y+b+d, x+a:x+a+2] *= .75
    for _ in range(rng.integers(0, 4)):                      # hatches, vents
        a, b = rng.integers(10, 40, 2)
        if a+12 > w or b+12 > hh: continue
        px, py = x+rng.integers(6, w-a-4), y+rng.integers(6, hh-b-4); s = np.s_[py:py+b, px:px+a]
        if rng.random() < .5: h[s] -= 1.5; base[s] *= .6; h[py:py+b:4, px:px+a] += 1.5
        else: h[s] += 1.4; base[s] *= rng.uniform(.8, 1.08)
    if rng.random() < .35:                                   # rivet rows
        for px in range(x+10, x+w-8, 12): h[y+8:y+10, px:px+2] += 1.5
grime = noise(rng, n, 60)*.5+noise(rng, n, 14)*.35+noise(rng, n, 3)*.12
streak = gaussian_filter(rng.standard_normal((n, n)), (28, 1.5), mode='wrap'); streak /= np.abs(streak).max()
base *= 1-.16*np.clip(grime+.1, 0, 1)-.20*np.clip(streak-.15, 0, 1); ro += .14*grime
save('hull', base, h, np.clip(ro, .2, .95), me, .55)

# ---- outer walls of the decks: 1024px = 64 m, a seam at every 4 m floor. Windows are geometry (see deckplan.py), never texture
rng = np.random.default_rng(11); n = 1024
base = np.full((n, n), .74); h = np.zeros((n, n)); ro = np.full((n, n), .5); me = np.full((n, n), .25)
panels(rng, n, 64, base, h, ro, .10, 2)
warm = np.array([1, .78, .46]); cool = np.array([.72, .88, 1])
for dk in range(0, n, 64):
    h[dk:dk+3] += 2; base[dk+3:dk+6] *= .6
    for _ in range(14):                                      # small vents and access panels, kept off the window line
        a, b = rng.integers(10, 40), rng.integers(4, 9); x = rng.integers(0, n-a); s = np.s_[dk+50:dk+50+b, x:x+a]; h[s] += rng.choice([-2, 1.5]); base[s] *= rng.uniform(.65, 1)
save('windows', base, h, np.clip(ro, .1, .95), me, .55)
# ---- the same walls seen from outside the ship: 1024px = 16 bays x 16 decks (64 m). Panels all alike, a joint at every deck and every bay, so the pattern runs on round the bends (deckplan.gores)
rng = np.random.default_rng(12); base = np.full((n, n), .80); h = np.zeros((n, n)); ro = np.full((n, n), .55); me = np.full((n, n), .05)
for i in range(16):
    for j in range(16):
        s = np.s_[i*64:i*64+64, j*64:j*64+64]; base[s] *= 1+rng.uniform(-.018, .018); ro[s] += rng.uniform(-.03, .03)
        if rng.random() < .22: a, b = rng.choice((14, 22)), 5; x = j*64+32-a//2; s = np.s_[i*64+52:i*64+52+b, x:x+a]; h[s] -= 1.5; base[s] *= .72      # vents, in the middle of a bay and off the window line
for k in range(0, n, 64): h[k:k+2] -= 1.6; base[k:k+2] *= .55; h[:, k:k+1] -= 1.2; h[:, k-1] -= 1.2; base[:, k:k+1] *= .62; base[:, k-1] *= .62
save('walls', base, h, np.clip(ro, .1, .95), me, .5)
# ---- what shows in one window: 8 cells = 4 warm, 2 cool, 2 dark
rng = np.random.default_rng(5); em = np.zeros((96, 512, 3)); yy = np.linspace(1, 0, 96)[:, None]
for c in range(8):
    tone = warm if c < 4 else cool; lv = (1, .75, .55, .9, .8, .6, .015, .03)[c]; g = np.repeat(.45+.55*yy[:, ::-1], 64, 1)*lv
    if c in (2, 3): g[:, 8:22] *= .35                          # curtain / locker edge
    if c == 1: g[:46] *= np.where((np.arange(46) % 6 < 3)[:, None], .25, .6)      # blind half down
    if c == 4: g[52:, 30:48] *= .15                            # chair back
    em[:, c*64:(c+1)*64] = g[..., None]*tone
Image.fromarray((np.clip(em, 0, 1)*255).astype(np.uint8)).save(f'{out}/roomwindow_emissive.png', optimize=True)

# ---- exposed machinery: 1024px = 48 m
rng = np.random.default_rng(23)
base = np.full((n, n), .42); h = np.zeros((n, n)); ro = np.full((n, n), .55); me = np.full((n, n), .75)
for k in range(520):
    a, b = rng.integers(16, 150, 2)
    if rng.random() < .3: a, b = (rng.integers(200, 700), rng.integers(8, 16))[::rng.choice([1, -1])]
    px, py = rng.integers(0, n, 2); yy = np.arange(py, py+b) % n; xx = np.arange(px, px+a) % n; s = np.ix_(yy, xx)
    lvl = rng.uniform(-3, 5); h[s] = lvl; base[s] = rng.uniform(.24, .56); ro[s] = rng.uniform(.35, .75)
    if rng.random() < .3 and a > 24 and b > 24: h[np.ix_(yy[4:-4:6], xx[4:-4])] -= 2; h[np.ix_(yy[5:-4:6], xx[4:-4])] -= 2
    base[np.ix_(yy[:2], xx)] *= .5; base[np.ix_(yy, xx[:2])] *= .5
base *= 1-.25*np.clip(noise(rng, n, 20), 0, 1)
save('mech', base, h, ro, me, .5)
# ================= interior set, finer: 1024px = 8 m (0.8 cm per pixel) =================
# ---- wall panels
rng = np.random.default_rng(31); n = 1024
base = np.full((n, n), .78); h = np.zeros((n, n)); ro = np.full((n, n), .55); me = np.full((n, n), .1)
for x, y, w, hh in panels(rng, n, 128, base, h, ro, .05, 3):
    for bx in (x+12, x+w-14):
        for by in (y+12, y+hh-14):
            h[by:by+5, bx:bx+5] += 2; base[by:by+5, bx:bx+5] *= .7
    if rng.random() < .22 and w > 140 and hh > 140:          # louvre
        s = np.s_[y+50:y+min(hh-40, 120), x+40:x+w-40]; base[s] *= .55; h[s] -= 2; h[y+50:y+min(hh-40, 120):8, x+40:x+w-40] += 3
wear = np.clip(noise(rng, n, 40)*.6+noise(rng, n, 6)*.5, 0, 1); base *= 1-.22*wear; ro += .2*wear
save('ipanel', base, h, np.clip(ro, .2, .95), me, .6)
# ---- deck plates: 2 m plates, raised tread
rng = np.random.default_rng(37)
base = np.full((n, n), .52); h = np.zeros((n, n)); ro = np.full((n, n), .5); me = np.full((n, n), .55)
Y, X = np.mgrid[:n, :n]; a = ((X+Y) % 32 < 5) & ((X-Y) % 32 < 18) & ((X//32+Y//32) % 2 == 0); b = ((X-Y) % 32 < 5) & ((X+Y) % 32 < 18) & ((X//32+Y//32) % 2 == 1)
tread = gaussian_filter((a | b).astype(float), .8, mode='wrap')
for py in range(0, n, 256):
    for px in range(0, n, 256):
        s = np.s_[py:py+256, px:px+256]; base[s] *= rng.uniform(.9, 1.08); ro[s] += rng.uniform(-.05, .05)
        if rng.random() < .75: h[s] += tread[s]*2.2; base[s] *= 1+.10*tread[s]
        h[py:py+3, px:px+256] -= 3; h[py:py+256, px:px+3] -= 3; base[py:py+3, px:px+256] *= .45; base[py:py+256, px:px+3] *= .45
        for bx in (px+14, px+238):
            for by in (py+14, py+238): h[by:by+6, bx:bx+6] -= 2; base[by:by+6, bx:bx+6] *= .6
scuff = np.clip(noise(rng, n, 30)*.5+gaussian_filter(rng.standard_normal((n, n)), (2, 40), mode='wrap')*6, 0, 1); base *= 1-.3*scuff; ro += .22*scuff-.05
save('ifloor', base, h, np.clip(ro, .2, .95), me, .6)
# ---- displays
import screens; screens.draw(f'{out}/screens_emissive.png')
for f in sorted(os.listdir(out)): print(f, os.path.getsize(f'{out}/{f}')//1024, 'KB')

# ---- bulkheads and other bare structure outside: 1024 px = 38.4 m = 8 frame bays. Orthogrid as milled into tank walls and thrust structures: a frame every 4.8 m, four ribs between, skin set back
rng = np.random.default_rng(13); n = 1024; base = np.full((n, n), .46); h = np.zeros((n, n)); ro = np.full((n, n), .55); me = np.full((n, n), .75)
for k in range(0, n, 32): h[k:k+4] = 2.5; h[:, k:k+4] = 2.5; base[k:k+4] = .56; base[:, k:k+4] = .56
for k in range(0, n, 128):
    for a in range(-4, 5): h[(k+a) % n] = 5; h[:, (k+a) % n] = 5; base[(k+a) % n] = .62; base[:, (k+a) % n] = .62
base *= 1+.05*noise(rng, n, 60); save('bulkhead', base, h, np.clip(ro, .2, .95), me, .5)

# ---- outside skin of the hull: 2048 px = 115.2 m = 24 web frames of 4.8 m. Shield panels all alike, one joint per frame, bolt heads at the standoffs, hardly any dirt: nothing rains or rusts in space
rng = np.random.default_rng(11); n = 2048; base = np.full((n, n), .90); h = np.zeros((n, n)); ro = np.full((n, n), .60); me = np.full((n, n), .02); e = np.round(np.arange(25)*n/24).astype(int)
for i in range(24):
    for j in range(24): s = np.s_[e[i]:e[i+1], e[j]:e[j+1]]; base[s] *= 1+rng.uniform(-.018, .018); ro[s] += rng.uniform(-.03, .03)
for k in e[:-1]:
    base[k:k+2] *= .72; base[:, k:k+2] *= .72; h[k:k+2] -= 1.2; h[:, k:k+2] -= 1.2
    for m in e[:-1]:
        for a in (8, 42, 76): base[k+6:k+8, m+a:m+a+2] *= .8; base[m+a:m+a+2, k+6:k+8] *= .8
base *= 1+.03*noise(rng, n, 60); save('skin', base, h, np.clip(ro, .2, .95), me, .5)

# ---- light of the engines in the bells
import subprocess; subprocess.run([sys.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'engines.py'), out], check=True)
