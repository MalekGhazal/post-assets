import sys, os, json
from PIL import Image, ImageDraw, ImageFont
FD = os.environ.get("FONTDIR", "fonts"); OUT = os.environ.get("OUTDIR", "out")
S = 2; W, H = 1080*S, 1350*S
BG, INK, LIME, SKY, PEACH, MINT, LILAC, BUTTER, PINK, WHITE = "#EDEFF5", "#14151A", "#C8FF3D", "#C7E4FF", "#FFD3C2", "#C5F2DC", "#D9D2FF", "#FFE9A8", "#FFC7E4", "#FFFFFF"
def F(n, s, basic=False): return ImageFont.truetype(f"{FD}/{n}.ttf", int(s*S), layout_engine=(ImageFont.Layout.BASIC if basic else ImageFont.Layout.RAQM))
class C:
    def __init__(s): s.im = Image.new("RGB", (W, H), BG); s.d = ImageDraw.Draw(s.im)
    def rr(s, x0, y0, x1, y1, r, fill): s.d.rounded_rectangle([x0*S, y0*S, x1*S, y1*S], radius=r*S, fill=fill)
    def tx(s, x, y, t, f, fill, a="la", **k): s.d.text((x*S, y*S), t, font=f, fill=fill, anchor=a, **k)
    def circ(s, cx, cy, r, fill): s.d.ellipse([(cx-r)*S, (cy-r)*S, (cx+r)*S, (cy+r)*S], fill=fill)
    def line(s, pts, fill, w): s.d.line([(x*S, y*S) for x, y in pts], fill=fill, width=int(w*S))
    def pill(s, right, cy, label, bg, fg, size=26):
        f = F("JB", size); w = f.getlength(label)/S+48; s.rr(right-w, cy-26, right, cy+26, 26, bg); s.tx(right-w/2, cy+1, label, f, fg, "mm")
    def head(s, x, y, lines, size, fill, step):
        for ln in lines: s.tx(x, y, ln, F("J", size, True), fill); y += step
    def wrap(s, x, y, t, fp, size, fill, maxw, step):
        f = F(fp, size); line = ""
        for w in t.split():
            q = (line+" "+w).strip()
            if f.getlength(q)/S > maxw: s.tx(x, y, line, f, fill); y += step; line = w
            else: line = q
        if line: s.tx(x, y, line, f, fill)
    def bottom(s, n, tot, label, tile=None, fg=WHITE, pb=None, pf=None, cta=None):
        tile = tile or INK; pb = pb or LIME; pf = pf or INK
        s.rr(48, 1176, 1032, 1302, 44, tile); s.tx(96, 1240, label, F("JB", 40), fg, "lm")
        if cta: s.rr(734, 1203, 998, 1275, 36, pb); s.tx(866, 1240, cta, F("J", 33), pf, "mm")
        else:
            lw = F("JB", 40).getlength(label)/S; ax = 96+lw+48
            s.line([(ax-26, 1240), (ax+24, 1240)], fg, 7); s.line([(ax+6, 1222), (ax+24, 1240), (ax+6, 1258)], fg, 7)
            s.pill(996, 1240, f"{n} / {tot}", pb, pf, 30)
    def logo(s, label, dark=False):
        if FLIP:
            s.tx(984, 92, "WeBelle", F("J", 54), WHITE if dark else INK, "ra"); pw = F("JB", 26).getlength(label)/S+48
            s.pill(96+pw, 118, label, LIME if dark else INK, INK if dark else WHITE)
        else:
            s.tx(96, 92, "WeBelle", F("J", 54), WHITE if dark else INK); s.pill(984, 118, label, LIME if dark else INK, INK if dark else WHITE)
    def hero(s, bg, y1, label, dark=False):
        s.rr(48, 48, 1032, y1, 44, bg); s.logo(label, dark)
    def save(s, name): s.im.resize((1080, 1350), Image.LANCZOS).convert("RGB").save(name, "JPEG", quality=92)
