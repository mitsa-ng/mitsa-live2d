# cmp.py out.png sheetA sheetB [tiles...]: side-by-side crop of chosen tiles (0..8)
import sys
from PIL import Image
a=Image.open(sys.argv[2]); b=Image.open(sys.argv[3]); idx=[int(x) for x in sys.argv[4:]] or [4,5,6,7,8]
w,h=a.size; tw=w//3; th=h//3
def tile(im,i): r,c=divmod(i,3); return im.crop((c*tw, r*th+24, (c+1)*tw, (r+1)*th))
out=Image.new('RGB',(tw*2+10, (th-24)*len(idx)),'white')
for j,i in enumerate(idx):
    out.paste(tile(a,i),(0,j*(th-24))); out.paste(tile(b,i),(tw+10,j*(th-24)))
out.save(sys.argv[1])
