#!/usr/bin/env python3
"""The map, built lines first so the rules hold by construction.

16 lines cross a square of about 1.4 km: 11 run edge to edge with one or two
gentle bends, 3 are loops, 2 are short branches. Each line changes floor by
one, at most once on its own. Where curves cross at the same or a neighboring
floor, that crossing becomes a shared big hall. The other stations sit along
each curve at even steps, and the step size is what sets the count to 237.
Runs in a couple of seconds. No searching for a lucky seed.
"""
import json, math, random, itertools
from pathlib import Path

OUT = Path(__file__).parent
R = random.Random(20261225)

# kind, geometry (cubic curve controls, or ellipse), floor at the start, floor at the end
LINE_DEFS = [
 ("edge",[(-650,-420),(-250,-350),(150,-430),(650,-300)],0,1),
 ("edge",[(-650,-120),(-200,-60),(200,-150),(650,-40)],4,5),
 ("edge",[(-650,140),(-180,80),(220,170),(650,90)],2,3),
 ("edge",[(-650,420),(-220,350),(180,430),(650,330)],7,8),
 ("edge",[(-460,-650),(-380,-200),(-470,200),(-360,650)],5,4),
 ("edge",[(-150,-650),(-80,-180),(-170,180),(-60,650)],3,2),
 ("edge",[(150,-650),(220,-150),(130,200),(240,650)],5,6),
 ("edge",[(460,-650),(380,-180),(470,180),(380,650)],8,9),
 ("edge",[(-650,-620),(-250,-250),(180,80),(620,650)],3,4),
 ("edge",[(-620,650),(-220,220),(160,-120),(650,-560)],5,4),
 ("edge",[(-650,20),(-260,260),(120,300),(650,560)],9,8),
 ("loop",(-80,40,380,260,-12),3,3),
 ("loop",(140,-60,300,380,15),6,6),
 ("loop",(0,0,560,420,5),7,7),
 ("branch",[(-60,-40),(180,-260),(430,-380),(650,-620)],1,0),
 ("branch",[(60,60),(-160,280),(-400,430),(-650,600)],8,9),
]
COLORS=["#E11D48","#2563EB","#16A34A","#F97316","#7C3AED","#0F766E","#DB2777","#B45309",
        "#0EA5E9","#65A30D","#333333","#1E3A8A","#9333EA","#0E7490","#D97706","#4D7C0F"]
SYMS=list("ABCDEFGHJKLMNPQR")
SHAPES=["circle","ring","square","diamond"]

def curve(line, n=320):
    kind, g, _, _ = line
    if kind == "loop":
        cx,cy,rx,ry,deg = g; a = math.radians(deg); pts=[]
        for i in range(n):
            t=2*math.pi*i/n; x,y=rx*math.cos(t),ry*math.sin(t)
            pts.append((cx+x*math.cos(a)-y*math.sin(a), cy+x*math.sin(a)+y*math.cos(a)))
        return pts
    a,b,c,d = g
    return [tuple((1-t)**3*a[i]+3*(1-t)**2*t*b[i]+3*(1-t)*t*t*c[i]+t**3*d[i] for i in range(2))
            for t in [i/(n-1) for i in range(n)]]

CURVES=[[(x*0.76,y*0.76) for x,y in curve(l)] for l in LINE_DEFS]  # 1.2 km across: a straight 1.4 km version already ran 6.5 minutes median
ARCS=[]
for i,pts in enumerate(CURVES):
    seq=pts[1:]+([pts[0]] if LINE_DEFS[i][0]=="loop" else [])
    a=[0.0]
    for p,q in zip(pts,seq): a.append(a[-1]+math.hypot(q[0]-p[0],q[1]-p[1]))
    ARCS.append(a)

def floor_of(i, arc):
    _,_,f0,f1=LINE_DEFS[i]
    return f0 if arc < ARCS[i][-1]/2 else f1

def point_at(i, arc):
    pts, a = CURVES[i], ARCS[i]
    arc = arc % a[-1] if LINE_DEFS[i][0]=="loop" else max(0.0,min(a[-1],arc))
    k = next((k for k in range(len(a)-1) if a[k+1]>=arc), len(a)-2)
    t = 0 if a[k+1]==a[k] else (arc-a[k])/(a[k+1]-a[k])
    p,q = pts[k], pts[(k+1)%len(pts)]
    return (p[0]+(q[0]-p[0])*t, p[1]+(q[1]-p[1])*t)