CY = (916+1160)/2
COLS = [LIME, SKY, PEACH, LILAC, MINT, BUTTER, PINK]
def g_chips(c, items, **k):
    fn = F("JB", 44); ws = [fn.getlength(t)/S+80 for t in items]
    rows, cur, curw = [], [], 0
    for t, w in zip(items, ws):
        if curw+w > 880 and cur: rows.append(cur); cur, curw = [], 0
        cur.append((t, w)); curw += w+20
    rows.append(cur)
    y = CY-(len(rows)*98-20)/2
    for r in rows:
        tw = sum(w for _, w in r)+20*(len(r)-1); x = 540-tw/2
        for i, (t, w) in enumerate(r):
            c.rr(x, y, x+w, y+78, 39, COLS[(items.index(t)) % 5]); c.tx(x+w/2, y+40, t, fn, INK, "mm"); x += w+20
        y += 98
def g_steps(c, active=1, **k):
    for i in range(4):
        cx = 210+i*220; col = LIME if i+1 == active else "#E3E5EC"
        if i < 3: c.line([(cx+46, CY), (cx+174, CY)], "#E3E5EC", 6)
        c.circ(cx, CY, 46, INK if i+1 == active else col); c.tx(cx, CY+2, str(i+1), F("J", 44, True), LIME if i+1 == active else "#9a9ca6", "mm")
def g_rtl(c, en="Home", ar="الرئيسية", **k):
    c.rr(120, CY-90, 520, CY+90, 36, BG); c.tx(320, CY+4, en, F("J", 64, True), INK, "mm")
    c.tx(540, CY+4, "→", F("J", 54, True), INK, "mm")
    c.rr(560, CY-90, 960, CY+90, 36, LILAC); c.tx(760, CY+6, ar, F("R", 70), INK, "mm", direction="rtl", language="ar")
def g_ar(c, ar="", **k):
    c.rr(180, CY-90, 900, CY+90, 40, LILAC); c.tx(540, CY+6, ar, F("R", 78), INK, "mm", direction="rtl", language="ar")
GR = {"chips": g_chips, "steps": g_steps, "rtl": g_rtl, "ar": g_ar}
THEMES = {"A": dict(bg="#EDEFF5", ink="#14151A", lime="#C8FF3D", flip=False),
 "B": dict(bg="#FFF3E2", ink="#14151A", lime="#C8FF3D", flip=True),
 "C": dict(bg="#E4F3EC", ink="#0F2A22", lime="#FFE56B", flip=False),
 "D": dict(bg="#F1ECFF", ink="#241A55", lime="#C8FF3D", flip=True),
 "E": dict(bg="#E9F1FA", ink="#14151A", lime="#FFB9DD", flip=False),
 "F": dict(bg="#FFEFEA", ink="#2B1420", lime="#C7E4FF", flip=False),
 "G": dict(bg="#EAF7F7", ink="#0B2F33", lime="#C8FF3D", flip=True),
 "H": dict(bg="#F7F0E3", ink="#2A2113", lime="#FFC7E4", flip=False),
 "I": dict(bg="#EDEBFF", ink="#14151A", lime="#C5F2DC", flip=True),
 "J": dict(bg="#F2F4EA", ink="#1D2410", lime="#FFE56B", flip=False)}
FLIP = False
def theme(k):
    global BG, INK, LIME, COLS, FLIP
    t = THEMES[k]; BG, INK, LIME, FLIP = t["bg"], t["ink"], t["lime"], t["flip"]; COLS = [LIME, SKY, PEACH, LILAC, MINT, BUTTER, PINK]
def blend(a, b, t):
    a = a.lstrip("#"); b = b.lstrip("#")
    return "#%02X%02X%02X" % tuple(int(int(a[i:i+2], 16)*(1-t)+int(b[i:i+2], 16)*t) for i in (0, 2, 4))
