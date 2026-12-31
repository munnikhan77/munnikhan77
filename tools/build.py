"""Draws the profile: a glowing staircase that starts at the hologram's neck and winds down through every section, in front of a nebula.
Run: python3 tools/build.py          (redraw)
     python3 tools/build.py --fetch  (also get fresh public GitHub numbers; the weekly workflow does this)
Every section is a panel 1000 wide with 160 of open space on each side, and the stairs enter and leave at x=860, so the pictures join up."""
import base64, hashlib, html, json, math, random, re, sys, urllib.request
from pathlib import Path
HERE = Path(__file__).parent; A = HERE / 'assets'; OUT = HERE.parent / 'line'; OUT.mkdir(exist_ok=True)
USER, DATA, X = 'munnikhan77', HERE / 'data.json', 860; HX, SIDE, W = 676, 160, 34   # hologram centre, space beside the panel, half width of the stairs

# ---------------- words ----------------
JOBS = [('BIT student', 'Model Institute of', 'Technology, Kathmandu'), ('Ambition Guru', 'Web developer: Vue,', 'React and Laravel'), ('Sociair', 'Admin, CMS and', 'on-page SEO')]
TOOLS = [  # rows of the keyboard: (icon, name)
    [('vuedotjs', 'Vue'), ('nuxt', 'Nuxt'), ('react', 'React'), ('typescript', 'TypeScript')], [('laravel', 'Laravel'), ('php', 'PHP'), ('mysql', 'MySQL'), ('python', 'Python')],
    [('threedotjs', 'Three.js'), ('html5', 'Canvas'), ('audio', 'Web Audio')], [('git', 'Git'), ('github', 'GitHub'), ('vercel', 'Vercel'), ('seo', 'SEO')]]
ROWS = [  # file, title, two lines, address, drawing
    ('college', 'Ambition Guru College', 'Official site of a Kathmandu college:', 'programs, admissions and campus life.', 'ambitiongurucollege.edu.np', 'cap'),
    ('inspire', 'Inspire 2082', 'A policy think tank: publications, events,', 'fellowships and podcasts.', 'inspire2082.org', 'digits'),
    ('ghunsa', 'Ghunsa Foundation', 'A bilingual site for an education and', 'healthcare non-profit.', 'ghunsa.org', 'himal'),
    ('wordfile', 'WordFile', 'A Word-style editor in the browser.', 'Opens and saves real .docx files.', 'wordfile.vercel.app', 'doc'),
    ('cubesnap', 'CubeSnap', "Photograph a Rubik's cube and get", 'the solution step by step.', 'rubiks-solver-flax.vercel.app', 'cube'),
    ('saanjh', 'Saanjh', 'An online nightwear store with', 'collections and a cart.', 'saanjh-store.vercel.app', 'moon'),
    ('mandala', 'Light Mandala', 'A drawing toy where every stroke', 'rings a singing bowl.', 'light-mandala.vercel.app', 'mandala')]

# ---------------- numbers ----------------
def fetch():
    get = lambda u: urllib.request.urlopen(urllib.request.Request(u, headers={'User-Agent': 'profile-readme'}), timeout=30).read().decode()
    page = get(f'https://github.com/users/{USER}/contributions')
    ids = {i: d for d, i in re.findall(r'data-date="([\d-]+)" id="([^"]+)"', page)}
    n = {ids[i]: int(c.replace(',', '')) if c != 'No' else 0 for i, c in re.findall(r'<tool-tip[^>]* for="([^"]+)"[^>]*>(No|[\d,]+) contribution', page) if i in ids}
    if len(n) < 300: raise SystemExit('GitHub page changed: contribution days not found, keeping the old numbers')
    DATA.write_text(json.dumps(dict(repos=json.loads(get(f'https://api.github.com/users/{USER}'))['public_repos'], days=sorted(n.items()))))
if '--fetch' in sys.argv: fetch()
D = json.loads(DATA.read_text())

# ---------------- drawing helpers ----------------
INK, SOFT, DIM, GLOW = '#ffffff', '#b9c4d2', '#8b97a8', '#a9d6ff'
b64 = lambda f: base64.b64encode((A / f).read_bytes()).decode()
FACE = {'T': 'thin.woff2', 'B': 'text.woff2', 'N': 'deva.woff2'}
esc = lambda s: html.escape(s, quote=False)
def T(x, y, s, size, fill=INK, f='B', extra=''): return f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" fill="{fill}" {extra}>{esc(s)}</text>'
CYCLE = 20; PLAN = [('hero', 1060), ('path', 660), ('h1', 120), *[(r[0], 230) for r in ROWS[:3]], ('h2', 120), *[(r[0], 230) for r in ROWS[3:]], ('tools', 600), ('year', 520), ('hello', 400)]
def sample(d, step):
    """Points at equal distances along a path made of M L H V C."""
    P, cur = [], (0, 0)
    for c, a in re.findall(r'([MLHVC])([^MLHVC]*)', d):
        a = [float(v) for v in re.findall(r'-?[\d.]+', a)]
        if c in 'HV': a = [a[0], cur[1]] if c == 'H' else [cur[0], a[0]]
        if c == 'C':
            for k in range(0, len(a), 6):
                b = [cur, *zip(a[k:k+6:2], a[k+1:k+6:2])]
                P += [tuple(sum(m * q[z] for m, q in zip(((1-t)**3, 3*t*(1-t)**2, 3*t*t*(1-t), t**3), b)) for z in (0, 1)) for t in (n / 60 for n in range(1, 61))]; cur = b[3]
        else:
            to = (a[0], a[1]); P += [to] if c == 'M' else [(cur[0] + (to[0]-cur[0])*n/20, cur[1] + (to[1]-cur[1])*n/20) for n in range(1, 21)]; cur = to
    acc = [0]
    for a, b in zip(P, P[1:]): acc.append(acc[-1] + math.dist(a, b))
    n = max(8, round(acc[-1] / step)); out, k = [], 0
    for m in range(n + 1):
        w = acc[-1] * m / n
        while k < len(P) - 2 and acc[k+1] < w: k += 1
        t = (w - acc[k]) / ((acc[k+1] - acc[k]) or 1); out.append((P[k][0] + (P[k+1][0]-P[k][0])*t, P[k][1] + (P[k+1][1]-P[k][1])*t))
    return out, acc[-1]
