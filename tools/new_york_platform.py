# One New York platform with a train in, lit as a single piece.
#   blender -b --python tools/new_york_platform.py -- TEXTURE_DIR OUT_DIR [samples]
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from rooms import *
A = sys.argv[sys.argv.index('--') + 1:]; TEX, OUT = os.path.abspath(A[0]), A[1]; SPP = int(A[2]) if len(A) > 2 else 200
BAY = 4.5; NB = 14; L = BAY * NB; X0, X1, H = -3.2, 3.6, 3.05; R = Room(.72); quad, box, tube = R.quad, R.box, R.tube
stair0,stair1,sx0,sx1=47.2,52.6,-1.7,1.35
for b in range(NB):
    d=b*BAY
    # platform, warning strip, edge, track bed
    quad((X0+.62,d,0),(X1-X0-.62,0,0),(0,BAY,0),'floor',((0,0),((X1-X0-.62)/BAY,0),(0,1)))
    quad((X0,d,0.004),(.62,0,0),(0,BAY,0),'strip',((0,0),(1,0),(0,BAY/.62)))
    quad((X0,d+BAY,-1.15),(0,-BAY,0),(0,0,1.154),'dark',((0,.5),(2,0),(0,-.5)))
    quad((-7.3,d,-1.15),(4.1,0,0),(0,BAY,0),'dark',((0,0),(2,0),(0,2)),20)
    quad((-7.3,d,-1.15),(0,BAY,0),(0,0,4.6),'dark',((0,2),(2,0),(0,-2)),16)
    # tiled wall on the right
    quad((X1,d+BAY,0),(0,-BAY,0),(0,0,H),'wall_b' if b%3==1 else 'wall_a',((0,1),(1,0),(0,-1)),44)
    # ceiling, in strips so the stair opening can be left out
    for (a,c) in((-7.3,X0),(X0,sx0),(sx0,sx1),(sx1,X1)):
        if a==sx0 and d+BAY>stair0-1 and d<stair1+.8: continue
        quad((a,d+BAY,H if a>-7 else 3.45),(c-a,0,0),(0,-BAY,0),'ceiling',((a/3,d/3),((c-a)/3,0),(0,1.5)),40)
    quad((X0,d,H),(0,BAY,0),(0,0,.4),'beam',((0,0),(3,0),(0,.3)),20)
    # columns and beams
    for x in(-2.2,1.9):
        if d<1 or (stair0-1<d<stair1+1 and x>0): continue
        for r in((x-.14,x+.14,d-.13,d-.108),(x-.14,x+.14,d+.108,d+.13),(x-.011,x+.011,d-.108,d+.108)): box(*r,0,H-.32,'green',1.0,'h+h-',36)
        box(x-.20,x+.20,d-.19,d+.19,0,.03,'green',1.0,'h-'); box(x-.17,x+.17,d-.16,d+.16,.03,.20,'green',1.0,'h-'); box(x-.19,x+.19,d-.18,d+.18,H-.36,H-.32,'green',1.0)
        for h in(.42,.62,2.35,2.5):
            for q in(-.09,.09): box(x+q-.013,x+q+.013,d+.13,d+.142,h-.013,h+.013,'green',1.0,'d-',20); box(x+q-.013,x+q+.013,d-.142,d-.13,h-.013,h+.013,'green',1.0,'d+',20)
    for x in(-2.2,1.9): box(x-.1,x+.1,d,d+BAY,H-.32,H-.29,'beam',1.2,'d+d-'); box(x-.012,x+.012,d,d+BAY,H-.29,H,'beam',1.2,'d+d-h+h-'); box(x-.1,x+.1,d,d+BAY,H-.03,H-.001,'beam',1.2,'d+d-h+')
    if not(stair0-1<d<stair1+1): box(X0,X1,d-.09,d+.09,H-.24,H-.21,'beam',1.2,'x+x-'); box(X0,X1,d-.012,d+.012,H-.21,H,'beam',1.2,'x+x-h+h-')
    # lamps: a housing with a glowing underside
    for x in(-2.78,-1.05,.75,3.0):
        for o in((1.15,3.35) if -2<x<2 else (2.25,)):
            y=d+o
            if x>-2 and x<2 and stair0-1.2<y<stair1+.8: continue
            z=H-.41 if -2<x<2 else H-.33; box(x-.06,x+.06,y-.62,y+.62,z,z+.055,'lamp',1.0,'h+',10); box(x-.085,x+.085,y-.64,y+.64,z+.055,z+.09,'steel',1.0,'',20); z+=.02
            for q in(-.4,.4): tube((x,y+q,z+.07),'h',.012,H-z-.07,'steel',5,12)
# pipes along the ceiling
for x,h,r,m in((.18,2.86,.055,'pipe'),(.34,2.90,.035,'pipe'),(-.35,2.88,.045,'steel'),(2.55,2.83,.075,'pipe'),(3.38,2.92,.05,'steel'),(-1.72,2.90,.04,'pipe'),(-2.9,2.88,.06,'beam')):
    for b in range(NB):
        if stair0-1.2<b*BAY+BAY and b*BAY<stair1+.8 and sx0<x<sx1: continue
        tube((x,b*BAY,h),'d',r,BAY,m,8)
        if r>.05: tube((x,b*BAY+2.0,h),'d',r+.012,.08,m,8,20)