# ---- big halls where curves cross ----
def crossings():
    found=[]
    for i,j in itertools.combinations(range(16),2):
        for a in range(len(CURVES[i])-(0 if LINE_DEFS[i][0]=="loop" else 1)):
            p,p2=CURVES[i][a],CURVES[i][(a+1)%len(CURVES[i])]
            for b in range(len(CURVES[j])-(0 if LINE_DEFS[j][0]=="loop" else 1)):
                q=CURVES[j][b]
                if abs(p[0]-q[0])>10 or abs(p[1]-q[1])>10: continue
                q2=CURVES[j][(b+1)%len(CURVES[j])]
                r=(p2[0]-p[0],p2[1]-p[1]); s=(q2[0]-q[0],q2[1]-q[1])
                den=r[0]*s[1]-r[1]*s[0]
                if abs(den)<1e-9: continue
                t=((q[0]-p[0])*s[1]-(q[1]-p[1])*s[0])/den
                u=((q[0]-p[0])*r[1]-(q[1]-p[1])*r[0])/den
                if 0<=t<1 and 0<=u<1:
                    ai=ARCS[i][a]+t*(ARCS[i][a+1]-ARCS[i][a]); aj=ARCS[j][b]+u*(ARCS[j][b+1]-ARCS[j][b])
                    c=(i,j,ai,aj,(p[0]+t*r[0],p[1]+t*r[1]))
                    if not any(c[:2]==o[:2] and abs(c[2]-o[2])<40 for o in found): found.append(c)
    return found

halls=[]; hall_arcs={i:[] for i in range(16)}
cands=[]
for i,j,ai,aj,pt in crossings():
    fi,fj=floor_of(i,ai),floor_of(j,aj)
    if abs(fi-fj)>1: continue
    # keep halls clear of line ends and of a line's own floor change
    ok=True
    for k,arc in ((i,ai),(j,aj)):
        if LINE_DEFS[k][0]!="loop" and (arc<150 or arc>ARCS[k][-1]-150): ok=False
        if LINE_DEFS[k][2]!=LINE_DEFS[k][3] and abs(arc-ARCS[k][-1]/2)<130: ok=False
    if ok: cands.append((abs(fi-fj),i,j,ai,aj,pt,fi))
cands.sort(key=lambda c:(c[0],c[1],c[2]))
for diff,i,j,ai,aj,pt,fi in cands:
    if any(abs(ai-a)<260 for a in hall_arcs[i]) or any(abs(aj-a)<260 for a in hall_arcs[j]): continue
    if any(math.hypot(pt[0]-h[2][0],pt[1]-h[2][1])<155 for h in halls): continue
    hid=len(halls); halls.append(((i,ai),(j,aj),pt,fi))
    hall_arcs[i].append(ai); hall_arcs[j].append(aj)

# ---- stops at even steps; the step size sets the count ----
# intervals between fixed points (halls, plus ends on open lines)
intervals=[]  # (line, arc0, arc1, hall0 or None, hall1 or None)
for i in range(16):
    fixed=[]
    for h,((a,aa),(b,ab),pt,fl) in enumerate(halls):
        if a==i: fixed.append((aa,h))
        if b==i: fixed.append((ab,h))
    fixed.sort()
    if LINE_DEFS[i][0]=="loop":
        for k in range(len(fixed)):
            a0,h0=fixed[k]; a1,h1=fixed[(k+1)%len(fixed)]
            if a1<=a0: a1+=ARCS[i][-1]
            intervals.append([i,a0,a1,h0,h1,1])
    else:
        fixed=[(0.0,None)]+fixed+[(ARCS[i][-1],None)]
        for (a0,h0),(a1,h1) in zip(fixed,fixed[1:]): intervals.append([i,a0,a1,h0,h1,1])

def set_segments(step):
    for iv in intervals:
        length=iv[2]-iv[1]
        iv[5]=max(1,round(length/step))
        while length/iv[5]>170: iv[5]+=1
        while iv[5]>1 and length/iv[5]<70: iv[5]-=1
def station_count():
    n=len(halls)
    for i,a0,a1,h0,h1,seg in intervals:
        n+=seg-1
        n+=(h0 is None)+(h1 is None and LINE_DEFS[i][0]!="loop")
    return n
best=min([80+0.5*k for k in range(160)], key=lambda s:(set_segments(s),abs(station_count()-237))[1])
set_segments(best)
# nudge the widest or tightest intervals if the step alone cannot land on 237
while station_count()<237:
    iv=max((iv for iv in intervals if (iv[2]-iv[1])/(iv[5]+1)>=70), key=lambda iv:(iv[2]-iv[1])/iv[5]); iv[5]+=1