N = 17   # threads in the ribbon
line = lambda q: 'M' + 'L'.join(f'{x:.1f} {y:.1f}' for x, y in q)
def threads(name, Q, dust=(), k=1, run=(1, 4, 6, 8, 10, 13, 15)):
    """Q: one list of points per thread. Middle threads are white, outer ones blue; some carry a running light."""
    b = ''
    for i, q in enumerate(Q):
        u = abs(i / (len(Q) - 1) * 2 - 1); b += f'<path d="{line(q)}" fill="none" stroke="{"#ffffff" if u < .3 else GLOW if u < .7 else "#8f7bff"}" stroke-width="{1.9-u*.7:.1f}" stroke-opacity="{(.95-u*.45)*k:.2f}"/>'
    at = [n for n, _ in PLAN].index(name) / len(PLAN)
    for m, i in enumerate(run):
        L = sum(math.dist(a, c) for a, c in zip(Q[i], Q[i][1:])); t = L / 230 + 1.5; z = 60 + m * 17 % 70
        b += f'<path class="run" d="{line(Q[i])}" fill="none" stroke="#fff" stroke-width="3.4" stroke-linecap="round" stroke-dasharray="{z} {L+z+20:.0f}" stroke-dashoffset="{z+4}"><animate attributeName="stroke-dashoffset" values="{z+4};{-L-10:.0f}" dur="{t:.1f}s" begin="{-(m*.143+at)*t:.1f}s" repeatCount="indefinite"/></path>'
    return b + ''.join(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r:.1f}" fill="#fff" opacity="{o:.2f}"/>' for x, y, r, o in dust)
def ribbon(name, d, W=30, step=12, head=1, tail=1):
    C, L = sample(d, step); n = len(C); r = random.Random(name); Q = [[] for _ in range(N)]; dust = []
    for m, (x, y) in enumerate(C):
        a, c = C[max(0, m-1)], C[min(n-1, m+1)]; h = math.dist(a, c) or 1; nx, ny = -(c[1]-a[1])/h, (c[0]-a[0])/h; w = L * m / (n-1)
        e = lambda v: (lambda t: t*t*(3-2*t))(max(0, min(1, v / 150))); env = e(w if head else 1e9) * e(L - w if tail else 1e9)
        for i in range(N):
            u = i / (N-1) * 2 - 1; o = u*5 + env * W * (u * math.cos(w/105) * .8 + .42 * math.sin(w/64 + 2.4*u)); Q[i].append((x + nx*o, y + ny*o))
        for _ in range(2):
            if r.random() < .5 * env: g = r.gauss(0, W * 1.05); dust.append((x + nx*g, y + ny*g, r.uniform(.8, 2.3), r.uniform(.25, .95)))
    dust = [d for d in dust if not (d[0] < 480 and d[1] < 105) and not (name == 'hero' and d[0] < 800 and d[1] > 830)]
    return threads(name, Q, dust, *((.8, (5, 11)) if W == 0 else ()))
HALO = f'<radialGradient id="halo"><stop stop-color="#2f6bff" stop-opacity=".42"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></radialGradient>'

# ---------------- holograms: 3D points and lines, turned a little in every frame ----------------
def holo(lines, dots, frames, dur, tilt=.42, size=1, cy=115):
    def view(v, a):
        x, y, z = v; x, z = x*math.cos(a) + z*math.sin(a), -x*math.sin(a) + z*math.cos(a); y, z = y*math.cos(tilt) - z*math.sin(tilt), y*math.sin(tilt) + z*math.cos(tilt)
        k = size * 420 / (420 + z); return HX + x*k, cy + y*k
    f1 = [''.join(line([view(v, a) for v in l]) for l in lines) for a in frames]; f2 = [''.join('M%.1f %.1fh.01' % view(v, a) for v in dots) for a in frames]
    one = lambda f, c, w, o: f'<path d="{f[0]}" fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity="{o}" stroke-linecap="round" stroke-linejoin="round"><animate attributeName="d" values="{";".join(f)}" dur="{dur}s" repeatCount="indefinite"/></path>'
    return one(f1, GLOW, 4.5, .16) + one(f1, '#d9edff', 1.5, .9) + (one(f2, '#fff', 3.6, 1) if dots else '')
swing = lambda a, n=16: [a * math.sin(math.tau*i/n) for i in range(n+1)]
def h_cap():
    S = 66; g = [-S + S*2*i/6 for i in range(7)]; top = -26
    L = [[(v, top, -S), (v, top, S)] for v in g] + [[(-S, top, v), (S, top, v)] for v in g]
    ring = lambda y, r: [(r*math.cos(math.tau*i/20), y, r*math.sin(math.tau*i/20)) for i in range(21)]
    L += [ring(y, 37) for y in (-14, 0, 14, 26)] + [[(37*math.cos(a), top, 37*math.sin(a)), (37*math.cos(a), 26, 37*math.sin(a))] for a in [math.tau*i/10 for i in range(10)]] + [[(0, top-3, 0), (S, top-3, S), (S+2, 24, S+2)]] + [[(S+2, 22, S+2), (S+2+q, 44, S+2)] for q in (-7, -3, 0, 3, 7)]
    return holo(L, [(a, top, b) for a in g for b in g if abs(a) == S or abs(b) == S], [math.pi/4 + a for a in swing(.55)], 9, .5)
