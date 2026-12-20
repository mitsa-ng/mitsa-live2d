import sys, numpy as np
def st(a):
    a=a[24:]>128; ys,xs=np.nonzero(a); return np.array([xs.mean(), ys.mean()])
for f in sys.argv[1:]:
    m=np.load(f); print(f.split("/")[-1])
    for k in "EFGHI":
        d=(st(m[f"hair_back_{k}"])-st(m["hair_back_A"]))-(st(m[f"hair_front_{k}"])-st(m["hair_front_A"]))
        fr=m[f"hair_front_{k}"][24:]>128; b=m[f"hair_back_{k}"][24:]>128; fa=m[f"face_{k}"][24:]>128
        print(f"  {k}: back-minus-bangs drift dx={d[0]:+.0f} dy={d[1]:+.0f} px | bangs over empty air={int((fr&~b&~fa).sum())} px")