while station_count()>237:
    iv=min((iv for iv in intervals if iv[5]>1 and (iv[2]-iv[1])/(iv[5]-1)<=170), key=lambda iv:(iv[2]-iv[1])/iv[5]); iv[5]-=1
print(f"halls {len(halls)}, step {best} m, stations {station_count()}")
AREAS = [
 ("new_york","New York",["#14532D","#E8DFC8","#1F2937","#B45309","#7C2D12"],["white tile","green steel columns","mosaic tablets","dark concrete"],"black boards, white words, colored letter bullets","weaves around columns, weak lanes, buskers at forks",["brake squeal","fans","turnstiles","drummer"],"right","English"),
 ("montreal","Montreal",["#F97316","#2563EB","#FACC15","#16A34A","#F5F0E6"],["bold concrete","glazed tile circles","glass","murals"],"French first, big line colors, one artwork per hall","winter coats, steady indoor streams",["rubber tire hum","three note chime","cafe noise"],"right","French"),
 ("tokyo","Tokyo",["#E11D48","#2563EB","#FACC15","#9CA3AF","#FFFFFF"],["white tile","stainless steel","pale floors","yellow tactile paving"],"line letter and station number, numbered exits, ads everywhere","door queues, fast streams",["departure melodies","announcements","gate beeps"],"left","Japanese"),
 ("london","London",["#DC2626","#F3E5CF","#1E3A8A","#374151","#B91C1C"],["curved cream tile","brick vaults","colored tile bands"],"plain line and direction boards, way out signs","platforms several deep",["draft before trains","rumble","station calls"],"right","English"),
 ("paris","Paris",["#1D4ED8","#F8FAFC","#0F766E","#D6C7A8","#7F1D1D"],["beveled white tile","blue enamel plates","vaulted ceilings"],"directions named by last stop, sortie and correspondance","close moving crowds, corner cutting",["accordion","echoing tile","rubber tires"],"right","French"),
 ("osaka","Osaka",["#7C3AED","#DB2777","#FACC15","#334155","#FFFFFF"],["department store polish","older tile","white basements"],"stations, stores and exits signed with equal confidence","mall shoppers crossing commuters",["store music","train melodies","announcements"],"right","Japanese"),
 ("seoul","Seoul",["#00A84D","#0052A4","#EF7C1C","#F5F5F5","#334155"],["bright tile","glass screen doors","wide concourses","stone floors"],"numbered lines and exits, Korean and English everywhere","fast, orderly, phones up",["door chimes","announcements","gate beeps"],"right","Korean"),
 ("rome","Rome",["#B45309","#7F1D1D","#E8DFC8","#14532D","#374151"],["travertine","mosaic","worn stone","warm tunnel tile"],"simple Italian boards, red and blue lines","unhurried until a train arrives",["echoing halls","scooters above","announcements"],"right","Italian"),
 ("san_francisco","San Francisco",["#BF0D3E","#F2A900","#1E3A8A","#E8DFC8","#374151"],["concrete vaults","tile","open-air street platforms"],"plain English boards, line letters","commuters mixed with hills and bikes",["fog","cable hum","brakes"],"right","English"),
 ("mexico_city","Mexico City",["#EC4899","#F97316","#A16207","#15803D","#FEF3C7"],["pink tile","stone","murals","warm concrete"],"a picture for every station plus its name","dense rush crowds, vendors, marked waiting areas",["vendors","braking","crowd voices"],"right","Spanish"),
 ("stockholm","Stockholm",["#1D4ED8","#DC2626","#65A30D","#B45309","#292524"],["painted bedrock","sprayed concrete","rough cave ceilings"],"calm consistent boards, art does the locating","thin crowds, long personal distance",["footsteps","distant trains","quiet announcements"],"right","Swedish"),
 ("hong_kong","Hong Kong",["#0EA5E9","#DB2777","#16A34A","#F59E0B","#111827"],["bright mosaic","polished stone","huge brush calligraphy"],"bilingual boards repeated through long passages","platform door queues, very fast",["door chimes","air conditioning","announcements"],"right","Chinese"),
]
def _n(text):
    return [tuple(p.split("|")) if "|" in p else (p,p) for p in text.strip().split(", ")]
