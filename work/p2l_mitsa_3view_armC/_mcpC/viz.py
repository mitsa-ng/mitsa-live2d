import sys, numpy as np
from PIL import Image
m = np.load(sys.argv[1]); tag=sys.argv[2]
tiles=[]
for k in "AEFGHIJ":
    f=m[f"hair_front_{k}"]>128; b=m[f"hair_back_{k}"]>128; fa=m[f"face_{k}"]>128
    im=np.full(f.shape+(3,),255,np.uint8)
    im[fa]=(250,210,180); im[b]=(60,60,200); im[b&fa]=(120,120,230); im[f]=(200,120,40); im[f&b]=(150,80,30)
    tiles.append(im[::2,::2])
row=np.concatenate(tiles[:4],1); row2=np.concatenate(tiles[4:]+[np.full_like(tiles[0],255)],1)
Image.fromarray(np.concatenate([row,row2],0)).save(f"viz_{tag}.png")
