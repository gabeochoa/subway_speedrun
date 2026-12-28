# Zzz_Child_01 body picture at its neighbours light. Run on the .tex, then pack_tex the png as cutout.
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

a=im.astype(int); skin=(a[...,0]>150)&(a[...,0]>a[...,1]+12)&(a[...,1]>a[...,2]+5)
im[skin,:3]=(im[skin,:3]*.74).astype('u1')  # this scan is lit far brighter than its neighbours
Image.fromarray(im).save(sys.argv[2])