CITY_NAMES={
"new_york":_n("Astoria, Harlem, Chelsea, Tribeca, SoHo, Midtown, Gramercy, Murray Hill, Inwood, Washington Heights, Morningside, East Harlem, Yorkville, Lenox Hill, Kips Bay, Flatiron, Greenwich Village, West Village, East Village, Lower East Side, Battery Park, Brooklyn Heights, DUMBO, Fort Greene, Park Slope, Williamsburg, Greenpoint, Bushwick, Bed-Stuy, Crown Heights, Prospect Heights, Sunset Park, Bay Ridge, Jackson Heights, Flushing, Forest Hills, Sunnyside, Long Island City, Riverdale, Fordham, Mott Haven, Highbridge, Kingsbridge, Norwood, Harlem Heights, Hudson Yards, NoMad, Turtle Bay, Sutton Place"),
"montreal":_n("Plateau, Mile End, Outremont, Rosemont, Hochelaga, Verdun, Saint-Henri, Griffintown, Centre-ville|Downtown, Vieux-Montréal|Old Montreal, Ville-Marie, Westmount, Notre-Dame-de-Grâce, Côte-des-Neiges, Snowdon, Saint-Laurent, Ahuntsic, Cartierville, Villeray, Parc-Extension, Petite-Italie|Little Italy, Jean-Talon, Beaubien, Pointe-Saint-Charles, Lachine, LaSalle, Côte-Saint-Paul, Tétreaultville, Mercier, Anjou, Saint-Léonard, Rivière-des-Prairies, Saint-Michel, Angus, Mile-Ex"),
"tokyo":_n("新宿|Shinjuku, 渋谷|Shibuya, 池袋|Ikebukuro, 銀座|Ginza, 丸の内|Marunouchi, 日本橋|Nihonbashi, 神田|Kanda, 秋葉原|Akihabara, 上野|Ueno, 浅草|Asakusa, 両国|Ryogoku, 錦糸町|Kinshicho, 豊洲|Toyosu, お台場|Odaiba, 品川|Shinagawa, 田町|Tamachi, 浜松町|Hamamatsucho, 新橋|Shimbashi, 有楽町|Yurakucho, 日比谷|Hibiya, 赤坂|Akasaka, 六本木|Roppongi, 麻布|Azabu, 恵比寿|Ebisu, 目黒|Meguro, 五反田|Gotanda, 大崎|Osaki, 原宿|Harajuku, 代々木|Yoyogi, 新大久保|Shin-Okubo, 高田馬場|Takadanobaba, 目白|Mejiro, 大塚|Otsuka, 巣鴨|Sugamo, 駒込|Komagome, 田端|Tabata, 日暮里|Nippori, 神楽坂|Kagurazaka, 飯田橋|Iidabashi, 四ツ谷|Yotsuya"),
"london":_n("Camden, Islington, Hackney, Dalston, Shoreditch, Clerkenwell, Farringdon, Holborn, Fitzrovia, Marylebone, Mayfair, Belgravia, Pimlico, Kensington, Notting Hill, Paddington, Bayswater, Hammersmith, Fulham, Putney, Clapham, Brixton, Peckham, Dulwich, Bermondsey, Rotherhithe, Greenwich, Deptford, Lewisham, Stratford, Bow, Bethnal Green, Whitechapel, Stepney, Hampstead, Highgate, Crouch End, Muswell Hill, Finchley, Kilburn, Maida Vale, Swiss Cottage, West Hampstead, Kentish Town"),
"paris":_n("Le Marais, Bastille, Belleville, Ménilmontant, Montmartre, Pigalle, Batignolles, Saint-Germain, Quartier latin|Latin Quarter, Odéon, Châtelet, Les Halles, Palais Royal, Opéra, Grands Boulevards, République, Oberkampf, Père Lachaise, Nation, Bercy, Gare de Lyon, Austerlitz, Jardin des Plantes|Botanical Garden, Mouffetard, Gobelins, Denfert, Montparnasse, Invalides, Champ de Mars, Trocadéro, Passy, Auteuil, Neuilly, Levallois, Saint-Denis, Buttes-Chaumont"),
"osaka":_n("梅田|Umeda, 難波|Namba, 心斎橋|Shinsaibashi, 道頓堀|Dotonbori, 天王寺|Tennoji, 新世界|Shinsekai, 黒門|Kuromon, 谷町|Tanimachi, 大阪城|Osaka Castle, 京橋|Kyobashi, 鶴橋|Tsuruhashi, 今里|Imazato, 福島|Fukushima, 野田|Noda, 西九条|Nishikujo, 弁天町|Bentencho, 大正|Taisho, 芦原橋|Ashiharabashi, 今宮|Imamiya, 新今宮|Shin-Imamiya, 動物園前|Dobutsuen-mae, 昭和町|Showacho, 西田辺|Nishitanabe, 長居|Nagai, 鶴ヶ丘|Tsurugaoka, 阿倍野|Abeno, 文の里|Fuminosato, 田辺|Tanabe, 駒川|Komagawa, 守口|Moriguchi, 吹田|Suita, 豊中|Toyonaka, 池田|Ikeda, 箕面|Minoh, 堺|Sakai, 岸和田|Kishiwada, 東大阪|Higashiosaka, 八尾|Yao, 松原|Matsubara, 藤井寺|Fujiidera, 羽曳野|Habikino, 富田林|Tondabayashi, 河内長野|Kawachinagano, 泉佐野|Izumisano, 貝塚|Kaizuka, 泉大津|Izumiotsu, 和泉|Izumi, 高石|Takaishi, 忠岡|Tadaoka"),
"seoul":_n("강남|Gangnam, 홍대|Hongdae, 명동|Myeongdong, 이태원|Itaewon, 종로|Jongno, 인사동|Insadong, 북촌|Bukchon, 삼청동|Samcheong-dong, 광화문|Gwanghwamun, 을지로|Euljiro, 동대문|Dongdaemun, 혜화|Hyehwa, 성수|Seongsu, 건대|Kondae, 잠실|Jamsil, 송파|Songpa, 서초|Seocho, 압구정|Apgujeong, 청담|Cheongdam, 삼성|Samseong, 선릉|Seolleung, 역삼|Yeoksam, 교대|Gyodae, 사당|Sadang, 관악|Gwanak, 신림|Sillim, 구로|Guro, 영등포|Yeongdeungpo, 여의도|Yeouido, 마포|Mapo, 공덕|Gongdeok, 합정|Hapjeong, 망원|Mangwon, 연남|Yeonnam, 신촌|Sinchon, 아현|Ahyeon, 충정로|Chungjeongno"),
"rome":_n("Trastevere, Testaccio, Monti, Esquilino, San Lorenzo, Pigneto, Garbatella, Ostiense, Aventino, Celio, Prati, Borgo, Flaminio, Parioli, Salario, Nomentano, Trieste, Monte Sacro, San Giovanni, Appio, Tuscolano, Cinecittà, Centocelle, Prenestino, Tiburtino, Pietralata, Aurelio, Balduina, Monte Mario, Trionfale, Della Vittoria, Campo de' Fiori, Ponte, Regola, Sant'Eustachio"),
"san_francisco":_n("Mission, Castro, Hayes Valley, SoMa, Embarcadero, North Beach, Chinatown, Nob Hill, Russian Hill, Marina, Cow Hollow, Pacific Heights, Japantown, Fillmore, Alamo Square, Haight-Ashbury, Cole Valley, Inner Sunset, Outer Sunset, Inner Richmond, Outer Richmond, Sea Cliff, Presidio, Fort Mason, Telegraph Hill, Jackson Square, Union Square, Tenderloin, Civic Center, Dogpatch, Potrero Hill, Bernal Heights, Noe Valley, Glen Park, Diamond Heights, Twin Peaks, West Portal, Stonestown, Ingleside, Excelsior, Bayview, Hunters Point"),
"mexico_city":_n("Zócalo, Centro Histórico|Historic Center, Roma, Condesa, Coyoacán, Polanco, Chapultepec, Zona Rosa, Juárez, Cuauhtémoc, Doctores, Obrera, Roma Sur, Narvarte, Del Valle, Mixcoac, San Pedro de los Pinos, Tacubaya, San Miguel Chapultepec, Escandón, Hipódromo, Santa María la Ribera, San Rafael, Tabacalera, Guerrero, Tlatelolco, La Villa, Lindavista, Azcapotzalco, Tacuba"),
"stockholm":_n("Gamla stan|Old Town, Norrmalm, Östermalm, Vasastan, Kungsholmen, Södermalm, Djurgården, Skeppsholmen, Riddarholmen, Hammarby, Årsta, Liljeholmen, Bromma, Vällingby, Hässelby, Kista, Solna, Sundbyberg, Danderyd, Mörby, Tekniska högskolan|University of Technology, Universitetet|The University, Stadion|Stadium, Karlaplan, Fridhemsplan, Thorildsplan, Alvik"),
"hong_kong":_n("中環|Central, 上環|Sheung Wan, 西營盤|Sai Ying Pun, 堅尼地城|Kennedy Town, 灣仔|Wan Chai, 銅鑼灣|Causeway Bay, 天后|Tin Hau, 炮台山|Fortress Hill, 北角|North Point, 鰂魚涌|Quarry Bay, 太古|Tai Koo, 西灣河|Sai Wan Ho, 筲箕灣|Shau Kei Wan, 柴灣|Chai Wan, 尖沙咀|Tsim Sha Tsui, 佐敦|Jordan, 油麻地|Yau Ma Tei, 旺角|Mong Kok, 太子|Prince Edward, 深水埗|Sham Shui Po, 長沙灣|Cheung Sha Wan, 荔枝角|Lai Chi Kok, 美孚|Mei Foo, 荃灣|Tsuen Wan, 葵芳|Kwai Fong, 青衣|Tsing Yi, 東涌|Tung Chung, 沙田|Sha Tin, 大圍|Tai Wai, 九龍塘|Kowloon Tong, 樂富|Lok Fu, 黃大仙|Wong Tai Sin, 觀塘|Kwun Tong, 藍田|Lam Tin, 油塘|Yau Tong"),
}