def pat(c, kind, tone):
    d = c.d; k = S
    if kind == "dots":
        for y in range(36, 1350, 54):
            for x in range(36, 1080, 54): d.ellipse([(x-5)*k, (y-5)*k, (x+5)*k, (y+5)*k], fill=tone)
    elif kind == "stripes":
        for o in range(-1350, 1100, 52): d.line([(o*k, 1350*k), ((o+1350)*k, 0)], fill=tone, width=11*k)
    elif kind == "grid":
        for x in range(0, 1100, 60): d.line([(x*k, 0), (x*k, H)], fill=tone, width=2*k)
        for y in range(0, 1400, 60): d.line([(0, y*k), (W, y*k)], fill=tone, width=2*k)
    elif kind == "rings":
        for r in range(90, 1900, 96): d.ellipse([(1080-r)*k, (0-r)*k, (1080+r)*k, (0+r)*k], outline=tone, width=7*k)
    elif kind == "checks":
        q = 90
        for r in range(0, 16):
            for cc in range(0, 13):
                if (r+cc) % 2 == 0: d.rectangle([cc*q*k, r*q*k, (cc+1)*q*k, (r+1)*q*k], fill=tone)

def renderN(post, tag):
    theme("A"); os.makedirs(OUT, exist_ok=True); cv = post["cover"]; n = 7; pk = post.get("pat", "dots")
    def base(bg):
        c = C(); c.d.rectangle([0, 0, W, H], fill=bg); pat(c, pk, blend(bg, INK, 0.09)); return c
    c = base(cv["color"]); c.tx(64, 92, "WeBelle", F("J", 54), INK); c.pill(1016, 118, cv["pill"], INK, WHITE)
    c.rr(48, 190, 1032, 770, 56, WHITE); c.head(96, 245, cv["head"], cv.get("hs", 112), INK, 124)
    c.tx(96, 245+len(cv["head"])*124+8, cv["sub"], F("JM", 38), "#3a3a44")
    fn = F("JB", 38); x = 96
    for i, t in enumerate(cv["graphic"]["items"]):
        w = fn.getlength(t)/S+68; c.rr(x, 630, x+w, 700, 35, COLS[i % 7]); c.tx(x+w/2, 666, t, fn, INK, "mm"); x += w+16
    c.circ(920, 770, 70, INK); c.tx(920, 774, "\u2192", F("J", 64, True), LIME, "mm")
    c.rr(48, 830, 1032, 1140, 56, INK); c.tx(984, 960, cv["ar"], F("R", cv.get("ars", 60)), WHITE, "rm", direction="rtl", language="ar")
    c.tx(96, 1085, "webelle.ae", F("JB", 32), LIME, "lm")
    c.bottom(1, n, "Swipe", LIME, INK, INK, LIME); c.save(f"{OUT}/{tag}_01.jpg")
    for i, sl in enumerate(post["slides"], 2):
        c = base(sl["color"]); c.tx(64, 92, "WeBelle", F("J", 50), INK); c.pill(1016, 118, sl["kicker"], INK, WHITE)
        c.tx(52, 150, f"{i-1:02d}", F("J", 330, True), WHITE, "la", stroke_width=6*S, stroke_fill=INK)
        fp = F("JB", 36); y = 250
        for k, t in enumerate(sl["graphic"]["items"]):
            w = fp.getlength(t)/S+64; c.rr(1016-w, y, 1016, y+68, 34, [LIME, WHITE][k % 2]); c.tx(1016-w/2, y+35, t, fp, INK, "mm"); y += 84
        c.head(64, 500, sl["head"], 100, INK, 110)
        c.wrap(64, 500+len(sl["head"])*110+30, sl["body"], "JM", 38, "#2e2f38", 900, 54)
        c.rr(48, 960, 1032, 1140, 44, WHITE); c.tx(96, 1050, f"{i-1} of 5", F("J", 52, True), INK, "lm")
        for k in range(5):
            cx = 700+k*66
            if k == i-2: c.circ(cx, 1050, 22, INK); c.circ(cx, 1050, 13, LIME)
            else: c.circ(cx, 1050, 14, "#D3D6DE")
        c.bottom(i, n, "Swipe"); c.save(f"{OUT}/{tag}_{i:02d}.jpg")
    t = post["cta"]; c = base(LIME); c.tx(64, 92, "WeBelle", F("J", 54), INK); c.pill(1016, 118, "Your move", INK, LIME)
    c.head(64, 190, t["head"], 112, INK, 122); c.wrap(64, 190+len(t["head"])*122+34, t["body"], "JM", 38, "#2a3010", 900, 54)
    def stat(x0, x1, bg, num, lab, fg):
        c.rr(x0, 720, x1, 1140, 44, bg); c.tx(x0+36, 760, num, F("J", 110, True), fg); c.tx(x0+36, 1100, lab, F("JB", 30), fg, "ls")
    stat(48, 524, INK, "EN+AR", "built in both languages", WHITE); stat(540, 1032, SKY, "UAE", "based in Dubai", INK)
    c.bottom(7, n, "Start a conversation", INK, WHITE, LIME, INK, cta="webelle.ae"); c.save(f"{OUT}/{tag}_07.jpg")