for d,x in((6.2,3.52),(24.1,3.52),(37.6,3.50)): tube((x,d,0),'h',.05,H,'pipe',8)
# hanging signs on rods
for k,(d,x,m) in enumerate(((13.1,-1.15,'sign_up'),(13.1,.72,'sign_down'),(26.6,-1.15,'sign_up'),(26.6,.72,'sign_down'),(40.1,-1.15,'sign_up'),(40.1,.72,'sign_down'))):
    w,hh=1.42,.497; z=2.13; quad((x-w/2,d,z),(w,0,0),(0,0,hh),m,((0,1),(1,0),(0,-1)),60); quad((x+w/2,d+.05,z),(-w,0,0),(0,0,hh),m,((0,1),(1,0),(0,-1)),60); box(x-w/2,x+w/2,d,d+.05,z,z+hh,'dark',1,'d+d-',24)
    for q in(-.5,.5): tube((x+q,d+.025,z+hh),'h',.011,H-z-hh,'steel',5,16)
# posters in frames
for k,d in enumerate((3.4,16.6,21.0,30.2,34.6,43.8)):
    w,hh,z=1.05,1.40,.85; box(X1-.05,X1-.001,d-.05,d+w+.05,z-.05,z+hh+.05,'steel',1,'x+',24); quad((X1-.052,d+w,z),(0,-w,0),(0,0,hh),f'poster_{k%3}',((0,1),(1,0),(0,-1)),50)
# bench, bin
for d in(18.6,):
    for i in range(4): box(X1-.52+i*.12,X1-.42+i*.12,d,d+1.8,.42,.46,'wood',.8)
    for i in range(3): box(X1-.10,X1-.06,d,d+1.8,.55+i*.13,.65+i*.13,'wood',.8)
    for q in(.15,1.6): box(X1-.50,X1-.08,d+q,d+q+.06,0,.42,'dark')
for d,x in((9.9,3.05),(31.9,2.95)): tube((x,d,0),'h',.27,.92,'green',14); tube((x,d,.90),'h',.285,.05,'steel',14); quad((x-.26,d-.26,.90),(.52,0,0),(0,.52,0),'dark',((0,0),(1,0),(0,1)),20)
# train: three cars
for c in range(4):
    d=-7.5+c*18.75; quad((-3.36,d,-.16),(0,18.3,0),(0,0,2.55),'train',((0,1),(1,0),(0,-1)),30); quad((-3.36,d,2.39),(0,18.3,0),(-.55,0,.42),'steel',((0,0),(18,0),(0,1)),16); quad((-3.36,d+18.3,-.16),(-2.9,0,0),(0,0,2.9),'dark',((0,0),(1,0),(0,1)),12); quad((-6.2,d,-.16),(2.84,0,0),(0,0,2.9),'dark',((0,0),(1,0),(0,1)),12); quad((-3.42,d,-.9),(0,18.3,0),(0,0,.75),'dark',((0,0),(6,0),(0,1)),12)
# stairs at the far end, with walls and rails
n=18; run=(stair1-stair0)/n; rise=(H+.35)/n
for i in range(n): quad((sx0,stair0+i*run,i*rise),(sx1-sx0,0,0),(0,0,rise),'stair',((0,0),(2,0),(0,.12)),40); quad((sx0,stair0+i*run,(i+1)*rise),(sx1-sx0,0,0),(0,run,0),'stair',((0,.3),(2,0),(0,.2)),40); box(sx0,sx1,stair0+i*run-.012,stair0+i*run+.03,(i+1)*rise-.012,(i+1)*rise+.004,'strip' if i in(0,n-1) else 'steel',1,'h-',20)
for x in(sx0,sx1): box(x-.06,x+.06,stair0,stair1+.8,0,H+2.2,'ceiling',2.,'h-h+',26); tube((x+(.10 if x<0 else -.10),stair0+.2,.9),'d',.022,.05,'steel',6)
quad((sx0,stair1+.8,H),(sx1-sx0,0,0),(0,0,2.2),'ceiling',((0,0),(1,0),(0,1)),24); quad((sx0,stair1+.8,H+2.2),(sx1-sx0,0,0),(0,-(stair1-stair0+1.8),0),'lamp',((0,0),(1,0),(0,1)),6); quad((sx0,stair0-1.0,H),(0,0,2.2),(sx1-sx0,0,0),'ceiling',((0,0),(1,0),(0,1)),20)
quad((-7.3,L,-1.15),(X1+7.3,0,0),(0,0,5),'dark',((0,0),(3,0),(0,1)),14); quad((X1,0,-1.15),(-(X1+7.3),0,0),(0,0,5),'dark',((0,0),(3,0),(0,1)),14)
GLOW = {'lamp': ((1, .95, .86), 22), 'train': (None, 0)}
PX, PY, PZ = (-2.7, 1.45, 5), (.75, 1.5, 41), (.25, .75, 3)
sc = start(SPP); R.pack(2048); o, img = add_room(sc, 'platform', R, TEX, GLOW, {}, True); bake(sc, o, SPP); P, pi = add_probes(sc, PX, PY, PZ); bake(sc, P, SPP * 2); write(OUT + '/platform.room', R, finish(R, img), (probe_values(pi, PX, PY, PZ), PX, PY, PZ))
