"""Generic sound for a stops film: narration + an original score (one lead instrument and chord per stop) + foley.
Usage: LIB=... python stops-mix.py <project> <json config>
config: {"leads": [...one instrument per stop...], "roots": [...midi per stop...], "minor": [...bools...], "gain": 2.2, "bed": "space|air|storm|water|fire"}"""
import json, os, sys
import numpy as np, soundfile as sf
from scipy.signal import resample_poly
LIB = os.environ['LIB']; sys.path.insert(0, LIB)
from core.audio import sampler as S
from core.audio.sfx import SR, bp, lp, hp, add, compress, limit, click, clack, whoosh, thump, pop, ding, brown
HERE = sys.argv[1]; CFG = json.loads(sys.argv[2])
EVJ = json.load(open(os.path.join(HERE, 'out', 'events.json')))
DUR = EVJ['dur']; N = int(round(DUR * SR)); rng = np.random.default_rng(31); tt = np.arange(N) / SR; BEAT = .625
ev = []
def E(t, inst, p, d, v, pan=0.0, gain=1.0, **kw): ev.append(dict(t=t, inst=inst, pitch=p, dur=d, vel=v, pan=pan, gain=gain, **kw))
arr = [e for e in EVJ['ev'] if e['type'] == 'arrive']
ends = [a['t'] for a in arr[1:]] + [DUR]
for k, a in enumerate(arr):
    i, t0, t1 = a['i'], a['t'], ends[k]
    lead = CFG['leads'][i % len(CFG['leads'])]; r = CFG['roots'][i % len(CFG['roots'])]; mi = CFG['minor'][i % len(CFG['minor'])]
    ch = [0, 3, 7, 10] if mi else [0, 4, 7, 11]
    E(t0, 'contrabass_pizz', r - 24 if r - 24 >= 28 else r - 12, 1.2, .6, 0)
    E(t0, 'vibraphone_bowed', r, min(6.0, t1 - t0), .18, -.2, attack=.6, release=.5); E(t0, 'vibraphone_bowed', r + ch[2], min(6.0, t1 - t0), .16, .2, attack=.7, release=.5)
    # a gentle figure in the lead instrument, on the grid, thinning under the voice
    n = int((t1 - t0 - .6) / (BEAT / 2))
    for j in range(n):
        tj = t0 + .3 + j * BEAT / 2
        if j % 2 and lead in ('marimba', 'harp', 'glockenspiel', 'vibraphone'): continue
        p = r + 12 + ch[[0, 1, 2, 1, 3, 2, 1, 2][j % 8]]
        if lead == 'vibraphone_bowed':
            if j % 8 == 0: E(tj, lead, p, BEAT * 4, .2, .1, attack=.4)
            continue
        E(tj, lead, p, .5, .22 if j % 4 else .28, -.3 + .6 * ((j % 5) / 4))
    if k: E(t0, 'glockenspiel', r + 24, 1.0, .3, .3)
    # a bass walk every bar
    for b in range(int((t1 - t0) / 2.5)): E(t0 + 1.25 + b * 2.5, 'contrabass_pizz', r - 12 + ch[2] - 12, .9, .45, 0)
for e in EVJ['ev']:
    if e['type'] == 'pull':
        for j in range(10): E(e['t'] + e['d'] * .85 * j / 10, 'harp', 62 + j * 3, .5, .22, -.4 + .08 * j)
E(DUR - 2.0, 'glockenspiel', 86, 1.4, .35, .2); E(DUR - 2.0, 'triangle', 'open', None, .25, .3)
S.seed(5)
music = S.render(ev, dur=DUR + 3, master=False); music = S.room(music, size=.55, mix=.25)[:N]
music = np.stack([hp(music[:, 0], 45), hp(music[:, 1], 45)], 1)
vo = np.zeros(N); env = np.zeros(N); cues = []
for e in EVJ['ev']:
    if e['type'] == 'sub': cues.append({'t0': e['t'], 't1': e['t1'], 'text': e['text']})
    if e['type'] != 'vo': continue
    x, sr = sf.read(os.path.join(HERE, 'vo', e['id'] + '.wav'), dtype='float32')
    if x.ndim > 1: x = x.mean(1)
    x = hp(resample_poly(x, SR, sr), 90); x = compress(x / (np.abs(x).max() + 1e-9) * .8, thr=.18, ratio=3.0)
    i0 = int(e['t'] * SR); i1 = min(N, i0 + len(x)); vo[i0:i1] += x[:i1 - i0]; env[max(0, i0 - int(.25 * SR)):min(N, i1 + int(.35 * SR))] = 1
k = int(.2 * SR); env = np.convolve(env, np.ones(k) / k, 'same')
json.dump(cues, open(os.path.join(HERE, 'out', 'cues.json'), 'w'), indent=1)
fx = np.zeros((N, 2))
def T(d): return np.arange(int(d * SR)) / SR
def servo(d, pitch):
    t = T(d); f = 150 * pitch * (1 + .35 * t / d); ph = 2 * np.pi * np.cumsum(f) / SR
    return bp(sum(np.sin(k * ph) / k for k in range(1, 12)), 500, 3500) * np.minimum(1, t / .015) * np.minimum(1, (d - t) / .03)
