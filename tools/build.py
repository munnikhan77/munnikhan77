"""Draws the profile: a glowing staircase that starts at the hologram's neck and winds down through every section, in front of a nebula.
Run: python3 tools/build.py          (redraw)
     python3 tools/build.py --fetch  (also get fresh public GitHub numbers; the weekly workflow does this)
Every section is a panel 1000 wide with 90 of open space on each side. Stairs and stars are placed on the whole page, so they run on from picture to picture, so the pictures join up."""
import base64, hashlib, html, json, math, random, re, sys, urllib.request
from pathlib import Path
HERE = Path(__file__).parent; A = HERE / 'assets'; OUT = HERE.parent / 'line'; OUT.mkdir(exist_ok=True)
USER, DATA, X = 'munnikhan77', HERE / 'data.json', 860; HX, SIDE, W = 668, 90, 38   # hologram centre, space beside the panel, half width of the stairs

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
FACE = {'H': 'bold.woff2', 'B': 'text.woff2', 'N': 'deva.woff2'}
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
HALO = f'<radialGradient id="halo"><stop stop-color="#3f8dff" stop-opacity=".2"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></radialGradient>'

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

STARS = [   # constellations: points on the whole page, and which points are joined
    ([(-113, 560), (-98, 616), (-56, 652), (-80, 694), (-114, 638), (-150, 632)], '01 12 23 34 41 45'),
    ([(1088, 1780), (1094, 1852), (1126, 1894), (1156, 1902), (1138, 1990), (1094, 1962), (1054, 1846)], '01 12 23 34 25 62'),
    ([(-122, 2700), (-166, 2734), (-156, 2792), (-98, 2800), (-66, 2712), (-96, 2814), (-130, 2848), (-138, 2878), (-108, 2890), (-84, 2924), (-60, 2896)], '01 12 23 30 04 35 56 67 78 89 9A A5'),
    ([(1110, 4180), (1176, 4224), (1150, 4300), (1090, 4326), (1190, 4378)], '01 12 23 24')]
FLIGHTS = [   # one curved flight of stairs each: path, start width, end width, faded at the start, faded at the end
    ('M606 690C625 772 700 742 780 768C880 800 935 850 930 930C925 1050 800 1080 716 1150', .12, .6, 1, 0), ('M716 1622C880 1630 945 1700 925 1765C912 1808 860 1836 792 1850', .5, .55, 0, 1),
    *((f'M792 {a}C925 {a+22} 945 {a+70} 942 {(a+b)/2}C940 {b-70} 905 {b-18} 792 {b}', .5, .55, 1, 1) for a, b in ((1846, 2078), (2074, 2306), (2302, 2590), (2586, 2886), (2882, 3116), (3112, 3346), (3342, 3580))),
    ('M792 3576C872 3582 900 3630 884 3700', .5, .9, 1, 0), ('M880 4100V4170C880 4240 790 4276 658.2 4289.7', .9, .05, 0, 0)]