def render(post, tag):
    if post.get("layout") == "N": return renderN(post, tag)
    theme(post.get("theme", "A"))
    os.makedirs(OUT, exist_ok=True); cv = post["cover"]; n = 7
    c = C(); c.rr(48, 48, 1032, 1160, 44, cv["color"]); c.logo(cv["pill"])
    c.rr(96, 200, 984, 480, 56, WHITE)
    g = cv["graphic"]; CYsave = CY
    globals()["CY"] = 340; GR[g["kind"]](c, **{k: v for k, v in g.items() if k != "kind"}); globals()["CY"] = CYsave
    c.head(96, 560, cv["head"], 104, INK, 114)
    c.tx(984, 910, cv["ar"], F("R", 44), INK, "ra", direction="rtl", language="ar")
    c.tx(96, 1040, cv["sub"], F("JM", 34), "#3a3a44"); c.bottom(1, n, "Swipe", LIME, INK, INK, LIME); c.save(f"{OUT}/{tag}_01.jpg")
    for i, s in enumerate(post["slides"], 2):
        c = C(); c.hero(s["color"], 900, s["kicker"])
        c.head(96, 250, s["head"], 92, INK, 104)
        c.wrap(96, 250+len(s["head"])*104+36, s["body"], "JM", 36, "#2e2f38", 880, 52)
        c.rr(48, 916, 1032, 1160, 44, WHITE); g = s["graphic"]; GR[g["kind"]](c, **{k: v for k, v in g.items() if k != "kind"})
        c.bottom(i, n, "Swipe"); c.save(f"{OUT}/{tag}_{i:02d}.jpg")
    t = post["cta"]; c = C(); c.hero(LIME, 900, "Your move")
    c.head(96, 190, t["head"], 104, INK, 114); c.wrap(96, 190+len(t["head"])*114+40, t["body"], "JM", 34, "#2a3010", 880, 49)
    def stat(x0, x1, bg, num, lab, fg):
        c.rr(x0, 916, x1, 1160, 44, bg); c.tx(x0+32, 936, num, F("J", 96, True), fg); c.tx(x0+32, 1130, lab, F("JB", 28), fg, "ls")
    stat(48, 524, INK, "EN+AR", "built in both languages", WHITE); stat(540, 1032, SKY, "UAE", "based in Dubai", INK)
    c.bottom(7, n, "Start a conversation", INK, WHITE, LIME, INK, cta="webelle.ae"); c.save(f"{OUT}/{tag}_07.jpg")
if __name__ == "__main__":
    posts = json.load(open(sys.argv[1]))
    for k in (sys.argv[2:] or posts.keys()): render(posts[k], k)