# ---- stations and lines from the intervals ----
stations=[]; hall_station={}
def new_station(x,y,floor):
    s={"id":f"s{len(stations):03d}","name":"","area":"","floor":floor,
       "x":round(x),"y":round(y),"size":"small","line_ids":[]}
    stations.append(s); return s
for h,((a,aa),(b,ab),pt,fl) in enumerate(halls):
    hall_station[h]=new_station(pt[0],pt[1],fl)
line_stops={i:[] for i in range(16)}
for i,a0,a1,h0,h1,seg in intervals:
    if h0 is None: line_stops[i].append(new_station(*point_at(i,a0),floor_of(i,a0)))
    else: line_stops[i].append(hall_station[h0])
    for k in range(1,seg):
        arc=a0+(a1-a0)*k/seg
        line_stops[i].append(new_station(*point_at(i,arc),floor_of(i,arc % ARCS[i][-1])))
    if LINE_DEFS[i][0]!="loop" and h1 is None and a1>=ARCS[i][-1]:
        line_stops[i].append(new_station(*point_at(i,a1),floor_of(i,a1-1)))
assert len(stations)==237,len(stations)
# Areas: 10 seeds, floor counts as distance, then islands get smoothed away
SEEDS=[("new_york",-330,-90,3,38),("montreal",-300,220,1,18),("tokyo",340,0,3,24),("london",-260,180,8,22),("paris",220,-320,7,18),("osaka",-160,20,5,20),("seoul",340,220,6,20),("rome",-220,-300,6,14),("san_francisco",220,280,1,16),("mexico_city",20,-340,4,16),("stockholm",-20,300,9,13),("hong_kong",140,-80,8,18)]
# nearest seed wins, with each seed's pull eased until cities keep their sizes
_bias={z[0]:0.0 for z in SEEDS}
for _ in range(300):
    for s in stations:
        s["area"]=min(SEEDS,key=lambda z:math.hypot(s["x"]-z[1],s["y"]-z[2])+abs(s["floor"]-z[3])*260+_bias[z[0]])[0]
    for z in SEEDS:
        _bias[z[0]]+=(sum(s["area"]==z[0] for s in stations)-z[4])*3