def sky(name):
    """Night sky, constellations and the curved stairs. The colours come from tools/nebula.mjs."""
    names = [n for n, _ in PLAN]; y0 = sum(v for _, v in PLAN[:names.index(name)]); h = dict(PLAN)[name]; r = random.Random('sky' + name)
    b = f'<image href="data:image/webp;base64,{b64(f"nebula/{name}.webp")}" x="{-SIDE}" y="0" width="{1000+2*SIDE}" height="{h}" preserveAspectRatio="none"/>'
    for i in range(h // 7):
        x = r.uniform(-SIDE, 1000 + SIDE); out = x < 0 or x > 1000; b += f'<circle cx="{x:.0f}" cy="{r.uniform(3, h-3):.0f}" r="{r.uniform(.7, 2 if out else 1.2):.1f}" fill="{r.choice(("#fff", "#cfe0ff", "#e3cfff"))}" opacity="{r.uniform(.3, .95) if out else r.uniform(.1, .32):.2f}"' + (f' class="b" style="animation-delay:-{r.uniform(0, 4):.1f}s"/>' if out and i % 4 == 0 else '/>')
    spark = lambda x, y, k, d: f'<g transform="translate({x:.0f} {y:.0f}) scale({k:.2f})"><circle r="9" fill="#bcd4ff" opacity=".2"/><path class="b" style="animation-delay:-{d:.1f}s" d="M0 -12L1.500 -1.500L12 0L1.500 1.500L0 12L-1.500 1.500L-12 0L-1.500 -1.500Z" fill="#fff"/></g>'
    for k in range(h // 260): b += spark(r.choice((r.uniform(-78, 8), r.uniform(996, 1078))), r.uniform(20, h-20), r.uniform(.5, 1), k)
    for P, J in STARS:
        my = sum(y for _, y in P) / len(P); P = [(-76 + (x + 166)*.64 if x < 0 else 1006 + (x - 1054)*.48, my + (y - my)*.72 - y0) for x, y in P]   # small enough for the open side
        if max(y for _, y in P) < -15 or min(y for _, y in P) > h + 15: continue
        b += f'<path d="{"".join(line([P[int(j[0], 16)], P[int(j[1], 16)]]) for j in J.split())}" fill="none" stroke="#bcd0ff" stroke-width="1.6" stroke-opacity=".6"/>' + ''.join(spark(x, y, .7, m*.6) for m, (x, y) in enumerate(P))
    return b + ''.join(flight(m, *f, y0, h) for m, f in enumerate(FLIGHTS))
def flight(id_, d, a, z, fa, fz, y0, h):
    C, L = sample(d, 16.5); C = [(x, y - y0) for x, y in C]; n = len(C); lo, hi = min(y for _, y in C), max(y for _, y in C)
    if hi < -10 or lo > h + 40: return ''
    s_ = lambda t: (lambda t: t*t*(3-2*t))(max(0, min(1, t))); E = []
    for m, (x, y) in enumerate(C):
        p, q = C[max(0, m-1)], C[min(n-1, m+1)]; g = math.dist(p, q) or 1; w = L*m/(n-1); k = (a + (1-a)*s_(w/150)) * (z + (1-z)*s_((L-w)/150))
        nx, ny = -(q[1]-p[1])/g*.88 - .12, (q[0]-p[0])/g*.62; E.append(((x + nx*W*k, y + ny*W*k), (x - nx*W*k, y - ny*W*k), k, (.1 + .9*s_(w/120) if fa else 1) * (.1 + .9*s_((L-w)/120) if fz else 1)))
    mix = lambda u, v, t: (u[0] + (v[0]-u[0])*t, u[1] + (v[1]-u[1])*t); up = lambda v, k: (v[0], v[1] - k); dn = lambda v, k: (v[0], v[1] + k); b = ''
    edge = lambda i, dy=0: line([up(e[i], dy*e[2]) for e in E]); st = f'url(#fl{id_})'
    b += f'<path d="{edge(1)}L{" ".join(f"{x:.1f} {y-34*k:.1f}" for (_, (x, y), k, _) in reversed(E))}Z" fill="{st}" fill-opacity=".1"/>'                      # glass side
    for m, ((l, r_, k, o), (l2, r2, _, _)) in enumerate(zip(E, E[1:])):
        f, g = mix(l, l2, .66), mix(r_, r2, .66); t = 7*k
        b += f'<g opacity="{o:.2f}"><path d="{line([l, r_, g, f])}Z" fill="url(#tread)"/><path d="{line([f, g, dn(g, t), dn(f, t)])}Z" fill="#6f7fc4" fill-opacity=".55"/><path d="{line([f, g])}" stroke="#eef3ff" stroke-width="1.7" stroke-opacity=".9"/>' + (f'<path d="{line([r_, up(r_, 34*k)])}" stroke="#cdd8ff" stroke-width="1.1" stroke-opacity=".55"/>' if m % 5 == 2 else '') + '</g>'
        if m % 2 == 0: b += f'<path d="{line([l, r_, g, f])}Z" fill="#fff" opacity="0"><animate attributeName="opacity" values="0;{.6*o:.2f};0;0" keyTimes="0;.05;.2;1" dur="6s" begin="{m/n*1.6 + id_*.5 - 6:.2f}s" repeatCount="indefinite"/></path>'
    for i, dy, w_, o in ((1, 0, 10, .14), (0, 0, 2, .9), (1, 0, 2.6, 1), (1, 34, 2, .8)): b += f'<path d="{edge(i, dy)}" fill="none" stroke="{st}" stroke-width="{w_}" stroke-opacity="{o}"/>'
    A_, Z_ = (.05 if fa else 1), (.05 if fz else 1)
    return f'<linearGradient id="fl{id_}" gradientUnits="userSpaceOnUse" x1="0" y1="{lo:.0f}" x2="0" y2="{hi:.0f}"><stop stop-color="#cfe2ff" stop-opacity="{A_}"/><stop offset=".22" stop-color="#d9e6ff"/><stop offset=".6" stop-color="#d3c2ff"/><stop offset=".84" stop-color="#b9a4ff"/><stop offset="1" stop-color="#b9a4ff" stop-opacity="{Z_}"/></linearGradient><g>{b}</g>'
TREAD = '<linearGradient id="tread" gradientUnits="userSpaceOnUse" x1="780" y1="0" x2="985" y2="0"><stop stop-color="#8fb4ff" stop-opacity=".5"/><stop offset="1" stop-color="#c7b4ff" stop-opacity=".62"/></linearGradient>'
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
    def ring(rx, ry, a, c, t, half):
        arc = lambda k: f'M{500-rx*k:.0f} 385A{rx*k:.0f} {ry*k:.0f} 0 0 {half} {500+rx*k:.0f} 385'; o = .6 if half else 1
        return f'<g transform="rotate({a} 500 385)" fill="none" stroke="{c}"><path d="{arc(.95)}" stroke-width="42" stroke-opacity="{.10*o:.2f}"/><path d="{arc(.97)}" stroke-width="16" stroke-opacity="{.2*o:.2f}"/>' + ''.join(f'<path d="{arc(k)}" stroke-width="{w}" stroke-opacity="{v*o:.2f}"/>' for k, w, v in ((1.04, 1, .5), (1, 3, .95), (.965, 1.4, .7), (.93, 2, .8), (.88, 1, .45))) + f'<path d="{arc(1)}" stroke="#fff" stroke-width="5" stroke-linecap="round" pathLength="100" stroke-dasharray="11 210"><animate attributeName="stroke-dashoffset" values="{"118;-100" if half else "11;-211"}" dur="{t}s" repeatCount="indefinite"/></path></g>'
    R3 = ((425, 118, -19, '#a58bff', 9), (400, 92, 21, '#86aaff', 12)); back, front = (''.join(ring(*q, h_) for q in R3) for h_ in (1, 0))
    img = '<ellipse cx="500" cy="380" rx="480" ry="400" fill="url(#aura)"/>' + back + img + f'<g mask="url(#rm)">{front}</g>'
    save('hero', 'Munni Khan, web developer', img + eyes 
         + T(60, 822, 'मुन्\u200dनी खान', 34, SOFT, 'N') + T(54, 932, 'Munni Khan', 112, 'url(#nm)', 'H', 'letter-spacing="-2"') + T(60, 988, 'Web developer. I build websites that', 30, SOFT) + T(60, 1026, 'clients can edit themselves.', 30, SOFT),
         f'<clipPath id="c"><rect x="{fx+4}" y="{fy+4}" width="626" height="{618*k-8:.0f}"/></clipPath><linearGradient id="g" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#000"/><stop offset=".12" stop-color="#fff"/><stop offset=".74" stop-color="#fff"/><stop offset=".97" stop-color="#000"/></linearGradient><linearGradient id="gs"><stop offset=".01" stop-color="#000"/><stop offset=".17" stop-color="#000" stop-opacity="0"/><stop offset=".86" stop-color="#000" stop-opacity="0"/><stop offset=".985" stop-color="#000"/></linearGradient>'
         f'<mask id="m"><rect x="{fx}" y="{fy}" width="640" height="{618*k:.0f}" fill="url(#g)"/><rect x="{fx}" y="{fy}" width="640" height="{618*k:.0f}" fill="url(#gs)"/></mask><radialGradient id="e"><stop stop-color="#fff" stop-opacity=".9"/><stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>'
         '<linearGradient id="nm" x1="0" y1="0" x2="0" y2="1"><stop offset=".25" stop-color="#fff"/><stop offset="1" stop-color="#b5d3ff"/></linearGradient><linearGradient id="tint" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#a9c8ff"/><stop offset=".5" stop-color="#9fdcff"/><stop offset="1" stop-color="#b9a6ff"/></linearGradient><radialGradient id="aura"><stop stop-color="#3f6fe0" stop-opacity=".2"/><stop offset=".55" stop-color="#7a3fc4" stop-opacity=".16"/><stop offset="1" stop-color="#7a3fc4" stop-opacity="0"/></radialGradient>'
         '<radialGradient id="rg"><stop offset=".8" stop-color="#000"/><stop offset="1" stop-color="#fff"/></radialGradient><mask id="rm"><rect x="-90" width="1180" height="1060" fill="#fff"/><ellipse cx="490" cy="400" rx="290" ry="380" fill="url(#rg)"/></mask>')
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
        b += f'<rect x="44" y="{y-40}" width="320" height="124" rx="14" fill="url(#card)" stroke="#8494c4" stroke-opacity=".7" stroke-width="1.5"/><path d="M250 {y-40}h84l-10 9h-64z" fill="{GLOW}" fill-opacity=".55"/>'
        b += T(64, y, t, 25, INK, 'H') + T(64, y+34, l1, 23, SOFT) + T(64, y+63, l2, 23, SOFT)
    save('path', 'The way up: ' + ', '.join(f'{a} ({b_} {c})' for a, b_, c in JOBS), f'<ellipse cx="{cx}" cy="340" rx="290" ry="300" fill="url(#hz)"/>' + b + T(58, 82, 'The way up', 34, '#d6e4ff', 'H'),
         '<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#323b5c" stop-opacity=".92"/><stop offset="1" stop-color="#171d35" stop-opacity=".92"/></linearGradient>' f'<radialGradient id="hz"><stop stop-color="#3f8dff" stop-opacity=".22"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></radialGradient><radialGradient id="core"><stop stop-color="{GLOW}" stop-opacity=".6"/><stop offset="1" stop-color="{GLOW}" stop-opacity="0"/></radialGradient>'
         f'<linearGradient id="sl" gradientUnits="userSpaceOnUse" x1="0" y1="90" x2="0" y2="620"><stop stop-color="#fff"/><stop offset=".45" stop-color="{GLOW}"/><stop offset="1" stop-color="#4f8dff"/></linearGradient><linearGradient id="st" gradientUnits="userSpaceOnUse" x1="{cx-170}" y1="0" x2="{cx+170}" y2="0"><stop stop-color="#1d4fd0"/><stop offset=".5" stop-color="{GLOW}"/><stop offset="1" stop-color="#1d4fd0"/></linearGradient>')
def heading(name, t): save(name, t, T(60, 80, t, 34, '#d6e4ff', 'H'))
def row(n, t, l1, l2, url, art):
    y, a, c = 186, 96, 27   # the platform under the hologram
    top = f'M{HX-a} {y}L{HX} {y-c}L{HX+a} {y}L{HX} {y+c}Z'
    plate = f'<ellipse cx="{HX}" cy="118" rx="135" ry="112" fill="url(#halo)"/><path d="M{HX-a} {y}L{HX} {y+c}L{HX+a} {y}v11L{HX} {y+c+11}L{HX-a} {y+11}Z" fill="#1a2c4e" stroke="#7fb4e8" stroke-width="1.3"/><path d="{top}" fill="url(#plate)" stroke="#cfe0ff" stroke-width="1.8"/><path d="M{HX-a*.66:.0f} {y}L{HX} {y-c*.66:.0f}L{HX+a*.66:.0f} {y}L{HX} {y+c*.66:.0f}Z" fill="none" stroke="#fff" stroke-width="1.4" class="b"/><path d="M{HX-62} {y}L{HX-92} 40H{HX+92}L{HX+62} {y}Z" fill="url(#beam)"/>'
    save(n, f'{t}. {l1} {l2} {url}', plate + f'<g transform="translate({HX} 96) scale(.86) translate({-HX} -115)">{ART[art]()}</g>'
         + T(60, 72, t, 32, INK, 'H') + T(60, 113, l1, 26, SOFT) + T(60, 146, l2, 26, SOFT) + T(60, 184, url, 23, '#8fb8ff'),
         HALO + '<linearGradient id="mn"><stop stop-color="#fff"/><stop offset="1" stop-color="#8f9bff"/></linearGradient><linearGradient id="plate" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#6fb4f0" stop-opacity=".5"/><stop offset="1" stop-color="#3a4f8c" stop-opacity=".5"/></linearGradient><linearGradient id="beam" x1="0" y1="1" x2="0" y2="0"><stop stop-color="#9fd4ff" stop-opacity=".22"/><stop offset="1" stop-color="#9fc0ff" stop-opacity="0"/></linearGradient>')
def icon(n, x, y, z):
    if n == 'audio': return ''.join(f'<path d="M{x+3+i*6.4:.1f} {y+z/2-h}V{y+z/2+h}" stroke="#fff" stroke-width="3.4" stroke-linecap="round"/>' for i, h in enumerate((5, 12, 17, 9, 14, 5)))
    if n == 'seo': return f'<circle cx="{x+15}" cy="{y+15}" r="11" fill="none" stroke="#fff" stroke-width="4"/><path d="M{x+23.5} {y+23.5}L{x+33} {y+33}" stroke="#fff" stroke-width="5" stroke-linecap="round"/>'
    return f'<path transform="translate({x:.1f} {y:.1f}) scale({z/24:.3f})" fill="#fff" d="{re.search(" d=.([^>]+?)[^0-9a-zA-Z.]/?>", (A / f"{n}.svg").read_text()).group(1)}"/>'
def tools():
    x0, y0, w, h = 50, 122, 900, 424; r = random.Random(2); order = list(range(15)); r.shuffle(order); D_ = 15 * .55; k = 0
    b = f'<rect x="{x0-14}" y="{y0-10}" width="{w+28}" height="{h+34}" rx="40" fill="url(#under)"/><rect x="{x0}" y="{y0+7}" width="{w}" height="{h}" rx="30" fill="#1a2036" stroke="#4d5a82" stroke-width="1.5"/><rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="30" fill="#1c2238" stroke="url(#kb)" stroke-width="2"/>'
    for j, row_ in enumerate(TOOLS):
        ind = (0, 26, 52, 12)[j]; tail_ = (30, 4, 0, 18)[j]; x, y = x0 + 24 + ind, y0 + 22 + j*97; gap = 12; size = [len(l) + 7 for _, l in row_]; free = w - 48 - ind - tail_ - gap*(len(row_)-1)
        for (n, l), q in zip(row_, size):
            kw = free * q / sum(size); a = order[k] / 15; f1, f2, f3 = a + .004, a + .022, a + .062; k += 1
            press = f'<animateTransform attributeName="transform" type="translate" values="0 0;0 0;0 5;0 0;0 0" keyTimes="0;{f1:.4f};{f2:.4f};{f3:.4f};1" dur="{D_:.2f}s" repeatCount="indefinite"/>'
            lit = lambda lo, hi: f'<animate attributeName="opacity" values="{lo};{lo};{hi};{lo};{lo}" keyTimes="0;{f1:.4f};{f2:.4f};{min(.999, f3+.03):.4f};1" dur="{D_:.2f}s" repeatCount="indefinite"/>'
            box = lambda dy, more: f'<rect x="{x:.1f}" y="{y+dy}" width="{kw:.1f}" height="74" rx="11" {more}/>'
            b += box(6, 'fill="#10152a" stroke="#4d5a82" stroke-opacity=".7" stroke-width="1.3"') + f'<g>{press}' + box(0, 'fill="url(#key)" stroke="url(#ke)" stroke-width="1.8"') + f'<g opacity="0">{lit(0, 1)}' + box(0, 'fill="url(#lit)" stroke="#fff" stroke-width="2.5"') + '</g>'
            tw = 25 * sum(.66 if c.isupper() else .27 if c in 'il.j ' else .38 if c in 'rt' else .54 for c in l); ix = x + (kw - 36 - 13 - tw)/2; b += icon(n, ix, y+19, 36) + T(round(ix + 49, 1), y+46, l, 25, INK, 'B') + '</g>'; x += kw + gap
    
    save('tools', 'What I work with: ' + ', '.join(l for q in TOOLS for _, l in q), T(58, 82, 'What I work with', 34, '#d6e4ff', 'H') + b,
         f'<radialGradient id="under"><stop offset=".6" stop-color="#5a5fe0" stop-opacity=".22"/><stop offset="1" stop-color="#2f6bff" stop-opacity="0"/></radialGradient><linearGradient id="kb" x1="1" y1="0" x2="0" y2="1"><stop stop-color="#a9b8e0"/><stop offset=".4" stop-color="#6a7aa8"/><stop offset="1" stop-color="#4d5a82"/></linearGradient>'
         f'<linearGradient id="key" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#303852"/><stop offset="1" stop-color="#232a42"/></linearGradient><linearGradient id="lit" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#3f7dff"/><stop offset="1" stop-color="#8a4fe0"/></linearGradient><linearGradient id="ke" x1="0" y1="0" x2="0" y2="1"><stop stop-color="#6a7aa8"/><stop offset="1" stop-color="#4d5a82"/></linearGradient>')
def year():
    days = D['days']; n = len(days); base = 330; w = 880 / n
    weeks = [sum(c for _, c in days[i:i+7]) for i in range(0, n, 7)]; top = max(weeks); v = 880 / len(weeks)
    d = f'M790 88C560 150 25 110 25 270C25 310 35 {base} 60 {base}H940C990 {base} 985 380 975 420C960 480 {X} 460 {X} 520'
    beat = ''
    for i, c in enumerate(weeks):   # each week is a beam of light standing on the ribbon
        if c: x, h = 60 + (i+.5)*v, 12 + 150*c/top; beat += f'<rect x="{x-5:.1f}" y="{base-h:.1f}" width="10" height="{h:.1f}" fill="url(#wk)" opacity=".5"/>' + ''.join(f'<path d="M{x+o:.1f} {base}V{base-h*k:.1f}" stroke="url(#wk)" stroke-width="1.5"/>' for o, k in ((-4, .78), (-1.4, .95), (1.4, 1), (4, .85))) + f'<circle cx="{x:.1f}" cy="{base-h:.1f}" r="3.2" fill="#fff" class="b" style="animation-delay:-{i%7*.5}s"/>'
    M = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
    ticks = ''.join(T(round(60+i*w), 372, M[int(dt[5:7])-1], 20, DIM) for i, (dt, _) in enumerate(days) if dt[8:] == '01' and i < n - 12)
    nums = ''.join(T(x, 440, str(v), 38, INK, 'H') + T(x, 476, l, 22, SOFT) for x, v, l in ((60, sum(c for _, c in days), 'contributions, last year'), (400, D['repos'], 'public repos'), (640, 2024, 'joined GitHub')))
    save('year', f"{sum(c for _, c in days)} contributions in the last year, {D['repos']} public repos, on GitHub since 2024", T(58, 74, 'A year of commits', 34, '#d6e4ff', 'H') + ribbon('year', d, 9, 12) + beat + ticks + nums, f'<linearGradient id="wk" gradientUnits="userSpaceOnUse" x1="0" y1="165" x2="0" y2="{base}"><stop stop-color="#fff"/><stop offset=".5" stop-color="{GLOW}"/><stop offset="1" stop-color="#3f7dff" stop-opacity=".55"/></linearGradient>')
def hello():
    e = lambda k, w, c, o, more='': f'<ellipse cx="490" cy="180" rx="{430*k:.0f}" ry="{112*k:.0f}" fill="none" stroke="{c}" stroke-width="{w}" stroke-opacity="{o}" {more}/>'
    ring = e(1, 60, '#6a5cff', .09) + e(1, 30, '#5f8cff', .16) + e(1, 13, '#7fb4ff', .35) + e(1, 4.5, '#e6f2ff', 1) + e(.95, 1.6, GLOW, .8) + e(1.05, 1.6, '#b9a4ff', .75) + e(1.09, 1, '#b9a4ff', .4) + e(.91, 1, GLOW, .4)
    ring += e(1, 8, '#fff', .95, 'stroke-linecap="round" pathLength="100" stroke-dasharray="7 43"').replace('/>', '><animate attributeName="stroke-dashoffset" values="0;-100" dur="9s" repeatCount="indefinite"/></ellipse>')
    save('hello', "Let's build yours. Contact me at munnikhan.com.np/contact", '<ellipse cx="490" cy="180" rx="500" ry="180" fill="url(#pool)"/>' + ribbon('hello', f'M{X} 0C{X} 50 925 80 905 150', 8, 9) + ring + T(490, 199, "Let's build yours", 60, 'url(#nm)', 'H', 'text-anchor="middle" letter-spacing="-1"') + T(490, 356, 'munnikhan.com.np/contact', 27, '#8fb8ff', 'B', 'text-anchor="middle"'),
         '<radialGradient id="pool"><stop stop-color="#4a4fd0" stop-opacity=".4"/><stop offset="1" stop-color="#5a2fa0" stop-opacity="0"/></radialGradient><linearGradient id="nm" x1="0" y1="0" x2="0" y2="1"><stop offset=".25" stop-color="#fff"/><stop offset="1" stop-color="#c3dbff"/></linearGradient>')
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