def blip(f, d=.05): t = T(d); return np.sin(2 * np.pi * f * t) * np.exp(-t / .012) * np.minimum(1, t / .002)
def noise(d, lo, hi): t = T(d); return bp(rng.standard_normal(len(t)), lo, hi) * np.sin(np.pi * t / d) ** 2
def crack(): t = T(1.6); x = rng.standard_normal(len(t)); return lp(x, 6000) * np.exp(-t / .05) + lp(x, 300) * np.exp(-t / .6) * 1.5
def rumble(d): t = T(d); return lp(brown(d + .1)[:len(t)], 120) * np.exp(-t / (d * .5)) * np.minimum(1, t / .3)
def splash(): t = T(.8); return lp(rng.standard_normal(len(t)), 2500) * np.exp(-t / .2) * np.minimum(1, t / .01)
def drip(): t = T(.15); f = 900 + 1200 * np.exp(-t / .02); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t / .04)
for e in EVJ['ev']:
    t, k = e['t'], e['type']
    if k == 'pull': add(fx, lp(whoosh(e['d']), 3200), t, .17, 0)
    elif k == 'word': add(fx, thump(1, 88), t, .12, -.2)
    elif k == 'count': add(fx, hp(click(1.9), 2500), t, .03, -.3)
    elif k == 'blink': add(fx, lp(click(.5), 3500), t, .06, .4)
    elif k == 'servo': add(fx, servo(.3, 1.2), t, .05, .4)
    elif k == 'lock': add(fx, clack(.9), t, .1, 0); add(fx, lp(ding(), 6000)[:int(.8 * SR)] * np.exp(-T(.8) / .25), t, .04, 0)
    elif k in ('fuse', 'arrive2'): add(fx, lp(ding(), 7000)[:int(1.2 * SR)] * np.exp(-T(1.2) / .4), t, .08, 0); add(fx, thump(1, 70), t, .12, 0)
    elif k == 'walk': [add(fx, blip(700 + 900 * rng.random(), .03), t + e['d'] * j / 70, .02, rng.uniform(-.6, .6)) for j in range(70)]
    elif k in ('zip', 'beam'): [add(fx, blip(900 + 1400 * j / 30, .03), t + e['d'] * j / 30, .015, -.6 + 1.2 * j / 30) for j in range(30)]
    elif k == 'crack': add(fx, crack(), t, .22, 0)
    elif k == 'thunder': add(fx, rumble(e.get('d', 3.0)), t, .6, 0)
    elif k == 'flash': add(fx, noise(.25, 3000, 9000), t, .08, 0)
    elif k == 'splash': add(fx, splash(), t, .2, 0)
    elif k == 'drip': add(fx, drip(), t, .08, rng.uniform(-.4, .4))
    elif k == 'pop': add(fx, pop(), t, .08, 0)
    elif k == 'wind': add(fx, noise(e.get('d', 2.0), 300, 2400), t, .06, 0)
    elif k == 'tick': add(fx, hp(click(1.5), 2000), t, .04, .2)
bed = CFG.get('bed', 'space')
if bed == 'space': b = lp(brown(DUR + .1)[:N], 260) * .014
elif bed == 'storm': b = lp(rng.standard_normal(N), 900) * .012 + lp(brown(DUR + .1)[:N], 200) * .01
elif bed == 'water': b = lp(rng.standard_normal(N), 700) * (.5 + .5 * np.sin(2 * np.pi * .2 * tt)) * .012
else: b = bp(rng.standard_normal(N), 300, 2500) * .006
fx += np.stack([b, np.roll(b, 700)], 1)
G = CFG.get('gain', 2.2)
duck = (1 - .68 * env)[:, None]
voice = np.stack([vo, vo], 1) * .55
mix = music * duck * G + fx * (1 - .3 * env)[:, None] + voice
mix = np.stack([compress(mix[:, 0], thr=.3, ratio=2.5), compress(mix[:, 1], thr=.3, ratio=2.5)], 1)
mix *= np.clip((DUR - tt) / .5, 0, 1)[:, None]; mix = np.stack([limit(mix[:, 0]), limit(mix[:, 1])], 1)
sf.write(os.path.join(HERE, 'out', 'mix.wav'), mix.astype(np.float32), SR)
m = env > .9; rv = 20 * np.log10(np.sqrt((voice[m] ** 2).mean())); rm = 20 * np.log10(np.sqrt(((music * duck * G)[m] ** 2).mean()) + 1e-9)
print(f'voice {rv:.1f} dB, music {rm:.1f} dB, diff {rv - rm:.1f} dB')
cr = S.credits(sorted({e['inst'] for e in ev})); open(os.path.join(HERE, 'out', 'instruments.txt'), 'w').write('\n'.join(cr) if isinstance(cr, list) else str(cr))