lines=[]
for i in range(16):
    ids=[s["id"] for s in line_stops[i]]
    lines.append({"id":f"line_{SYMS[i].lower()}","name":SYMS[i]+" line","color":COLORS[i],
                  "symbol":{"text":SYMS[i],"ring_shape":SHAPES[i%4],"stripe":["solid","double","dashed","dotted","chevron","wavy"][i%6]},"direction_names":[],"stations":ids,
                  **({"loop":True} if LINE_DEFS[i][0]=="loop" else {})})
by={s["id"]:s for s in stations}
for l in lines:
    for i in l["stations"]: by[i]["line_ids"].append(l["id"])

# four services that share a color and a letter with another train
def _byid(lid): return next(l for l in lines if l["id"]==lid)
def _service(base,suffix,stations,stripe,ring,express=False,skipped=None):
    b=_byid(base)
    l={"id":base+suffix,"name":b["name"]+(" express" if express else " branch"),"color":b["color"],
       "symbol":{"text":b["symbol"]["text"],"ring_shape":ring,"stripe":stripe},"direction_names":[],
       "stations":stations,"service":True}
    if express: l["express"]=True; l["skipped_stations"]=skipped or []
    lines.append(l); return l
for base in ("line_b","line_j"):
    ids=_byid(base)["stations"]; keep=ids[::2]
    if keep[-1]!=ids[-1]: keep.append(ids[-1])
    _service(base,"_express",keep,"double" if base=="line_b" else "chevron","diamond",True,[i for i in ids if i not in keep])
