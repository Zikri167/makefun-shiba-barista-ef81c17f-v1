#!/usr/bin/env python3
"""Shiba barista pouring latte art - pure stdlib deterministic PNG."""
import math, os, struct, sys, zlib

W = H = 1024
SS = 2
CW, CH = W * SS, H * SS
px = bytearray(CW * CH * 3)

def C(hexs):
    return tuple(int(hexs[i:i+2], 16) for i in (1, 3, 5))

def blend(x, y, col, a):
    if 0 <= x < CW and 0 <= y < CH:
        i = (y * CW + x) * 3
        if a >= 1.0:
            px[i], px[i+1], px[i+2] = col
        else:
            b = 1.0 - a
            px[i] = int(px[i]*b + col[0]*a)
            px[i+1] = int(px[i+1]*b + col[1]*a)
            px[i+2] = int(px[i+2]*b + col[2]*a)

def hline(y, x0, x1, col, a=1.0):
    y = int(round(y * SS)); x0 = int(round(x0 * SS)); x1 = int(round(x1 * SS))
    if y < 0 or y >= CH: return
    x0 = max(0, x0); x1 = min(CW - 1, x1)
    if a >= 1.0:
        row = bytes(col) * (x1 - x0 + 1)
        i = (y * CW + x0) * 3
        px[i:i+len(row)] = row
    else:
        for x in range(x0, x1 + 1):
            blend(x, y, col, a)

def vgrad(y0, y1, top, bot, x0=0, x1=W):
    for yy in range(int(y0*SS), int(y1*SS)):
        t = (yy/SS - y0) / max(1.0, y1 - y0)
        col = tuple(int(top[k] + (bot[k]-top[k])*t) for k in range(3))
        i = (yy * CW + int(x0*SS)) * 3
        n = int((x1-x0)*SS)
        px[i:i+n*3] = bytes(col) * n

def ellipse(cx, cy, rx, ry, col, a=1.0, rot=0.0):
    cr, sr = math.cos(rot), math.sin(rot)
    ext = math.hypot(rx, ry) + 2
    for yy in range(int((cy-ext)*SS), int((cy+ext)*SS)+1):
        y = yy / SS - cy
        # solve x extent roughly by scanning candidate span
        xs = []
        # sample quadratic: ((x cr + y sr)/rx)^2 + ((-x sr + y cr)/ry)^2 = 1
        A = (cr/rx)**2 + (sr/ry)**2
        B = 2*y*cr*sr*(1/rx**2 - 1/ry**2)
        Cc = (y*sr/rx)**2 + (y*cr/ry)**2 - 1
        disc = B*B - 4*A*Cc
        if disc < 0: continue
        sq = math.sqrt(disc)
        x_lo = cx + (-B - sq) / (2*A); x_hi = cx + (-B + sq) / (2*A)
        hline(yy/SS, x_lo, x_hi, col, a)

def poly(pts, col, a=1.0):
    ys = [p[1] for p in pts]
    for yy in range(int(min(ys)*SS), int(max(ys)*SS)+1):
        y = yy / SS
        nodes = []
        n = len(pts)
        for i in range(n):
            x1, y1 = pts[i]; x2, y2 = pts[(i+1) % n]
            if (y1 <= y < y2) or (y2 <= y < y1):
                nodes.append(x1 + (y - y1) * (x2 - x1) / (y2 - y1))
        nodes.sort()
        for i in range(0, len(nodes)-1, 2):
            hline(y, nodes[i], nodes[i+1], col, a)

def bez(p0, p1, p2, p3, n=40):
    out = []
    for i in range(n+1):
        t = i/n; u = 1-t
        out.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],
                    u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return out

def blob(segments, col, a=1.0):
    """segments: list of bezier point-lists forming a closed outline."""
    pts = []
    for s in segments: pts.extend(s[:-1])
    poly(pts, col, a)

def stroke(pts, width, col, a=1.0):
    r = width / 2.0
    # stamp circles along path
    for i in range(len(pts)-1):
        x1, y1 = pts[i]; x2, y2 = pts[i+1]
        steps = max(1, int(math.hypot(x2-x1, y2-y1) / max(1.0, r*0.5)))
        for s in range(steps+1):
            t = s/steps
            ellipse(x1+(x2-x1)*t, y1+(y2-y1)*t, r, r, col, a)

