#!/usr/bin/env python3
"""map.png: a clean subway map. floors.png: ten panels, one per floor."""
import json, math
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

D=Path(__file__).parent; data=json.loads((D/"underground.json").read_text())
st=data["stations"]; by={s["id"]:s for s in st}
def font(n,b=False):
    return ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc",n,index=1 if b else 0)
def smooth(pts,loop=False,rounds=3):
    for _ in range(rounds):
        out=[] if loop else [pts[0]]
        seq=list(zip(pts,pts[1:]+([pts[0]] if loop else [])))
        for p,q in seq:
            out.append((p[0]*.75+q[0]*.25,p[1]*.75+q[1]*.25))
            out.append((p[0]*.25+q[0]*.75,p[1]*.25+q[1]*.75))
        if not loop: out.append(pts[-1])
        pts=out
    return pts+([pts[0]] if loop else [])

# ---------- map.png ----------
W,H=1900,1400; img=Image.new("RGB",(W,H),(250,249,245)); dr=ImageDraw.Draw(img)
dr.text((80,48),"One underground city",font=font(48,True),fill=(22,22,22))
dr.text((80,106),"237 stations  ·  16 lines plus 4 shared-letter services  ·  10 floors  ·  big halls named",font=font(23),fill=(95,95,95))
def xy(s): return (760+s["x"]*1.02, 770-s["y"]*1.02)
# white casing first, so crossings read as one line passing under another
for width in (13,7):
    for l in [l for l in data["lines"] if not l.get("service")]:
        pts=smooth([xy(by[i]) for i in l["stations"]],l.get("loop",False))
        dr.line(pts,fill=(250,249,245) if width==13 else l["color"],width=width,joint="curve")
for s in st:
    if s["size"]=="big hall": continue
    x,y=xy(s); r=5
    dr.ellipse([x-r,y-r,x+r,y+r],fill="white",outline=(70,70,70),width=2)
placed=[]
for s in [s for s in st if s["size"]=="big hall"]:
    x,y=xy(s); r=11
    dr.ellipse([x-r,y-r,x+r,y+r],fill="white",outline=(20,20,20),width=4)
    f=font(25,True); w=dr.textlength(s.get("name_en",s["name"]),font=f)
    # first label spot that clears the labels already placed
    for dx,dy in [(18,-14),(-w-18,-14),(18,8),(-w-18,8),(-w/2,-44),(-w/2,18),(22,-38),(-w-22,-38)]:
        box=(x+dx-4,y+dy-3,x+dx+w+4,y+dy+32)
        if not any(box[0]<b[2] and box[2]>b[0] and box[1]<b[3] and box[3]>b[1] for b in placed): break
    placed.append(box)
    dr.text((box[0]+4,box[1]+3),s.get("name_en",s["name"]),font=f,fill=(20,20,20),stroke_width=5,stroke_fill=(250,249,245))
lx=1560; dr.text((lx,180),"Lines",font=font(29,True),fill=(22,22,22))
for i,l in enumerate(data["lines"]):
    y=238+i*56; sym=l["symbol"]["text"]
    dr.ellipse([lx,y-19,lx+38,y+19],fill=l["color"])
    f=font(22,True); w=dr.textlength(sym,font=f)
    dr.text((lx+19-w/2,y-14),sym,font=f,fill="white")
    floors=sorted({by[s]["floor"] for s in l["stations"]})
    dr.text((lx+54,y-13),f"floor {floors[0]}" + (f" to {floors[-1]}" if len(floors)>1 else "") + ("  loop" if l.get("loop") else "  express" if l.get("express") else "  branch" if l.get("service") else ""),font=font(20),fill=(60,60,60))
img.save(D/"map.png")

# ---------- floors.png ----------
palette={a["id"]:a["palette"][0] for a in data["areas"]}
# areas whose first color is white need their second
for a in data["areas"]:
    if palette[a["id"]].upper() in ("#FFFFFF","#F8FAFC","#E7E5E4"): palette[a["id"]]=a["palette"][1]
W,H=1900,1250; img=Image.new("RGB",(W,H),(250,249,245)); dr=ImageDraw.Draw(img)
dr.text((70,42),"Ten floors",font=font(46,True),fill=(22,22,22))
dr.text((70,98),"Floor 0 sits just under the street. Stations are colored by area, lines show where they run on that floor.",font=font(21),fill=(95,95,95))
for floor in range(10):
    col,row=floor%5,floor//5; ox,oy=70+col*365,170+row*470
    dr.rounded_rectangle([ox,oy,ox+340,oy+410],radius=18,fill="white",outline=(215,212,204),width=2)
    here=[s for s in st if s["floor"]==floor]
    dr.text((ox+18,oy+14),f"Floor {floor}",font=font(25,True),fill=(22,22,22))
    dr.text((ox+250,oy+18),f"{len(here)} stops",font=font(18),fill=(130,130,130))
    def pxy(s,ox=ox,oy=oy): return (ox+170+s["x"]*0.24, oy+235-s["y"]*0.24)
    for l in [l for l in data["lines"] if not l.get("service")]:
        ids=l["stations"]; seq=list(zip(ids,ids[1:]))+([(ids[-1],ids[0])] if l.get("loop") else [])
        for a,b in seq:
            if by[a]["floor"]==floor or by[b]["floor"]==floor:
                dr.line([pxy(by[a]),pxy(by[b])],fill=l["color"],width=4)
    for s in here:
        x,y=pxy(s); r=8 if s["size"]=="big hall" else 5
        dr.ellipse([x-r,y-r,x+r,y+r],fill=palette[s["area"]],outline="white",width=2)
y=1145; x=70
for a in data["areas"]:
    label=a["inspired_by"]
    dr.ellipse([x,y,x+16,y+16],fill=palette[a["id"]])
    dr.text((x+22,y-2),label,font=font(18),fill=(60,60,60))
    x+=28+dr.textlength(label,font=font(18))+26
img.save(D/"floors.png")
print("drew map.png and floors.png")
