import base64, io, random, textwrap
from PIL import Image, ImageDraw
from xml.sax.saxutils import escape as esc

SRC = 'reference.png'  # put your reference image next to build.py
im = Image.open(SRC).convert('RGB')
OUT = 'assets/'
PARTS = 'src/parts/'
FINAL = {'profile.svg','t-stats.svg','t-activity.svg','connect.svg','stats.svg'}
os_ = __import__('os'); os_.makedirs(OUT, exist_ok=True); os_.makedirs(PARTS, exist_ok=True)

def b64(img, fmt='PNG', **kw):
    b = io.BytesIO(); img.save(b, fmt, **kw)
    return 'data:image/%s;base64,%s' % (fmt.lower().replace('jpeg','jpeg'), base64.b64encode(b.getvalue()).decode())

FONT = "font-family:'Segoe UI',-apple-system,BlinkMacSystemFont,'Helvetica Neue',Arial,sans-serif"
HAND = "font-family:'Brush Script MT','Segoe Script','Snell Roundhand',cursive;font-style:italic"

def wrap(text, width, size, k=0.53):
    return textwrap.wrap(text, max(10, int(width/(size*k))))

def head(w, h, extra=''):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">
<defs>
<linearGradient id="card" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#120a25"/><stop offset="1" stop-color="#0c0719"/></linearGradient>
<linearGradient id="acc" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#8b5cf6"/><stop offset="1" stop-color="#e879f9"/></linearGradient>
<linearGradient id="txt" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#f3e8ff"/><stop offset="1" stop-color="#d8b4fe"/></linearGradient>
<linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#c084fc"/><stop offset=".5" stop-color="#e879f9"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>
<radialGradient id="glow"><stop offset="0" stop-color="#a855f7" stop-opacity=".35"/><stop offset="1" stop-color="#a855f7" stop-opacity="0"/></radialGradient>
{extra}
</defs>
<style>text{{{FONT}}} .t{{fill:#f5ebff;font-weight:700}} .b{{fill:#e9d5ff}} .m{{fill:#b9a0e8}}</style>
'''

def card(w, h, rx=18):
    return f'<rect x=".75" y=".75" width="{w-1.5}" height="{h-1.5}" rx="{rx}" fill="url(#card)" stroke="#4c2a85" stroke-opacity=".85" stroke-width="1.5"/>'

# ---------- icons (all drawn, no emoji / no external fonts) ----------
def ibox(x, y, inner, s=30):
    return (f'<g transform="translate({x},{y})"><rect width="{s}" height="{s}" rx="9" fill="#2a1250" stroke="#8b5cf6" stroke-opacity=".7"/>'
            f'<g transform="translate({s/2},{s/2})" fill="none" stroke="url(#acc)" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{inner}</g></g>')
IC = {
 'user':  '<circle cy="-3" r="4"/><path d="M-7 8c0-5 4-6 7-6s7 1 7 6"/>',
 'code':  '<path d="M-4 -5l-5 5 5 5M4 -5l5 5-5 5M1.5 -7l-3 14"/>',
 'brief': '<rect x="-8" y="-4" width="16" height="11" rx="2"/><path d="M-3 -4v-3h6v3M-8 1h16"/>',
 'layers':'<path d="M0 -8l8 4-8 4-8-4z"/><path d="M-8 0l8 4 8-4M-8 4l8 4 8-4"/>',
 'ai':    '<rect x="-7" y="-5" width="14" height="11" rx="3"/><path d="M0 -5v-4M-3 0h.1M3 0h.1M-3 3h6"/>',
 'path':  '<path d="M-8 6l5-6 4 3 7-9"/><path d="M3 -6h5v5"/>',
 'bars':  '<path d="M-7 8v-7M-2 8v-13M3 8v-9M8 8v-15"/>',
 'chart': '<path d="M-8 -8v16h16"/><path d="M-5 4l4-5 3 3 6-7"/>',
 'plane': '<path d="M8 -8l-16 7 6 3 2 6zM8 -8l-12 10"/>',
 'rocket':'<path d="M8 -8c-6 0-11 5-12 10l4 4c5-1 10-6 8-14z"/><circle cx="2" cy="-2" r="1.6"/><path d="M-6 6l-3 3"/>',
}
def title(x, y, icon, text, size=18):
    return ibox(x, y, IC[icon]) + f'<text x="{x+42}" y="{y+21}" class="t" style="font-size:{size}px">{esc(text)}</text>'

def save(name, s):
    open((OUT if name in FINAL else PARTS)+name, 'w', encoding='utf-8').write(s)

# ================= HEADER =================
W, H = 1200, 260
random.seed(7)
stars = ''.join(f'<circle cx="{random.randint(0,W)}" cy="{random.randint(0,H-50)}" r="{random.choice([.6,.8,1.1,1.4])}" fill="#e9d5ff" opacity="{random.choice([.25,.4,.6,.8])}"/>' for _ in range(90))
SC = 1.3
art = im.crop((0, 0, 500, 200)).convert('RGBA')
_a = Image.new('L', art.size, 255)
_d = ImageDraw.Draw(_a)
for x in range(art.size[0]):
    t = (x/art.size[0] - .70)/.30
    _d.line([(x,0),(x,art.size[1])], fill=int(255*max(0,min(1,1-t))**1.2))
art.putalpha(_a)
art_w = 500*SC; art_h = 200*SC
s = head(W, H, f"""
<linearGradient id="hbg" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0b0716"/><stop offset=".55" stop-color="#150a2b"/><stop offset="1" stop-color="#2a1050"/></linearGradient>
<linearGradient id="fadeX" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset=".72" stop-color="#fff"/><stop offset="1" stop-color="#000"/></linearGradient>
<mask id="fm"><rect width="{art_w}" height="{art_h}" fill="url(#fadeX)"/></mask>
<linearGradient id="moon" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#d8b4fe"/><stop offset="1" stop-color="#7c3aed"/></linearGradient>
<linearGradient id="nm" x1="0" x2="1"><stop offset="0" stop-color="#fff"/><stop offset=".6" stop-color="#e9d5ff"/><stop offset="1" stop-color="#e879f9"/></linearGradient>
""")
s += f'<rect width="{W}" height="{H}" rx="22" fill="url(#hbg)"/>{stars}'
s += '<path d="M760 240 L880 195 L940 215 L1030 160 L1110 205 L1200 180 V260 H760Z" fill="#3b1a6b" opacity=".35"/><path d="M860 245 L980 205 L1080 230 L1200 195 V260 H860Z" fill="#241046" opacity=".6"/>'
s += '<circle cx="1140" cy="42" r="80" fill="url(#glow)"/><circle cx="1140" cy="42" r="24" fill="url(#moon)" opacity=".9"/><circle cx="1132" cy="35" r="4" fill="#a78bfa" opacity=".5"/>'
s += f'<image x="0" y="0" width="{art_w}" height="{art_h}" xlink:href="{b64(art)}"/>'
X = 664
s += f'<text x="{X}" y="52" class="b" style="font-size:22px;font-style:italic;letter-spacing:.5px">Hi, I&#8217;m</text>'
s += f'<text x="{X-2}" y="98" style="font-size:36px;font-weight:800;letter-spacing:-.3px" fill="url(#nm)">Kavya Sree Gavirineni</text>'
s += f'<text x="1108" y="96" style="{HAND};font-size:30px" fill="#e879f9">(Iraa)</text>'
s += f'<rect x="{X}" y="114" width="262" height="40" rx="20" fill="#2a1250" stroke="url(#ring)" stroke-width="2"/><text x="{X+131}" y="141" text-anchor="middle" class="t" style="font-size:20px;font-weight:600">Full Stack Developer</text>'
s += f'<text x="{X}" y="190" class="b" style="font-size:15px;letter-spacing:.3px">Software Engineer</text><text x="{X+142}" y="190" class="m" style="font-size:15px">|</text><text x="{X+160}" y="190" class="b" style="font-size:15px;letter-spacing:.3px">AI Explorer</text><text x="{X+258}" y="190" class="m" style="font-size:15px">|</text><text x="{X+276}" y="190" class="b" style="font-size:15px;letter-spacing:.3px">Problem Solver</text>'
s += f'<text x="{X}" y="228" class="m" style="font-size:15px;font-style:italic">Building scalable web applications and exploring intelligent systems.</text>'
s += '<rect x=".75" y=".75" width="1198.5" height="258.5" rx="22" fill="none" stroke="#6d3fc0" stroke-opacity=".7" stroke-width="1.5"/></svg>'
save('header.svg', s)

# ================= SIDEBAR =================
av = im.crop((70, 233, 214, 377)).resize((288, 288), Image.LANCZOS)
SW, SH = 300, 1102
s = head(SW, SH, f'<clipPath id="av"><circle cx="150" cy="96" r="64"/></clipPath>')
s += card(SW, SH)
s += '<circle cx="150" cy="96" r="92" fill="url(#glow)"/><circle cx="150" cy="96" r="72" fill="none" stroke="url(#ring)" stroke-width="3.5"/>'
s += f'<image x="86" y="32" width="128" height="128" clip-path="url(#av)" xlink:href="{b64(av)}"/>'
s += '<text x="150" y="205" text-anchor="middle" class="t" style="font-size:19px">Kavya Sree Gavirineni</text><text x="150" y="228" text-anchor="middle" class="t" style="font-size:19px">(Iraa)</text>'
s += '<text x="150" y="256" text-anchor="middle" class="b" style="font-size:14px">Full Stack Developer</text>'
def cicon(kind, x, y):
    st = 'fill="none" stroke="#c084fc" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"'
    g = {
     'pin':  '<path d="M0 9c-5-5-6-8-6-11a6 6 0 0 1 12 0c0 3-1 6-6 11z"/><circle cy="-2" r="2"/>',
     'mail': '<rect x="-8" y="-6" width="16" height="12" rx="2"/><path d="M-8 -5l8 6 8-6"/>',
     'web':  '<circle r="8"/><ellipse rx="3.5" ry="8"/><path d="M-8 0h16"/>',
     'git':  '<circle cx="-4" cy="-5" r="2"/><circle cx="-4" cy="6" r="2"/><circle cx="5" cy="-1" r="2"/><path d="M-4 -3v7M-4 2c0-3 4-2 7-3"/>',
     'in':   '<rect x="-8" y="-8" width="16" height="16" rx="3"/><path d="M-4 -1v5M-4 -4.5v.1M0 4v-5M0 1c0-3 5-3 5 0v3"/>',
    }[kind]
    return f'<g transform="translate({x},{y})" {st}>{g}</g>'
rows = [('pin','Andhra Pradesh, India'),('mail','kavya4718@gmail.com'),('web','https://iraa.dev'),('git','github.com/kavya-sree-9'),('in','linkedin.com/in/kavya-sree-gavirineni')]
for i,(k,t) in enumerate(rows):
    y = 300 + i*36
    s += cicon(k, 38, y-4) + f'<text x="62" y="{y}" class="b" style="font-size:{11.5 if len(t)>30 else 13}px">{esc(t)}</text>'
s += '<path d="M28 462H272" stroke="#3b1d6e"/>'
s += ibox(24, 484, IC['user'], 28) + '<text x="62" y="504" class="t" style="font-size:17px">About Me</text>'
about = 'A Full Stack Developer passionate about building responsive, user-centric applications, working across frontend, backend and databases, and exploring the intersection of web technologies and AI.'
for i,l in enumerate(wrap(about, 250, 12.5)):
    s += f'<text x="26" y="{540+i*21}" class="b" style="font-size:12.5px">{esc(l)}</text>'
s += '<path d="M28 700H272" stroke="#3b1d6e"/>'
foc = [('code','Full-Stack Development'),('layers','API Design &amp; Integration'),('bars','UI / UX &amp; Responsive Design'),('brief','Database &amp; System Integration'),('ai','AI &amp; GenAI Exploration')]
for i,(ic,t) in enumerate(foc):
    y = 742 + i*42
    s += f'<g transform="translate(40,{y-5})" fill="none" stroke="#c084fc" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><g transform="scale(.85)">{IC[ic]}</g></g>'
    s += f'<text x="66" y="{y}" class="b" style="font-size:13px">{t}</text>'
q = 950
s += f'<rect x="22" y="{q}" width="256" height="120" rx="16" fill="#160b2e" stroke="#5b2fa6"/>'
s += f'<text x="40" y="{q+51}" style="font-size:54px;font-weight:800" fill="url(#acc)">&#8220;</text>'
s += f'<text x="92" y="{q+38}" class="b" style="font-size:17px;font-style:italic">Code, create, learn</text><text x="92" y="{q+61}" class="b" style="font-size:17px;font-style:italic">and keep building.&#8221;</text>'
s += f'<text x="256" y="{q+98}" text-anchor="end" class="b" style="font-size:16px;font-style:italic">&#8212; Iraa</text></svg>'
save('sidebar.svg', s)

# ================= ABOUT (right col, 700 wide) =================
RW = 700
s = head(RW, 186) + card(RW, 186) + title(24, 20, 'rocket', 'About Me')
txt = "I'm a Full Stack Developer interested in designing, developing and improving modern web applications. I enjoy working on frontend interfaces, backend services, API integration and relational databases, while also exploring Generative AI and Agentic AI to build smarter applications."
for i,l in enumerate(wrap(txt, 450, 13)):
    s += f'<text x="26" y="{76+i*22}" class="b" style="font-size:13px">{esc(l)}</text>'
s += '<g transform="translate(515,40)"><ellipse cx="80" cy="112" rx="88" ry="9" fill="#a855f7" opacity=".25"/><rect x="18" y="8" width="124" height="84" rx="8" fill="#1a0d38" stroke="#a855f7" stroke-width="2"/><rect x="26" y="16" width="108" height="68" rx="4" fill="#26114d"/><text x="80" y="60" text-anchor="middle" class="t" style="font-size:28px" fill="#e879f9">&lt;/&gt;</text><path d="M2 100h156l-10 10H12z" fill="#2e1560" stroke="#a855f7"/><rect x="146" y="86" width="26" height="8" rx="2" fill="#6d3fc0"/><rect x="150" y="76" width="22" height="8" rx="2" fill="#8b5cf6"/></g></svg>'
save('about.svg', s)

# ================= EXPERTISE =================
tiles = im.crop((298, 352, 1192, 426))
tw = 652; th = round(74*tw/894)
s = head(RW, 70+th+14) + card(RW, 70+th+14) + title(24, 20, 'brief' if False else 'code', 'Technical Expertise')
s += f'<image x="24" y="64" width="{tw}" height="{th}" xlink:href="{b64(tiles.resize((894*2//1, 78*2//1) if False else tiles.size, Image.LANCZOS))}"/></svg>'
save('expertise.svg', s)

# ================= PROJECT CARDS =================
thumbs = {
 'BOXAIO': im.crop((300,490,476,603)), 'FlippedLearn': im.crop((300,628,478,741)),
 'Flofii': im.crop((765,490,944,603)), 'Currency Converter': im.crop((765,628,944,741)),
}
def proj_card(fname, ttl, icon, items):
    PW, PH = 345, 492
    s = head(PW, PH) + card(PW, PH) + title(18, 16, icon, ttl, 16)
    for i,(name, pill, desc, tags) in enumerate(items):
        y0 = 66 + i*212
        s += f'<defs><clipPath id="c{i}"><rect x="18" y="{y0}" width="130" height="84" rx="9"/></clipPath></defs>'
        s += f'<rect x="17" y="{y0-1}" width="132" height="86" rx="10" fill="none" stroke="#6d3fc0"/>'
        s += f'<image x="18" y="{y0}" width="130" height="84" clip-path="url(#c{i})" preserveAspectRatio="xMidYMid slice" xlink:href="{b64(thumbs[name])}"/>'
        s += f'<text x="162" y="{y0+20}" class="t" style="font-size:16px">{esc(name)}</text>'
        pw = len(pill)*5.6+20
        for j,l in enumerate(wrap(pill, 160, 10.5, .5)[:2]):
            pass
        s += f'<rect x="162" y="{y0+32}" width="{min(pw,170)}" height="22" rx="11" fill="#2a1250" stroke="#8b5cf6"/><text x="{162+min(pw,170)/2}" y="{y0+47}" text-anchor="middle" class="b" style="font-size:10.5px">{esc(pill)}</text>'
        for j,l in enumerate(wrap(desc, 305, 12, .52)):
            s += f'<text x="20" y="{y0+112+j*18}" class="b" style="font-size:12px">{esc(l)}</text>'
        tx = 20
        for t in tags:
            w = len(t)*6.4+20
            s += f'<rect x="{tx}" y="{y0+166}" width="{w}" height="22" rx="11" fill="#1a0d38" stroke="#6d3fc0"/><text x="{tx+w/2}" y="{y0+181}" text-anchor="middle" class="b" style="font-size:11px">{esc(t)}</text>'
            tx += w+7
    s += '</svg>'
    save(fname, s)
proj_card('professional.svg', 'Professional Contributions', 'brief', [
 ('BOXAIO','Grocery & Order Management','Contributed to the development of a B2B grocery platform with a focus on frontend, APIs and dashboards.',['React','Node.js','API Integration']),
 ('FlippedLearn','Learning Management System','Contributed to the LMS platform, covering frontend, backend, database integration and core LMS modules.',['React','Node.js','SQL','LMS'])])
proj_card('independent.svg', 'Independent Projects', 'layers', [
 ('Flofii','Life Management App','A personal life-management application concept for organizing tasks, routines and everyday activities.',['React','Node.js']),
 ('Currency Converter','Java Application','A Java-based application for currency conversion with real-time exchange rates and a simple, intuitive interface.',['Java','Swing'])])

# ================= AI + JOURNEY =================
AW, JW, CH = 306, 386, 262
s = head(AW, CH) + card(AW, CH) + title(18, 16, 'ai', 'AI & GenAI Interests', 16)
s += '<g transform="translate(244,12)"><rect width="46" height="40" rx="8" fill="#1a0d38" stroke="#e879f9" stroke-width="1.6"/><text x="23" y="28" text-anchor="middle" class="t" style="font-size:19px" fill="#e879f9">AI</text></g>'
items = ['Generative AI & Agentic AI','LLMs, SLMs & Foundation Models','RAG (Retrieval Augmented Generation)','Prompt, Context & Harness Engineering','Embeddings, Transformers & Search','Feature Engineering & Data Processing']
for i,t in enumerate(items):
    y = 94+i*29
    s += f'<circle cx="26" cy="{y-4}" r="4" fill="url(#acc)"/><text x="40" y="{y}" class="b" style="font-size:12px">{esc(t)}</text>'
s += '</svg>'; save('ai.svg', s)

s = head(JW, CH) + card(JW, CH) + title(18, 16, 'path', 'Learning Journey', 16)
steps = [('Web Basics',['HTML','CSS \u00b7 JS'],'code'),('Frontend',['React','Bootstrap'],'react'),('Backend',['Node.js','Express'],'srv'),('.NET & C#',['Web APIs','OOP'],'net'),('AI / GenAI',['LLMs \u00b7 RAG','Agents'],'spark')]
cx0, step = 46, 73.5
JY = 118
s += f'<path d="M{cx0} 118H{cx0+4*step}" stroke="#6d3fc0" stroke-width="2" stroke-dasharray="2 6" stroke-linecap="round"/>'
for i,(n,sub,ic) in enumerate(steps):
    cx = cx0+i*step
    s += f'<circle cx="{cx}" cy="118" r="25" fill="#1a0d38" stroke="url(#ring)" stroke-width="2"/>'
    g = {'code':'<path d="M-5 -6l-6 6 6 6M5 -6l6 6-6 6" />',
         'react':'<ellipse rx="11" ry="4.5"/><ellipse rx="11" ry="4.5" transform="rotate(60)"/><ellipse rx="11" ry="4.5" transform="rotate(120)"/><circle r="1.8" fill="#c084fc"/>',
         'srv':'<rect x="-10" y="-11" width="20" height="7" rx="2"/><rect x="-10" y="-3" width="20" height="7" rx="2"/><rect x="-10" y="5" width="20" height="7" rx="2"/>',
         'net':'',
         'spark':'<path d="M0 -12C1 -4 4 -1 12 0 4 1 1 4 0 12-1 4-4 1-12 0-4-1-1-4 0-12z"/>'}[ic]
    s += f'<g transform="translate({cx},118)" fill="none" stroke="#c084fc" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">{g}</g>'
    if ic=='net': s += f'<text x="{cx}" y="123" text-anchor="middle" class="t" style="font-size:13px" fill="#c084fc">.NET</text>'
    s += f'<text x="{cx}" y="172" text-anchor="middle" class="t" style="font-size:11.5px">{esc(n)}</text>'
    for j,l in enumerate(sub):
        s += f'<text x="{cx}" y="{190+j*14}" text-anchor="middle" class="m" style="font-size:10px">{esc(l)}</text>'
s += '</svg>'; save('journey.svg', s)

# ================= SECTION TITLES =================
for name, icon, t in [('t-stats','bars','GitHub Statistics'),('t-activity','chart','Contribution Activity')]:
    s = head(1010, 52) + card(1010, 52, 14) + title(20, 11, icon, t) + '</svg>'
    save(name+'.svg', s)

# ================= CONNECT FOOTER =================
FW = 1010
s = head(FW, 84) + card(FW, 84, 18) + title(28, 27, 'plane', "Let's Connect", 24).replace('x="70"','x="70"')
s += '<path d="M640 20V64" stroke="#3b1d6e"/>'
s += '<text x="820" y="42" text-anchor="middle" class="b" style="font-size:16px;font-style:italic">&#8220;Turning ideas into meaningful</text><text x="820" y="64" text-anchor="middle" class="b" style="font-size:16px;font-style:italic">digital experiences.&#8221; &#8212; Iraa</text></svg>'
save('connect.svg', s)
print('ok')

# ================= STATS (sample; the workflow refreshes it with live data) =================
import re, os, sys
sys.path.insert(0, 'scripts')
import gen_stats
save('stats.svg', gen_stats.render(gen_stats.SAMPLE))

# ================= COMPOSE the whole top section into ONE svg (no HTML tables) =================
def inner(fn):
    t = open(PARTS+fn, encoding='utf-8').read()
    m = re.match(r'<svg[^>]*width="(\d+)" height="(\d+)"[^>]*>', t)
    return int(m.group(1)), int(m.group(2)), t[m.end():t.rindex('</svg>')]
def place(fn, x, y, w=None):
    ow, oh, body = inner(fn)
    w = w or ow; h = oh*w/ow
    return h, f'<svg x="{x}" y="{y}" width="{w}" height="{h}" viewBox="0 0 {ow} {oh}">{body}</svg>'
CW = 1010
out = []
hh, g = place('header.svg', 0, 0, CW); out.append(g)
y0 = hh + 10
_, g = place('sidebar.svg', 0, y0); out.append(g)
x, y = 310, y0
for fn in ['about.svg', 'expertise.svg']:
    h, g = place(fn, x, y); out.append(g); y += h + 8
h, g = place('professional.svg', x, y); out.append(g)
_, g = place('independent.svg', x+355, y); out.append(g); y += h + 8
h, g = place('ai.svg', x, y); out.append(g)
_, g = place('journey.svg', x+315, y); out.append(g); y += h
TH = round(y)
save('profile.svg', f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{CW}" height="{TH}" viewBox="0 0 {CW} {TH}"><title>Kavya Sree Gavirineni (Iraa) - Full Stack Developer</title>' + ''.join(out) + '</svg>')
print('composite', CW, TH, 'sidebar bottom', round(y0+1102))