def arc(cx, cy, rx, ry, a0, a1, n=48):
    return [(cx+rx*math.cos(a0+(a1-a0)*i/n), cy+ry*math.sin(a0+(a1-a0)*i/n)) for i in range(n+1)]

OUT = C("#5a3421")
ORANGE = C("#dd7f36"); ORANGE_D = C("#c05f22"); ORANGE_L = C("#eda055")
CREAM = C("#fdf0d8"); CREAM_D = C("#f3dcb4")
SAGE = C("#7d9b76"); SAGE_D = C("#5f7f5c")
BROWN = C("#6b3f24")

def draw():
    # ---- cafe background ----
    vgrad(0, 730, C("#f9e8cb"), C("#efc493"))
    # arch window top right
    win = [(700, 400), (700, 190)] + arc(815, 190, 115, 115, math.pi, 2*math.pi) + [(930, 400)]
    poly(win, C("#cfe4e2"))
    poly([(700,400),(700,190)] + arc(815,190,115,115,math.pi,2*math.pi) + [(930,400)], C("#ffffff"), 0.0)
    ellipse(770, 210, 55, 80, C("#ffffff"), 0.35, 0.4)
    stroke([(815, 78), (815, 400)], 10, C("#a9744a"))
    stroke([(700, 250), (930, 250)], 10, C("#a9744a"))
    stroke([(700,400),(700,190)] + arc(815,190,115,115,math.pi,2*math.pi) + [(930,400),(700,400)], 12, C("#a9744a"))
    # menu board top-left
    poly([(52,70),(300,70),(300,238),(52,238)], C("#4c5b4e"))
    poly([(64,82),(288,82),(288,226),(64,226)], C("#5d7160"))
    for i, wd in enumerate((150, 190, 120, 170)):
        stroke([(92, 118+i*30), (92+wd, 118+i*30)], 7, C("#f3e6c8"), 0.75)
    ellipse(258, 104, 15, 10, C("#c96f4a"), 0.9)
    # hanging lamps
    for lx in (430, 640):
        stroke([(lx, 0), (lx, 92)], 6, BROWN)
        for r, a in ((120, 0.10), (85, 0.12), (55, 0.16)):
            ellipse(lx, 150, r, r*0.8, C("#ffd98a"), a)
        poly([(lx-58, 148), (lx+58, 148), (lx+26, 92), (lx-26, 92)], C("#b8563a"))
        ellipse(lx, 152, 20, 13, C("#ffe9a8"))
    # shelf with tiny cups, left
    stroke([(36, 344), (196, 344)], 12, C("#a9744a"))
    for i, cc in enumerate((C("#c96f4a"), CREAM, SAGE)):
        cx = 72 + i*56
        poly([(cx-21,344),(cx+21,344),(cx+16,304),(cx-16,304)], cc)
        ellipse(cx, 304, 16, 5, C("#8a5427"))
    # plant right of window base
    stroke([(920,452),(996,452)], 9, C("#a9744a"))
    ellipse(958, 428, 32, 24, C("#b8563a"))
    for ang in (-0.9, -0.4, 0.1, 0.6):
        ex = 958 + 50*math.sin(ang); ey = 408 - 56*math.cos(ang)
        stroke(bez((958,412),(958+20*math.sin(ang),384),(ex,ey+20),(ex,ey)), 9, SAGE_D)
        ellipse(ex, ey, 15, 9, SAGE, 1.0, ang)
    # ---- counter ----
    vgrad(726, 1024, C("#b57a48"), C("#8a5527"))
    stroke([(0,728),(1024,728)], 10, C("#d09a5e"))
    for yy in (800, 878, 956):
        stroke([(0,yy),(1024,yy)], 5, C("#7c4a20"), 0.55)
    for xx, yy in ((120,838),(520,838),(860,916),(300,916),(640,994)):
        stroke([(xx,yy),(xx+150,yy)], 4, C("#7c4a20"), 0.30)

    # soft shadows
    ellipse(400, 770, 300, 42, C("#5a3418"), 0.28)
    ellipse(770, 902, 235, 34, C("#5a3418"), 0.32)

    # ---- tail: tight curl on the left ----
    tail = []
    for i in range(61):
        t = i/60; ang = 0.6 + t*math.pi*3.4; r = 78 - 46*t
        tail.append((168 + r*math.cos(ang), 618 + r*math.sin(ang)*0.92))
    stroke(tail, 56, ORANGE_D)
    stroke(tail, 44, ORANGE)
    stroke(tail[38:], 40, CREAM)

    # ---- body ----
    blob([bez((400,430),(240,430),(168,560),(185,760)),
          bez((185,760),(195,860),(300,880),(405,878)),
          bez((405,878),(540,880),(625,845),(622,720)),
          bez((622,720),(618,540),(545,430),(400,430))], ORANGE)
    ellipse(400, 690, 150, 190, CREAM, 0.95)          # chest/belly cream
    # resting left arm + paw on counter
    stroke(bez((255,610),(205,690),(215,760),(300,782)), 74, ORANGE)
    ellipse(322, 786, 56, 34, CREAM)
    stroke([(300,772),(302,796)], 6, C("#c9a06a"))
    stroke([(330,770),(332,796)], 6, C("#c9a06a"))

    # ---- apron ----
    blob([bez((300,520),(330,500),(478,500),(508,522)),
          bez((508,522),(545,650),(552,790),(540,868)),
          bez((540,868),(460,892),(345,892),(268,866)),
          bez((268,866),(258,760),(268,620),(300,520))], SAGE)
    blob([bez((300,520),(330,500),(478,500),(508,522)),
          bez((508,522),(518,580),(524,640),(526,690)),
          bez((526,690),(450,712),(355,712),(282,688)),
          bez((282,688),(284,610),(290,560),(300,520))], C("#8cab84"))
    stroke(bez((330,512),(360,452),(448,452),(478,512)), 17, SAGE_D)   # neck strap
    stroke(bez((272,700),(400,728),(530,700),(540,696)), 20, SAGE_D)   # waist strap
    ellipse(404, 716, 17, 17, C("#e8c97a"))                              # buckle
    # chest pocket + spoon + thermometer
    poly([(444,624),(514,624),(508,700),(450,700)], SAGE_D)
    stroke([(446,624),(514,624)], 8, C("#4e6b4c"))
    stroke([(472,632),(466,600)], 10, C("#c8ccd2"))
    ellipse(465, 590, 14, 17, C("#e6ebf0"))
    stroke([(497,632),(503,602)], 9, C("#e8e2d2"))
    ellipse(504, 594, 9, 9, C("#c94f3d"))
    # little paw-print label
    ellipse(348, 632, 20, 16, CREAM, 0.92)
    for dx, dy in ((-24,-16),(-8,-24),(9,-24),(24,-15)):
        ellipse(348+dx, 632+dy, 8, 11, CREAM, 0.92)

    # resting arm down the left side, cream paw on the counter
    stroke(bez((258,596),(224,706),(230,796),(252,838)), 58, ORANGE)
    stroke(bez((282,610),(254,712),(258,792),(276,830)), 8, ORANGE_D, 0.55)
    ellipse(258, 846, 46, 29, CREAM)
    stroke([(240,834),(242,856)], 5, C("#c9a06a"))
    stroke([(266,832),(268,856)], 5, C("#c9a06a"))

    # shirt collar peeking above the apron bib
    poly([(356,506),(448,506),(402,548)], C("#f3e2c2"))
    stroke(bez((356,506),(380,528),(424,528),(448,506)), 7, C("#d9bd8f"))

    # ---- head ----
    # ears (behind head)
    for (bx, tip, ix) in ((252, (232, 84), 372), (528, (562, 80), 428)):
        poly([(bx, 322), tip, (ix, 252)], ORANGE_D)
        sgn = 1 if bx < 400 else -1
        poly([(bx+34*sgn, 306), (tip[0]+24*sgn, tip[1]+78), (ix-34*sgn, 266)], C("#f6cfa8"))
        poly([(tip[0]-4*sgn, tip[1]+2), (tip[0]+26*sgn, tip[1]+58), (tip[0]+2*sgn, tip[1]+44)], C("#8a4a20"))
    ellipse(400, 368, 232, 208, ORANGE)
    ellipse(400, 368, 232, 208, ORANGE_L, 0.0)
    ellipse(318, 300, 120, 88, ORANGE_L, 0.18, -0.5)     # warm top light
    # cream cheeks + muzzle (shifted right, toward the cup)
    blob([bez((238,400),(250,520),(340,580),(430,572)),
          bez((430,572),(545,562),(612,500),(606,412)),
          bez((606,412),(560,470),(500,452),(452,470)),
          bez((452,470),(400,448),(300,452),(238,400))], CREAM)
    ellipse(492, 492, 112, 78, C("#fff7e6"))
    # urajiro brow dots
    ellipse(352, 322, 30, 17, CREAM, 0.95, -0.25)
    ellipse(492, 318, 30, 17, CREAM, 0.95, 0.25)
    # focused eyes looking down-right at the cup
    for ex in (356, 494):
        ellipse(ex, 368, 27, 33, C("#2e1a10"))
        ellipse(ex+13, 386, 15, 18, C("#120a06"))        # pupil pulled to cup
        ellipse(ex+4, 356, 8, 8, C("#ffffff"))
    # determined brows, slightly lowered
    stroke(bez((324,334),(352,322),(382,326),(394,338)), 9, C("#9a551f"))
    stroke(bez((460,330),(490,318),(520,322),(532,334)), 9, C("#9a551f"))
    # nose + serious little mouth + tiny tongue tip (gentle humour)
    ellipse(566, 468, 34, 25, C("#241611"))
    ellipse(554, 458, 11, 7, C("#6b5546"))
    stroke(bez((566,492),(562,514),(540,524),(516,518)), 8, C("#8a5a3a"))
    stroke(bez((516,518),(500,514),(490,504),(490,494)), 8, C("#8a5a3a"))
    blob([bez((528,520),(544,518),(552,532),(546,550)),
          bez((546,550),(536,562),(520,556),(518,540)),
          bez((518,540),(518,528),(522,522),(528,520))], C("#ef9aa8"))
    # blush
    ellipse(292, 462, 34, 19, C("#f2a183"), 0.65, -0.2)
    ellipse(560, 428, 26, 15, C("#f2a183"), 0.45, 0.2)
    # bandana knot on side (keeps triangle ears clear)
    stroke(bez((586,262),(620,300),(624,348),(606,392)), 16, C("#b8563a"), 0.0)

    # ---- steam wisps (drawn early so pitcher and paw occlude them) ----
    for sx, ph in ((640, 0.0), (902, 1.6)):
        pts = [(sx + 15*math.sin(ph + t*3.2), 662 - t*124) for t in
               [i/40 for i in range(41)]]
        stroke(pts, 9, C("#ffffff"), 0.11)

    # ---- raised arm holding the pitcher ----
    stroke(bez((545,600),(610,560),(648,540),(676,528)), 72, ORANGE)
    # pitcher (tilted, spout toward cup)
    blob([bez((648,470),(690,438),(760,442),(786,478)),
          bez((786,478),(800,540),(778,600),(736,624)),
          bez((736,624),(692,640),(652,620),(640,566)),
          bez((640,566),(632,516),(636,488),(648,470))], C("#b9c2ca"))
    blob([bez((648,470),(690,438),(760,442),(786,478)),
          bez((786,478),(790,512),(786,545),(776,572)),
          bez((776,572),(720,596),(664,592),(642,566)),
          bez((642,566),(632,516),(636,488),(648,470))], C("#d5dde3"))
    poly([(770,452),(842,500),(780,528)], C("#c7d0d8"))   # spout
    stroke(arc(648, 545, 42, 58, math.pi*0.55, math.pi*1.55), 17, C("#8d99a3"))  # handle
    ellipse(716, 468, 62, 17, C("#f4f7f9"))               # milk surface
    ellipse(716, 468, 62, 17, C("#ffffff"), 0.6)
    stroke(bez((672,506),(666,552),(680,592),(704,610)), 9, C("#ffffff"), 0.40)  # shine
    # paw gripping handle
    ellipse(636, 552, 46, 40, ORANGE)
    ellipse(628, 560, 37, 31, CREAM)
    stroke([(612,540),(614,566)], 5, C("#c9a06a"))
    stroke([(638,536),(640,564)], 5, C("#c9a06a"))

    # ---- cup on saucer ----
    ellipse(768, 896, 212, 40, C("#e9dcc4"))
    ellipse(768, 888, 212, 40, CREAM)
    ellipse(768, 884, 140, 26, C("#e2d0ac"))
    # handle
    stroke(arc(940, 792, 62, 66, -math.pi*0.55, math.pi*0.6), 30, C("#b8563a"))
    stroke(arc(940, 792, 62, 66, -math.pi*0.55, math.pi*0.6), 18, C("#cd6a48"))
    # body
    blob([bez((588,726),(640,700),(896,700),(948,726)),
          bez((948,726),(940,830),(880,884),(768,886)),
          bez((880,884),(656,884),(596,830),(588,726))], C("#c25e3e"))
    blob([bez((588,726),(640,700),(896,700),(948,726)),
          bez((948,726),(946,770),(938,806),(922,836)),
          bez((922,836),(820,866),(660,862),(604,828)),
          bez((604,828),(592,792),(588,760),(588,726))], C("#cd6a48"))
    stroke(bez((640,764),(636,816),(658,850),(696,862)), 8, C("#ffffff"), 0.16)  # ceramic shine
    # coffee surface
    ellipse(768, 724, 182, 54, C("#5d3418"))
    ellipse(768, 722, 168, 47, C("#7a4520"))
    ellipse(768, 722, 150, 40, C("#8a5427"))
    # big heart latte art, readable from far, fern ticks at its base
    LAT = C("#f7e7c8")
    ellipse(716, 706, 52, 24, LAT, 0.97, -0.30)
    ellipse(820, 706, 52, 24, LAT, 0.97, 0.30)
    poly([(668,712),(868,712),(768,762)], LAT)
    ellipse(716, 706, 52, 24, LAT, 0.97, -0.30)
    ellipse(820, 706, 52, 24, LAT, 0.97, 0.30)
    # thin coffee-coloured inner heart line
    stroke(bez((768,716),(730,696),(696,706),(700,724)), 5, C("#8a5427"), 0.85)
    stroke(bez((768,716),(806,696),(840,706),(836,724)), 5, C("#8a5427"), 0.85)
    stroke(bez((700,724),(716,742),(744,752),(768,758)), 5, C("#8a5427"), 0.85)
    stroke(bez((836,724),(820,742),(792,752),(768,758)), 5, C("#8a5427"), 0.85)

    # ---- milk stream: thin believable arc spout -> latte art ----
    stream = bez((836,502),(846,584),(808,658),(772,710), 60)
    stroke(stream, 11, C("#ffffff"), 0.30)
    stroke(stream, 6, C("#fffdf4"))
    ellipse(770, 716, 17, 7, C("#fffdf4"), 0.9)

    # warm vignette corners
    for (vx, vy) in ((0,0),(W,0),(0,H),(W,H)):
        for r in range(340, 60, -40):
            ellipse(vx, vy, r, r, C("#7a4416"), 0.045)

