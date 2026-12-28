# Police_Male_03 body picture, patrol navy. Run on the .tex, then pack_tex the png as cutout.
import struct,sys
import numpy as np
from PIL import Image
d=open(sys.argv[1],'rb').read();magic,kind,w,h,lev=struct.unpack('<5I',d[:20]);print(kind,w,h,lev)
o=20;im=np.zeros((h,w,4),dtype=np.uint8)
def col(v): return np.array([((v>>11)*255//31),(((v>>5)&63)*255//63),((v&31)*255//31),255])
for y in range(0,h,4):
 for x in range(0,w,4):
  a,b,bits=struct.unpack('<HHI',d[o:o+8]);o+=8;c=[col(a),col(b)]
  if a>b: c += [(2*c[0]+c[1])//3,(c[0]+2*c[1])//3]
  else: c += [(c[0]+c[1])//2,np.array([0,0,0,0])]
  for i in range(16): im[y+i//4,x+i%4]=c[(bits>>(i*2))&3]

# Patrol navy: the scan's white trouser stripe, cuffs and pale collar become the navy beside them.
# The word POLICE stays, and skin is saturated enough never to match.
a=im.astype(int); bright=(a[...,:3].min(2)>105)&(a[...,:3].max(2)-a[...,:3].min(2)<35); bright[:,1024:]=False
bright[170:240,430:620]=False; bright[540:590,580:660]=False
im[bright]=[17,21,33,255]
Image.fromarray(im).save(sys.argv[2])