_d,_l=_byid("line_d"),_byid("line_l"); _h=next(i for i in _d["stations"] if i in _l["stations"])
_service("line_d","_branch",_d["stations"][:_d["stations"].index(_h)+1]+_l["stations"][_l["stations"].index(_h)+1:],"wavy","ring")
_e,_k=_byid("line_e"),_byid("line_k"); _h=next(i for i in _e["stations"] if i in _k["stations"])
_service("line_e","_branch",_e["stations"][:_e["stations"].index(_h)+1]+_k["stations"][_k["stations"].index(_h)-1::-1],"dotted","square")
for l in lines:
    if l.get("service"):
        for i in l["stations"]:
            if l["id"] not in by[i]["line_ids"]: by[i]["line_ids"].append(l["id"])

# ---- tunnels ----
edges={}
def degree():
    d={s["id"]:0 for s in stations}
    for a,b in edges: d[a]+=1; d[b]+=1
    return d
def add(a,b,kind=None,hidden=False):
    key=tuple(sorted((a,b)))
    if a==b or key in edges: return False
    A,B=by[a],by[b]; h=math.hypot(A["x"]-B["x"],A["y"]-B["y"]); df=abs(A["floor"]-B["floor"])
    length=max(60,round(h*1.08+df*20))
    if length>250: return False
    if kind is None:
        if df>=2: kind="spiral stairs" if hidden else "escalator"
        elif df==1: kind=R.choice(["stairs","escalator","ramp"])
        elif A["area"] in ("montreal","osaka","seoul") and R.random()<.4: kind="shopping arcade"
        elif length>150 and R.random()<.4: kind="moving walkway"
        else: kind="old tunnel" if hidden else "corridor"
    edges[key]={"from":key[0],"to":key[1],"length_m":length,"floors_changed":df,"kind":kind,"hidden":hidden}
    return True
for l in lines:
    if l.get("service"): continue  # its trunk already has the tunnels
    ids=l["stations"]
    pairs=list(zip(ids,ids[1:]))+([(ids[-1],ids[0])] if l.get("loop") else [])
    for a,b in pairs: add(a,b)
for l in lines:
    if l.get("loop") or l.get("service"): continue
    for sid in (l["stations"][0],l["stations"][-1]):
        s=by[sid]
        cands=sorted((math.hypot(s["x"]-o["x"],s["y"]-o["y"])+abs(s["floor"]-o["floor"])*30,o["id"]) for o in stations if o["id"]!=sid)
        any(add(sid,o) for _,o in cands if degree()[o]<6)
# each station to its nearest one or two stations on other lines
for s in stations:
    cands=[]
    for o in stations:
        if o["id"]==s["id"] or set(o["line_ids"])&set(s["line_ids"]): continue
        h=math.hypot(s["x"]-o["x"],s["y"]-o["y"])
        if h<=215 and abs(s["floor"]-o["floor"])<=3: cands.append((h+abs(s["floor"]-o["floor"])*30,o["id"]))
    cands.sort(); made=0
    for score,oid in cands:
        if made>=2: break
        d=degree()
        if made>=1 and (d[s["id"]]>=5 or score>150): break
        if d[s["id"]]<6 and d[oid]<6 and add(s["id"],oid): made+=1
for l,m in itertools.combinations([l for l in lines if not l.get("service")],2):
    cands=sorted((math.hypot(by[a]["x"]-by[b]["x"],by[a]["y"]-by[b]["y"]),a,b) for a in l["stations"] for b in m["stations"] if a!=b)
    made=0
    for h,a,b in cands:
        if h>170 or made>=3: break
        if degree()[a]<6 and degree()[b]<6 and add(a,b,kind="escalator" if abs(by[a]["floor"]-by[b]["floor"]) else "corridor"): made+=1
# hidden old tunnels last
hid=0
pairs=sorted((math.hypot(A["x"]-B["x"],A["y"]-B["y"]),A["id"],B["id"]) for i,A in enumerate(stations) for B in stations[i+1:]
             if 90<math.hypot(A["x"]-B["x"],A["y"]-B["y"])<210 and abs(A["floor"]-B["floor"])<=2)
for h,a,b in pairs:
    if hid>=16: break
    d=degree()
    if d[a]<6 and d[b]<6 and R.random()<0.30 and add(a,b,hidden=True): hid+=1
# fix exits directly: line ends and anyone short get their nearest reachable station
for s in stations:
    while degree()[s["id"]]<2:
        cands=sorted((math.hypot(s["x"]-o["x"],s["y"]-o["y"])+abs(s["floor"]-o["floor"])*30,o["id"])
                     for o in stations if o["id"]!=s["id"])
        if not any(add(s["id"],o) for _,o in cands if degree()[o]<6):
            for l in lines:  # far line end: bypass corridor past its neighbor
                seq=l["stations"][2:] if s["id"]==l["stations"][0] else l["stations"][-3::-1] if s["id"]==l["stations"][-1] else []
                any(add(s["id"],o,kind="old tunnel") for o in seq if degree()[o]<6)
            break