def downscale():
    out = bytearray(W*H*3)
    for y in range(H):
        for x in range(W):
            i = (y*W+x)*3
            a = ((y*SS)*CW + x*SS)*3
            b = a + 3; c = a + CW*3; d = c + 3
            for k in range(3):
                out[i+k] = (px[a+k]+px[b+k]+px[c+k]+px[d+k]) // 4
    return bytes(out)

def write_png(path, rgb):
    raw = b"".join(b"\x00" + rgb[y*W*3:(y+1)*W*3] for y in range(H))
    def chunk(tag, data):
        c = struct.pack(">I", len(data)) + tag + data
        return c + struct.pack(">I", zlib.crc32(tag+data) & 0xffffffff)
    png = (b"\x89PNG\r\n\x1a\n"
           + chunk(b"IHDR", struct.pack(">IIBBBBB", W, H, 8, 2, 0, 0, 0))
           + chunk(b"IDAT", zlib.compress(raw, 9))
           + chunk(b"IEND", b""))
    d = os.path.dirname(os.path.abspath(path))
    os.makedirs(d, exist_ok=True)
    with open(path, "wb") as f:
        f.write(png)

if __name__ == "__main__":
    out = sys.argv[1] if len(sys.argv) > 1 else "/output/entry.png"
    draw()
    write_png(out, downscale())