def h_digits():
    oval = lambda cx, cy, a, b, n=18: [(cx + a*math.sin(math.tau*i/n), cy - b*math.cos(math.tau*i/n)) for i in range(n+1)]
    two = [(-17*math.cos(math.pi*i/9), -20 - 18*math.sin(math.pi*i/9)) for i in range(10)] + [(14, -8), (6, 6), (-6, 20), (-17, 36), (-5, 36), (6, 36), (18, 36)]
    G = {'2': [two], '0': [oval(0, 0, 17, 38)], '8': [oval(0, -20, 14, 18, 14), oval(0, 18, 17, 19, 16)]}; L, P = [], []
    for k, c in enumerate('2082'):
        for g in G[c]:
            f, b = ([(x - 72 + k*48, y, z) for x, y in g] for z in (-8, 8)); L += [f, f, b] + [[u, v] for u, v in zip(f[::2], b[::2])]; P += f
    return holo(L, P, swing(.42), 7, .1)
def h_himal():
    n = 15; f = lambda x, z: 44 - 98*math.exp(-((x-4)**2 + (z-2)**2)/620) - 52*math.exp(-((x+44)**2 + (z+8)**2)/420) - 40*math.exp(-((x-46)**2 + (z-14)**2)/360) + 3*math.sin(x*.31)*math.cos(z*.27)
    g = [-78 + 156*i/(n-1) for i in range(n)]
    return holo([[(x, f(x, z), z) for x in g] for z in g] + [[(x, f(x, z), z) for z in g] for x in g], [(x, f(x, z), z) for x in g for z in g if f(x, z) < 8], swing(.7), 11, .38)
def h_doc():
    w = lambda x, y: (x, y, 9*math.sin(y/26) + x*x/160); e = [-68 + 136*i/12 for i in range(13)]
    L = [[w(x, y) for y in e] for x in (-50, 50)] + [[w(-50 + 100*i/8, y) for i in range(9)] for y in (-68, 68)]
    L += [[w(-36 + (q+36)*i/8, y) for i in range(9)] for y, q in ((-46, 6), (-28, 36), (-14, 30), (0, 36), (14, 12), (32, 36), (46, 22))] + [[(x, y, z+16) for x, y, z in [w(-50 + 100*i/8, yy) for i in range(9)]] for yy in (-68, 68)] + [[(x, y, z+16) for x, y, z in [w(q, yy) for yy in e]] for q in (-50, 50)]
    return holo(L, [w(x, y) for x in (-50, 50) for y in e] + [w(-36, y) for y in (-46, -28, -14, 0, 14, 32, 46)], swing(.75), 8, .14)
def h_cube():
    S = 46; g = [-S, -S/3, S/3, S]; L, P = [], set()
    for a in g:
        for b in (-S, S): L += [[(a, -S, b), (a, S, b)], [(b, -S, a), (b, S, a)], [(-S, a, b), (S, a, b)], [(b, a, -S), (b, a, S)], [(a, b, -S), (a, b, S)], [(-S, b, a), (S, b, a)]]
        for c in g:
            for b in (-S, S): P |= {(a, c, b), (a, b, c), (b, a, c)}
    return holo(L, sorted(P), [math.pi/2*i/10 for i in range(11)], 6, .56)
def h_moon():
    r = random.Random(3); R, b = 74, ''
    for i in range(37):
        y = -R + 2*R*i/36; o = math.sqrt(max(0, R*R - y*y)); q = (y + 14)**2; inner = 34 - math.sqrt(62**2 - q) if q < 62**2 else None; x2 = min(o, inner) if inner is not None else o
        if x2 - (-o) < 1 or i in (0, 36): continue
        b += f'<path d="M{HX-o:.1f} {115+y:.1f}Q{HX-o+(x2+o)*.4:.1f} {115+y+3:.1f} {HX+x2:.1f} {115+y:.1f}" fill="none" stroke="url(#mn)" stroke-width="1.7"/>' + f'<circle cx="{HX-o:.1f}" cy="{115+y:.1f}" r="2" fill="#fff"/><circle cx="{HX+x2:.1f}" cy="{115+y:.1f}" r="1.2" fill="#fff"/>'
    st = ''.join(f'<path class="b" style="animation-duration:{r.uniform(1.5,4):.1f}s" transform="translate({HX+x} {115+y}) scale({k})" d="M0 -9L1.500 -1.500L9 0L1.500 1.500L0 9L-1.500 1.500L-9 0L-1.500 -1.500Z" fill="#fff"/>' for x, y, k in ((34,-18,1.1),(58,14,.7),(20,16,.6),(66,-44,.8),(40,44,.5)))
    return f'<g transform="translate(14 0)"><g><animateTransform attributeName="transform" type="rotate" values="-6 {HX} 115;6 {HX} 115;-6 {HX} 115" dur="8s" repeatCount="indefinite"/>{b}</g>{st}</g>'
def h_mandala():
    def chords(n, k, R): return ''.join(f'M{R*math.sin(math.tau*i/n):.1f} {-R*math.cos(math.tau*i/n):.1f}L{R*math.sin(math.tau*(i+k)/n):.1f} {-R*math.cos(math.tau*(i+k)/n):.1f}' for i in range(n))
    b = ''
    for n, k, R, c, d in ((36, 13, 84, GLOW, 60), (24, 7, 52, '#fff', -44), (12, 5, 24, '#fff', 30)):
        b += f'<g><animateTransform attributeName="transform" type="rotate" from="0" to="{360 if d>0 else -360}" dur="{abs(d)}s" repeatCount="indefinite"/><path d="{chords(n,k,R)}" fill="none" stroke="{c}" stroke-width="1.2" stroke-opacity=".75"/>' + ''.join(f'<circle cx="{R*math.sin(math.tau*i/n):.1f}" cy="{-R*math.cos(math.tau*i/n):.1f}" r="2.2" fill="#fff"/>' for i in range(n)) + '</g>'
    return f'<g transform="translate({HX} 115)">{b}</g>'
ART = dict(cap=h_cap, digits=h_digits, himal=h_himal, doc=h_doc, cube=h_cube, moon=h_moon, mandala=h_mandala)

