import sys, numpy as np
m = np.load(sys.argv[1]); H0=24
def stats(a):
    a=a[H0:]>128; ys,xs=np.nonzero(a)
    return np.array([xs.mean()+330, ys.mean()+100, xs.min()+330, xs.max()+330, ys.min()+100, ys.max()+100, a.sum()])
for k in "EFGHIJ":
    line=[k]
    for lid in ("hair_front","hair_back","face"):
        s=stats(m[f"{lid}_{k}"])-stats(m[f"{lid}_A"])
        line.append(f"{lid}: dcx={s[0]:+.0f} dcy={s[1]:+.0f} dL={s[2]:+.0f} dR={s[3]:+.0f} dT={s[4]:+.0f} dArea={s[6]/stats(m[f'{lid}_A'])[6]*100:+.0f}%")
    f=m[f"hair_front_{k}"][H0:]>128; b=m[f"hair_back_{k}"][H0:]>128; fa=m[f"face_{k}"][H0:]>128
    print(" | ".join(line), f"| bangs-outside-back+face px={int((f&~b&~fa).sum())}")
f=m["hair_front_A"][H0:]>128; b=m["hair_back_A"][H0:]>128; fa=m["face_A"][H0:]>128
print("A bangs-outside px", int((f&~b&~fa).sum()))