# a few existing long links are the secret shortcuts, unsigned in the game
_line_pairs={tuple(sorted((a,b))) for l in lines for a,b in zip(l["stations"],l["stations"][1:])}
_cands=[t for k,t in edges.items() if k not in _line_pairs and t["length_m"]>150]
R.shuffle(_cands)
for t in _cands[:8]: t["hidden"]=True; t["kind"]="old tunnel"
# Cities grow out from their seeds along real tunnels, one station at a
# time in turn, so each one is a single connected place and keeps its size.
_adj={s["id"]:[] for s in stations}
for a,b in edges: _adj[a].append(b); _adj[b].append(a)
_area={}
for z in SEEDS:
    seed=min((s for s in stations if s["id"] not in _area),key=lambda s:math.hypot(s["x"]-z[1],s["y"]-z[2])+abs(s["floor"]-z[3])*700)
    _area[seed["id"]]=z[0]
while len(_area)<len(stations):
    grew=False
    for z in [SEEDS[0]]*3+[z for z in SEEDS if z[0]=="stockholm"]+SEEDS:
        if sum(v==z[0] for v in _area.values())>=z[4]: continue
        frontier={o for i,a in _area.items() if a==z[0] for o in _adj[i] if o not in _area and abs(by[o]["floor"]-z[3])<=3}
        if not frontier: continue
        pick=min(frontier,key=lambda i:math.hypot(by[i]["x"]-z[1],by[i]["y"]-z[2])+abs(by[i]["floor"]-z[3])*700)
        _area[pick]=z[0]; grew=True
    if not grew:
        for s in stations:
            if s["id"] not in _area:
                near=[_area[i] for i in _adj[s["id"]] if i in _area]
                if near: _area[s["id"]]=min(set(near),key=lambda a:abs(s["floor"]-next(z[3] for z in SEEDS if z[0]==a)))
for s in stations: s["area"]=_area[s["id"]]

# ---- names, facilities and output ----
d=degree()
for s in stations:
    s["size"]="big hall" if s in hall_station.values() else ("medium" if d[s["id"]]>=4 else "small")
    s["open_air"]=s["floor"]==0 and R.random()<0.7 or s["floor"]==1 and s["area"] in ("san_francisco","new_york") and R.random()<0.25
    walkway=any(t["kind"]=="moving walkway" and s["id"] in (t["from"],t["to"]) for t in edges.values())
    s["facilities"]={"lifts":s["size"]!="small" or s["floor"]>=7,"moving_walkways":walkway,
      "ticket_gates":not s["open_air"],"shops":s["size"]=="big hall" or R.random()<0.3,
      "wall_map":s["size"]!="small" or R.random()<0.5}
for area,names in CITY_NAMES.items():
    here=sorted((s for s in stations if s["area"]==area),key=lambda s:(s["size"]!="big hall",s["id"]))
    assert len(here)<=len(names),(area,len(here),len(names))
    for s,(local,en) in zip(here,names):
        s["name"]=local
        if en!=local: s["name_en"]=en
for l in lines:
    l["direction_names"]=(["Clockwise","Counterclockwise"] if l.get("loop")
                          else [by[l["stations"][0]].get("name_en",by[l["stations"][0]]["name"]),
                                by[l["stations"][-1]].get("name_en",by[l["stations"][-1]]["name"])])
tunnels=list(edges.values())
data={"note":"Real city areas and place names, no real logos. Signs show the local language and English. Floors run 0 just under the street to 9 deepest. Coordinates and lengths are meters. Lines with loop true close back on themselves.",
 "areas":[{"id":a[0],"inspired_by":a[1],"palette":a[2],"materials":a[3],"sign_style":a[4],"crowd_style":a[5],"sounds":a[6],"escalator_side":a[7],"languages":[a[8],"English"] if a[8]!="English" else ["English",{"new_york":"Spanish","san_francisco":"Chinese"}.get(a[0],"English")]} for a in AREAS],
 "lines":lines,"stations":stations,"tunnels":tunnels}
(OUT/"underground.json").write_text(json.dumps(data,indent=1)+"\n")
from collections import Counter
print("stations",len(stations),"tunnels",len(tunnels),"degrees",min(d.values()),max(d.values()),"hidden",hid)
print("floors",dict(sorted(Counter(s['floor'] for s in stations).items())))
print("areas",dict(Counter(s['area'] for s in stations)))
print("lines",[len(l['stations']) for l in lines],"big halls",[s['name'] for s in stations if s['size']=='big hall'])