def sky(name):
    """Nebula, stars and constellations. The panel in the middle keeps the words easy to read."""
    h = dict(PLAN)[name]; r = random.Random('sky' + name); b = f'<image href="data:image/webp;base64,{b64(f"nebula/{name}.webp")}" x="{-SIDE}" y="0" width="{1000+2*SIDE}" height="{h}" preserveAspectRatio="none"/>'
    b += f'<rect width="1000" height="{h}" fill="#0a1130" fill-opacity=".66"/><path d="M0 0V{h}M1000 0V{h}" stroke="#9db8ff" stroke-width="1.6" stroke-opacity=".5"/>'
    for i in range(h // 9):
        x = r.uniform(-SIDE, 1000 + SIDE); out = x < 0 or x > 1000; b += f'<circle cx="{x:.0f}" cy="{r.uniform(3, h-3):.0f}" r="{r.uniform(.7, 2.1 if out else 1.3):.1f}" fill="{r.choice(("#fff", "#cfe0ff", "#e3cfff"))}" opacity="{r.uniform(.35, 1) if out else r.uniform(.12, .4):.2f}"' + (f' class="b" style="animation-delay:-{r.uniform(0, 4):.1f}s"/>' if out and i % 4 == 0 else '/>')
    at = dict(hero=((-SIDE, 330), (1000, 560)), path=((-SIDE, 330), (1000, 60)), inspire=((1000, 10),), wordfile=((-SIDE, 10),), saanjh=((1000, 10),), tools=((-SIDE, 210),), year=((1000, 170),))
    for x0, y0 in at.get(name, ()):
        tall = min(300, h - y0 - 15); k = 7 if tall > 250 else 5; P = [(x0 + r.uniform(*((22, 80), (60, 138), (30, 138))[m % 3]), y0 + 14 + (tall - 28)*m/(k-1) + r.uniform(-9, 9)) for m in range(k)]
        b += f'<path d="{line(P)}{line([P[1], P[3]] if x0 < 0 else [P[0], P[2]])}" fill="none" stroke="#bcd0ff" stroke-width="1.4" stroke-opacity=".55"/>'
        b += ''.join(f'<g transform="translate({x:.0f} {y:.0f})"><circle r="10" fill="#a9c4ff" opacity=".18"/><path class="b" style="animation-delay:-{m*.6:.1f}s" d="M0 -9L1.600 -1.600L9 0L1.600 1.600L0 9L-1.600 1.600L-9 0L-1.600 -1.600Z" fill="#fff"/></g>' for m, (x, y) in enumerate(P))
    return b
def stairs(name, d, a=1, z=1, fade=170, tip=1):
    """Steps, posts and hand rails along a path. a and z: width at the start and at the end (0 to 1)."""
    C, L = sample(d, 15); n = len(C); E, b = [], ''; s_ = lambda t: (lambda t: t*t*(3-2*t))(max(0, min(1, t)))
    for m, (x, y) in enumerate(C):
        p, q = C[max(0, m-1)], C[min(n-1, m+1)]; h = math.dist(p, q) or 1; w = L*m/(n-1)
        if m in (0, n-1) and name != 'hero' or m == n-1: p, q, h = (0, 0), (0, 1), 1
        k = W * (a + (1-a)*s_(w/fade)) * (z + (1-z)*s_((L-w)/fade)); nx, ny = -(q[1]-p[1])/h*k, (q[0]-p[0])/h*k*tip; E.append(((x+nx, y+ny), (x-nx, y-ny), k/W))
    mix = lambda u, v, t: (u[0] + (v[0]-u[0])*t, u[1] + (v[1]-u[1])*t); up = lambda v, k: (v[0], v[1] - 17*k)
    for m, ((l, r_, k), (l2, r2, k2)) in enumerate(zip(E, E[1:])):
        if k < .06: continue
        f, g = mix(l, l2, .62), mix(r_, r2, .62)
        b += f'<path d="{line([l, r_, g, f])}Z" fill="url(#tread)" fill-opacity="{.62*min(1, k*1.6):.2f}"/><path d="{line([f, g, r2, l2])}Z" fill="#060b22" fill-opacity=".6"/><path d="{line([f, g])}" stroke="#dcebff" stroke-width="1.7" stroke-opacity=".85"/>'
        if m % 2 == 0: b += f'<path d="{line([l, up(l, k)])}{line([r_, up(r_, k)])}" stroke="#a9c4ff" stroke-width="1" stroke-opacity=".6"/>'
        if m % 3 == 0: t = 5; b += f'<path d="{line([l, r_, g, f])}Z" fill="#cfe4ff" opacity="0"><animate attributeName="opacity" values="0;.85;0;0" keyTimes="0;.06;.24;1" dur="{t}s" begin="{m/n*2.4 - t:.2f}s" repeatCount="indefinite"/></path>'
    for side, c in ((0, GLOW), (1, '#c3a6ff')):
        base = line([e[side] for e in E]); top = line([up(e[side], e[2]) for e in E] + ([E[-1][side]] if z == 1 else [])); z_ = 70
        b += f'<path d="{top}" fill="none" stroke="{c}" stroke-width="9" stroke-opacity=".15"/><path d="{base}" fill="none" stroke="{c}" stroke-width="2" stroke-opacity=".9"/><path d="{top}" fill="none" stroke="#f0f6ff" stroke-width="2.200"/>'
        b += f'<path class="run" d="{top}" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-dasharray="{z_} {L*1.4+90:.0f}" stroke-dashoffset="{z_+4}"><animate attributeName="stroke-dashoffset" values="{z_+4};{-L*1.4-10:.0f}" dur="{L/170+1.5:.1f}s" repeatCount="indefinite"/></path>'
    return b
TREAD = '<linearGradient id="tread" gradientUnits="userSpaceOnUse" x1="780" y1="0" x2="980" y2="0"><stop stop-color="#3f7dff"/><stop offset=".55" stop-color="#8fb8ff"/><stop offset="1" stop-color="#8a5cf0"/></linearGradient>'
def save(name, title, body, defs=''):
    h = dict(PLAN)[name]; used = [f for f in FACE if f'font-family="{f}"' in body]
    fonts = ''.join(f"@font-face{{font-family:{f};src:url(data:font/woff2;base64,{b64(FACE[f])}) format('woff2')}}" for f in used)
    (OUT / f'{name}.svg').write_text(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{-SIDE} 0 {1000+2*SIDE} {h}" width="{1000+2*SIDE}" height="{h}" role="img" aria-label="{html.escape(title)}"><title>{esc(title)}</title>'
        f'<style>{fonts}text{{white-space:pre}}@keyframes b{{50%{{opacity:.45}}}}.b{{animation:b 4s ease-in-out infinite}}@media (prefers-reduced-motion:reduce){{.b{{animation:none}}.run{{display:none}}}}</style>'
        f'<defs>{defs}{TREAD}</defs>{sky(name)}{body}</svg>')
def smooth(p):
    """Soft curve through points (Catmull-Rom)."""
    q = [p[0], *p, p[-1]]; d = ''
    for a, b, c, e in zip(q, q[1:], q[2:], q[3:]): d += f'C{b[0]+(c[0]-a[0])/6:.1f} {b[1]+(c[1]-a[1])/6:.1f} {c[0]-(e[0]-b[0])/6:.1f} {c[1]-(e[1]-b[1])/6:.1f} {c[0]:.1f} {c[1]:.1f}'
    return d

# ---------------- sections ----------------
def hero():
    k = 640 / 498; fx, fy = 180, 20; at = lambda x, y: (fx + x*k, fy + y*k)
    eyes = ''.join(f'<ellipse cx="{at(x,y)[0]:.0f}" cy="{at(x,y)[1]:.0f}" rx="{r}" ry="{r*.3:.0f}" fill="url(#e)" class="b"/>' for x, y, r in ((222, 248, 96), (359, 251, 66)))
    img = f'<g clip-path="url(#c)"><image href="data:image/webp;base64,{b64("face.webp")}" x="{fx}" y="{fy}" width="640" height="{618*k:.0f}" mask="url(#m)"/></g>'
    img = f'<g style="mix-blend-mode:screen"><g style="isolation:isolate"><rect x="{fx-6}" y="{fy-6}" width="652" height="{618*k+12:.0f}"/>{img}<rect x="{fx}" y="{fy}" width="640" height="{618*k:.0f}" fill="url(#tint)" style="mix-blend-mode:multiply"/></g></g>'
    ring = lambda rx, ry, a, c, t, half: f'<g transform="rotate({a} 500 400)"><path d="M{500-rx} 400A{rx} {ry} 0 0 {half} {500+rx} 400" fill="none" stroke="{c}" stroke-width="8" stroke-opacity=".13"/><path d="M{500-rx} 400A{rx} {ry} 0 0 {half} {500+rx} 400" fill="none" stroke="{c}" stroke-width="1.8" stroke-opacity="{.85 if not half else .45}"/><path d="M{500-rx} 400A{rx} {ry} 0 0 {half} {500+rx} 400" fill="none" stroke="#fff" stroke-width="3.6" stroke-linecap="round" pathLength="100" stroke-dasharray="9 200"><animate attributeName="stroke-dashoffset" values="{"9;-209" if not half else "118;-100"}" dur="{t}s" repeatCount="indefinite"/></path></g>'
    R3 = ((410, 92, -13, '#9fc6ff', 8), (440, 120, 11, '#b48cff', 11), (372, 70, -4, '#7fa4ff', 9)); back, front = (''.join(ring(*q, h_) for q in R3) for h_ in (1, 0))
    img = '<ellipse cx="500" cy="380" rx="480" ry="400" fill="url(#aura)"/>' + back + img + f'<g mask="url(#rm)">{front}</g>'
    d = f'M602 640C602 690 603 722 617 742C640 772 690 766 740 774C820 786 {X} 800 {X} 900V1060'
    save('hero', 'Munni Khan, web developer', img + eyes + stairs('hero', d, a=.05, fade=330)
         + T(60, 822, 'मुन्\u200dनी खान', 34, SOFT, 'N') + T(54, 932, 'Munni Khan', 110, INK, 'T', 'letter-spacing="-2"') + T(60, 988, 'Web developer. I build websites that', 30, SOFT) + T(60, 1026, 'clients can edit themselves.', 30, SOFT),
         f'<clipPath id="c"><rect x="{fx+4}" y="{fy+4}" width="626" height="{618*k-8:.0f}"/></clipPath><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop offset=".8" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>'
         f'<mask id="m"><rect x="{fx}" y="{fy}" width="640" height="{618*k:.0f}" fill="url(#g)"/></mask><radialGradient id="e"><stop stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="tint" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#c7a6ff"/><stop offset=".45" stop-color="#9fd0ff"/><stop offset="1" stop-color="#86a8ff"/></linearGradient><radialGradient id="aura"><stop stop-color="#4a63e8" stop-opacity=".26"/><stop offset=".55" stop-color="#7a3fc4" stop-opacity=".2"/><stop offset="1" stop-color="#7a3fc4" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="rg"><stop offset=".8" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient><mask id="rm"><rect x="-160" width="1320" height="1060" fill="#fff"/><ellipse cx="490" cy="400" rx="290" ry="380" fill="url(#rg)"/></mask>')
def path():
    """A spiral staircase of light. Every frame moves each step to the place of the next one, so it climbs for ever."""
    cx, top, bot, n, turns, F = 700, 96, 566, 54, 3.4, 6; b = ''
    R = lambda t: 74 + 96 * t**1.15                      # t: 0 at the top, 1 at the bottom
    def at(t, r, da=0, dy=0): a = t * turns * math.tau + da; return cx + r*math.cos(a), top + (bot-top)*t + r*.30*math.sin(a) + dy
    steps = []
    for i in range(-1, n + 1):
        fr, op = [], []
        for f in range(F + 1):
            t = (i + 1 - f/F) / n; c = max(0, min(1, t)); w = .5 * turns * math.tau / n * .86; r = R(max(0, t))
            q = [at(t, 16, -w), at(t, r, -w), at(t, r, w), at(t, 16, w)]; fr.append(line(q) + 'Z' + line([q[1], (q[1][0], q[1][1]+9), (q[2][0], q[2][1]+9), q[2]]))
            edge = min(1, max(0, t)*9, max(0, 1-t)*9); op.append((.30 + .70 * (math.sin(t*turns*math.tau) + 1)/2) * edge)
        an = lambda k, v: f'<animate attributeName="{k}" values="{";".join(v)}" dur="1.5s" repeatCount="indefinite"/>'
        steps.append((math.sin((i + .5)/n * turns * math.tau), f'<path d="{fr[0]}" fill="url(#st)" fill-opacity=".34" stroke="url(#sl)" stroke-width="1.7" stroke-linejoin="round" opacity="{op[0]:.2f}">{an("d", fr)}{an("opacity", [f"{o:.2f}" for o in op])}</path>'))
    def rail(k, dy):                                     # hand rails, split into the far and the near side
        far, near = '', ''; pts = [(at(m/400, R(m/400)*k, 0, dy), math.sin(m/400*turns*math.tau)) for m in range(8, 393)]
        for (a, z), (c, _) in zip(pts, pts[1:]):
            seg = f'M{a[0]:.1f} {a[1]:.1f}L{c[0]:.1f} {c[1]:.1f}'
            if z < 0: far += seg
            else: near += seg
        return far, near
    r1, r2 = rail(1.02, -30), rail(1.02, -4)
    st = lambda d, w, o: f'<path d="{d}" fill="none" stroke="url(#sl)" stroke-width="{w}" stroke-opacity="{o}" stroke-linecap="round"/>'
    b += st(r1[0], 1.4, .4) + ''.join(x for z, x in sorted(steps, key=lambda v: v[0]) if z < 0)
    b += f'<ellipse cx="{cx}" cy="{(top+bot)/2}" rx="46" ry="{(bot-top)/2+30}" fill="url(#core)"/><path d="M{cx} {top-10}V{bot+10}" stroke="#fff" stroke-width="3.5" class="b"/>'
    b += ''.join(x for z, x in sorted(steps, key=lambda v: v[0]) if z >= 0) + st(r1[1], 6, .18) + st(r1[1], 2.4, 1)
    r = random.Random(8); b += ''.join(f'<circle cx="{cx+r.gauss(0,120):.0f}" cy="{r.uniform(top,bot):.0f}" r="{r.uniform(.8,2.2):.1f}" fill="#fff"><animateTransform attributeName="transform" type="translate" values="0 40;0 -70" dur="{(d:=r.uniform(4,8)):.1f}s" begin="-{r.uniform(0,8):.1f}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0;1;0" dur="{d:.1f}s" begin="-{r.uniform(0,8):.1f}s" repeatCount="indefinite"/></circle>' for _ in range(34))
    for (t, l1, l2), k, y in zip(JOBS, (.86, .52, .18), (478, 322, 166)):     # first job at the bottom, newest on top
        ry = top + (bot-top)*k; rx = R(k) + 34; e = f'cx="{cx}" cy="{ry:.0f}" rx="{rx:.0f}" ry="{rx*.30:.0f}" fill="none"'
        b += f'<ellipse {e} stroke="{GLOW}" stroke-width="9" stroke-opacity=".16"/><ellipse {e} stroke="{GLOW}" stroke-width="1.6" stroke-opacity=".8"/><ellipse {e} stroke="#fff" stroke-width="3.6" stroke-linecap="round" pathLength="100" stroke-dasharray="16 34"><animate attributeName="stroke-dashoffset" values="0;-100" dur="7s" repeatCount="indefinite"/></ellipse>'
        x1 = cx - rx; b += f'<path d="M{x1:.0f} {ry:.0f}H{x1-34:.0f}L380 {y-9}H364" fill="none" stroke="{GLOW}" stroke-width="1.6" stroke-opacity=".8"/><circle cx="{x1:.0f}" cy="{ry:.0f}" r="14" fill="{GLOW}" opacity=".35" class="b"/><circle cx="{x1:.0f}" cy="{ry:.0f}" r="5.500" fill="#fff"/>'
        b += f'<rect x="44" y="{y-40}" width="320" height="124" rx="14" fill="url(#card)" stroke="#8fb0f5" stroke-opacity=".6" stroke-width="1.5"/><path d="M250 {y-40}h84l-10 9h-64z" fill="{GLOW}" fill-opacity=".55"/>'
        b += T(64, y, t, 25, INK, 'T') + T(64, y+34, l1, 23, SOFT) + T(64, y+63, l2, 23, SOFT)
    into = stairs('path', f'M{X} 0C{X} 60 {cx} 30 {cx} {top}', z=.3, fade=90); out_ = stairs('path', f'M{cx} {bot}C{cx} 625 {X} 600 {X} 660', a=.3, fade=90)
    save('path', 'The way up: ' + ', '.join(f'{a} ({b_} {c})' for a, b_, c in JOBS), f'<ellipse cx="{cx}" cy="340" rx="290" ry="300" fill="url(#hz)"/>' + into + out_ + b + T(58, 82, 'The way up', 34, GLOW, 'T'),
         '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#2a3a6e" stop-opacity=".85"/><stop offset="1" stop-color="#0d1533" stop-opacity=".85"/></linearGradient>' f'<radialGradient id="hz"><stop stop-color="#2f6bff" stop-opacity=".34"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></radialGradient><radialGradient id="core"><stop stop-color="{GLOW}" stop-opacity=".6"/><stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="sl" gradientUnits="userSpaceOnUse" x1="0" y1="90" x2="0" y2="620"><stop stop-color="#fff"/><stop offset=".45" stop-color="{GLOW}"/><stop offset="1" stop-color="#4f8dff"/></linearGradient><linearGradient id="st" gradientUnits="userSpaceOnUse" x1="{cx-170}" y1="0" x2="{cx+170}" y2="0"><stop stop-color="#1d4fd0"/><stop offset=".5" stop-color="{GLOW}"/><stop offset="1" stop-color="#1d4fd0"/></linearGradient>')
def heading(name, t): save(name, t, T(60, 80, t, 34, GLOW, 'T') + stairs(name, f'M{X} 0V120'))
def row(n, t, l1, l2, url, art):
    y, a, c = 186, 96, 27   # the platform under the hologram
    top = f'M{HX-a} {y}L{HX} {y-c}L{HX+a} {y}L{HX} {y+c}Z'
    plate = f'<ellipse cx="{HX}" cy="118" rx="135" ry="112" fill="url(#halo)"/><path d="M{HX-a} {y}L{HX} {y+c}L{HX+a} {y}v11L{HX} {y+c+11}L{HX-a} {y+11}Z" fill="#16245c" stroke="#7f9cf0" stroke-width="1.3"/><path d="{top}" fill="url(#plate)" stroke="#cfe0ff" stroke-width="1.8"/><path d="M{HX-a*.66:.0f} {y}L{HX} {y-c*.66:.0f}L{HX+a*.66:.0f} {y}L{HX} {y+c*.66:.0f}Z" fill="none" stroke="#fff" stroke-width="1.4" class="b"/><path d="M{HX-62} {y}L{HX-92} 40H{HX+92}L{HX+62} {y}Z" fill="url(#beam)"/>'
    save(n, f'{t}. {l1} {l2} {url}', stairs(n, f'M{X} 0C{X} 62 928 58 928 115C928 172 {X} 168 {X} 230', tip=.6) + plate + f'<g transform="translate({HX} 96) scale(.86) translate({-HX} -115)">{ART[art]()}</g>'
         + T(60, 76, t, 29, INK, 'T') + T(60, 115, l1, 24, SOFT) + T(60, 146, l2, 24, SOFT) + T(60, 182, url, 22, GLOW),
         HALO + '<linearGradient id="mn"><stop stop-color="#fff"/><stop offset="1" stop-color="#8f9bff"/></linearGradient><linearGradient id="plate" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#5f8cff" stop-opacity=".75"/><stop offset="1" stop-color="#6a45c8" stop-opacity=".6"/></linearGradient><linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#9fc0ff" stop-opacity=".34"/><stop offset="1" stop-color="#9fc0ff" stop-opacity="0"/></linearGradient>')
def icon(n, x, y, z):
    if n == 'audio': return ''.join(f'<path d="M{x+3+i*6.4:.1f} {y+z/2-h}V{y+z/2+h}" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>' for i, h in enumerate((5, 12, 17, 9, 14, 5)))
    if n == 'seo': return f'<circle cx="{x+15}" cy="{y+15}" r="11" fill="none" stroke="#fff" stroke-width="4"/><path d="M{x+23.5} {y+23.5}L{x+33} {y+33}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({z/24:.3f})" fill="#fff" d="{re.search(" d=.([^>]+?)[^0-9a-zA-Z.]/?>", (A / f"{n}.svg").read_text()).group(1)}"/>'
def tools():
    x0, y0, w, h = 50, 122, 900, 424; r = random.Random(2); order = list(range(15)); r.shuffle(order); D_ = 15 * .55; k = 0
    b = f'<rect x="{x0-14}" y="{y0-10}" width="{w+28}" height="{h+34}" rx="40" fill="url(#under)"/><rect x="{x0}" y="{y0+12}" width="{w}" height="{h}" rx="30" fill="#141d42" stroke="#5a6fb8" stroke-width="1.5"/><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="30" fill="#0b1230" fill-opacity=".94" stroke="url(#kb)" stroke-width="2"/>'
    for j, row_ in enumerate(TOOLS):
        ind = (0, 26, 52, 12)[j]; tail_ = (30, 4, 0, 18)[j]; x, y = x0 + 24 + ind, y0 + 22 + j*97; gap = 12; size = [len(l) + 7 for _, l in row_]; free = w - 48 - ind - tail_ - gap*(len(row_)-1)
        for (n, l), q in zip(row_, size):
            kw = free * q / sum(size); a = order[k] / 15; f1, f2, f3 = a + .004, a + .022, a + .062; k += 1
            press = f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 8;0 0;0 0" keyTimes="0;{f1:.4f};{f2:.4f};{f3:.4f};1" dur="{D_:.2f}s" repeatCount="indefinite"/>'
            lit = lambda lo, hi: f'<animate attributeName="opacity" values="{lo};{lo};{hi};{lo};{lo}" keyTimes="0;{f1:.4f};{f2:.4f};{min(.999, f3+.03):.4f};1" dur="{D_:.2f}s" repeatCount="indefinite"/>'
            box = lambda dy, more: f'<rect x="{x:.1f}" y="{y+dy}" width="{kw:.1f}" height="74" rx="15" {more}/>'
            b += box(12, 'fill="#0e1636" stroke="#6b80c8" stroke-opacity=".7" stroke-width="1.3"') + f'<g>{press}' + box(0, 'fill="url(#key)" stroke="url(#ke)" stroke-width="1.8"') + f'<g opacity="0">{lit(0, 1)}' + box(0, 'fill="url(#lit)" stroke="#fff" stroke-width="2.5"') + '</g>'
            tw = 23 * sum(.86 if c.isupper() else .3 if c in 'il.j ' else .42 if c in 'rt' else .66 for c in l); ix = x + (kw - 36 - 13 - tw)/2; b += icon(n, ix, y+19, 36) + T(round(ix + 49, 1), y+45, l, 23, INK, 'T') + '</g>'; x += kw + gap
    cable = stairs('tools', f'M{X} 0V{y0+4}'); out_ = stairs('tools', f'M{X} {y0+h+4}V600')
    save('tools', 'What I work with: ' + ', '.join(l for q in TOOLS for _, l in q), T(58, 82, 'What I work with', 34, GLOW, 'T') + cable + out_ + b,
         f'<radialGradient id="under"><stop offset=".6" stop-color="#2f6bff" stop-opacity=".5"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></radialGradient><linearGradient id="kb" x1="1" y1="0" x2="0" y2="1"><stop stop-color="#fff"/><stop offset=".4" stop-color="{GLOW}"/><stop offset="1" stop-color="#2f5fd0"/></linearGradient>'
         f'<linearGradient id="key" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#2c3966"/><stop offset="1" stop-color="#151e40"/></linearGradient><linearGradient id="lit" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#3f7dff"/><stop offset="1" stop-color="#8a4fe0"/></linearGradient><linearGradient id="ke" x1="0" y1="0" x2="0" y2="1"><stop stop-color="{GLOW}"/><stop offset="1" stop-color="#2f5fd0"/></linearGradient>')
def year():
    days = D['days']; n = len(days); base = 330; w = 880 / n
    weeks = [sum(c for _, c in days[i:i+7]) for i in range(0, n, 7)]; top = max(weeks); v = 880 / len(weeks)
    d = f'M{X} 0C{X} 205 25 95 25 270C25 310 35 {base} 60 {base}H940C990 {base} 985 380 975 420C960 480 {X} 460 {X} 520'
    beat = ''
    for i, c in enumerate(weeks):   # each week is a beam of light standing on the ribbon
        if c: x, h = 60 + (i+.5)*v, 12 + 150*c/top; beat += f'<rect x="{x-5:.1f}" y="{base-h:.1f}" width="10" height="{h:.1f}" fill="url(#wk)" opacity=".5"/>' + ''.join(f'<path d="M{x+o:.1f} {base}V{base-h*k:.1f}" stroke="url(#wk)" stroke-width="1.5"/>' for o, k in ((-4, .78), (-1.4, .95), (1.4, 1), (4, .85))) + f'<circle cx="{x:.1f}" cy="{base-h:.1f}" r="3.2" fill="#fff" class="b" style="animation-delay:-{i%7*.5}s"/>'
    M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    ticks = ''.join(T(round(60+i*w), 372, M[int(dt[5:7])-1], 20, DIM) for i, (dt, _) in enumerate(days) if dt[8:] == '01' and i < n - 12)
    nums = ''.join(T(x, 440, str(v), 38, INK, 'T') + T(x, 476, l, 22, SOFT) for x, v, l in ((60, sum(c for _, c in days), 'contributions, last year'), (400, D['repos'], 'public repos'), (640, 2024, 'joined GitHub')))
    save('year', f"{sum(c for _, c in days)} contributions in the last year, {D['repos']} public repos, on GitHub since 2024", T(58, 74, 'A year of commits', 34, GLOW, 'T') + stairs('year', f'M{X} 0C{X} 65.6 774.5 98.9 658.2 119.7', z=.02, fade=230) + ribbon('year', d, 9, 12) + beat + ticks + nums, f'<linearGradient id="wk" gradientUnits="userSpaceOnUse" x1="0" y1="165" x2="0" y2="{base}"><stop stop-color="#fff"/><stop offset=".5" stop-color="{GLOW}"/><stop offset="1" stop-color="#3f7dff" stop-opacity=".55"/></linearGradient>')
def hello():
    d = f'M{X} 0C{X} 50 930 90 930 170C930 285 60 300 50 178C42 70 800 62 890 150'
    save('hello', "Let's build yours. Contact me at munnikhan.com.np/contact", '<ellipse cx="490" cy="175" rx="500" ry="165" fill="url(#pool)"/>' + ribbon('hello', d, 20, 12) + T(490, 192, "Let's build yours", 56, INK, 'T', 'text-anchor="middle" letter-spacing="-1"') + T(490, 350, 'munnikhan.com.np/contact', 26, GLOW, 'B', 'text-anchor="middle"'), '<radialGradient id="pool"><stop stop-color="#5a4fe0" stop-opacity=".5"/><stop offset="1" stop-color="#5a2fa0" stop-opacity="0"/></radialGradient>')
hero(); path(); heading('h1', 'Client sites'); heading('h2', 'My own projects'); tools(); year(); hello()
for r in ROWS: row(*r)

# ---------------- README ----------------
# Each file name carries a code made from its content. GitHub keeps old pictures for minutes; a new name shows at once.
FILE = {}
for n, _ in PLAN:
    raw = (OUT / f'{n}.svg').read_bytes(); FILE[n] = f'{n}-{hashlib.sha1(raw).hexdigest()[:8]}.svg'; (OUT / f'{n}.svg').rename(OUT / FILE[n])
# GitHub can also show an older README for a while, so the last few versions of each picture must stay.
KEEP = HERE / 'versions.json'; old = json.loads(KEEP.read_text()) if KEEP.exists() else {}
old |= {n: [FILE[n], *[f for f in old.get(n, []) if f != FILE[n]]][:5] for n in FILE}; KEEP.write_text(json.dumps(old, indent=1))
for f in OUT.glob('*.svg'):
    if not any(f.name in v for v in old.values()): f.unlink()
SITE = 'https://munnikhan.com.np'
LINK = {r[0]: 'https://' + r[4] for r in ROWS} | dict(hero=SITE, path=SITE + '/about', h1=SITE + '/work', h2=SITE + '/work', tools=SITE + '/skills', year=f'https://github.com/{USER}?tab=repositories', hello=SITE + '/contact')
alt = lambda n: re.search(r'aria-label="([^"]*)"', (OUT / FILE[n]).read_text()).group(1)
(OUT.parent / 'README.md').write_text('<!-- Made by tools/build.py: edit the words there, not here. No spaces between the pictures, so the line stays joined. -->\n<p align="center">'
    + ''.join(f'<a href="{LINK[n]}"><img src="line/{FILE[n]}" width="100%" align="top" alt="{alt(n)}"></a>' for n, _ in PLAN) + '</p>\n')
print('drawn', sum(f.stat().st_size for f in OUT.glob('*.svg')) // 1024, 'KB')
