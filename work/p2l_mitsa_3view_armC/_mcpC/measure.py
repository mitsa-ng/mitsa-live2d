# measure.py masks.npz : per-row outer edges of hair_front (F) and hair_back (B), canvas px; seam offset = F_edge - B_edge
import sys, numpy as np
m = np.load(sys.argv[1]); H0=24
def edges(a, y):
    r = a[H0+y-100] > 128
    xs = np.nonzero(r)[0]
    return (xs[0]+330, xs[-1]+330) if len(xs) else (None, None)
rows = list(range(260, 520, 40))
def row(k):
    f=m[f"hair_front_{k}"]; b=m[f"hair_back_{k}"]
    out=[]
    for y in rows:
        fl,fr=edges(f,y); bl,br=edges(b,y)
        out.append((y, fl, bl, None if fl is None or bl is None else fl-bl, fr, br, None if fr is None or br is None else fr-br))
    return out
base = {r[0]: r for r in row("A")}
summ = {}
for k in "AEFGHIJ":
    print("pose", k, " y | Fl Bl dL(F-B) | Fr Br dR(F-B) | change vs rest dL dR")
    L=[];R=[]
    for r in row(k):
        b=base[r[0]]
        cl = None if r[3] is None or b[3] is None else r[3]-b[3]
        cr = None if r[6] is None or b[6] is None else r[6]-b[6]
        if cl is not None: L.append(cl)
        if cr is not None: R.append(cr)
        print(f"  {r[0]} | {r[1]} {r[2]} {r[3]} | {r[4]} {r[5]} {r[6]} | {cl} {cr}")
    # visible back hair beside bangs: back pixels outside front & face, above y=520, as area
    f=m[f"hair_front_{k}"][H0:]>128; b=m[f"hair_back_{k}"][H0:]>128; fa=m[f"face_{k}"][H0:]>128
    vis=b&~f; 
    print(f"  mean |seam change| L={np.mean(np.abs(L)):.1f} R={np.mean(np.abs(R)):.1f}  front-outside-back px={int((f&~b&~fa).sum())}")
