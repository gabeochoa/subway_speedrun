# Life-size mosaic people for the lower rooms and the long passage toward Port Authority.
# Six commuters of our own, solid in strong colour: a blue raincoat with a market tote, a
# yellow dress, a red hat and umbrella, an adult and child, a balloon, and an instrument
# case. Each is drawn at life size and cut into uneven tesserae about a centimetre across,
# with the grout a colour in the picture so a coat never washes out.
FLOOR = False
WIDTHS = {'a': .94, 'b': .92, 'c': .94, 'd': 1.28, 'e': 1.02, 'f': .96}
def _person(c):
    def build(m):
        w = WIDTHS[c]; m.front(-.018, -w / 2, w / 2, .06, 2.00, f'decal_ts_person_{c}', (0, 0, 1, 1))
        return []
    return build
PIECES = {f'ts_person_{c}': _person(c) for c in WIDTHS}

def paint():
    def shade(c,k):
        return tuple(max(0,min(255,int(v*k))) for v in c)
    def mix(a,b,k): return tuple(int(a[i]*(1-k)+b[i]*k) for i in range(3))

    class Fig:
        def __init__(self,w=0.92,h=1.94,s=700):
            self.w,self.h,self.s=w,h,s
            self.im=Image.new('RGBA',(round(w*s),round(h*s)),(0,0,0,0)); self.d=ImageDraw.Draw(self.im,'RGBA')
        def p(self,q): return (q[0]*self.s,(self.h-q[1])*self.s)
        def pts(self,qq): return [self.p(q) for q in qq]
        def smooth(self,qq,closed=True,n=8):
            q=list(qq)
            if closed: q=[q[-1]]+q+[q[0],q[1]]
            else: q=[q[0]]+q+[q[-1]]
            out=[]
            for i in range(len(q)-3):
                a,b,c,e=q[i:i+4]
                for j in range(n):
                    t=j/n
                    out.append(tuple(.5*((2*b[k])+(-a[k]+c[k])*t+(2*a[k]-5*b[k]+4*c[k]-e[k])*t*t+(-a[k]+3*b[k]-3*c[k]+e[k])*t**3) for k in range(2)))
            if not closed: out.append(qq[-1])
            return out
        def poly(self,qq,c,smooth=True):
            self.d.polygon(self.pts(self.smooth(qq) if smooth else qq),fill=(*c,255))
        def line(self,qq,c,w=.012,alpha=255):
            self.d.line(self.pts(self.smooth(qq,False) if len(qq)>2 else qq),fill=(*c,alpha),width=max(1,round(w*self.s)),joint='curve')
        def limb(self,qq,w0,w1,c):
            # tapered segments with round joints; widths are diameters in metres
            ws=np.linspace(w0,w1,len(qq))
            for (a,b,wa,wb) in zip(qq,qq[1:],ws,ws[1:]):
                v=np.array(b)-np.array(a); v=v/max(np.linalg.norm(v),1e-9); n=np.array([-v[1],v[0]])
                self.poly([tuple(np.array(a)+n*wa/2),tuple(np.array(b)+n*wb/2),tuple(np.array(b)-n*wb/2),tuple(np.array(a)-n*wa/2)],c,False)
            for q,w in zip(qq,ws): self.disc(q,w/2,w/2,c)
        def disc(self,q,rx,ry,c,alpha=255):
            x,y=self.p(q); self.d.ellipse((x-rx*self.s,y-ry*self.s,x+rx*self.s,y+ry*self.s),fill=(*c,alpha))
        def rect(self,a,b,c,r=.01):
            x0,y0=self.p((a[0],b[1])); x1,y1=self.p((b[0],a[1])); self.d.rounded_rectangle((x0,y0,x1,y1),round(r*self.s),fill=(*c,255))
        def shoe(self,q,c=(42,34,30),way=1,heel=0):
            x,y=q
            self.poly([(x-.065*way,y+.012),(x-.062*way,y+.078),(x-.018*way,y+.090),(x+.035*way,y+.058),(x+.105*way,y+.038),(x+.122*way,y+.014),(x+.04*way,y+.004)],c)
            if heel: self.poly([(x-.075*way,y),(x-.045*way,y),(x-.04*way,y+.05),(x-.07*way,y+.05)],shade(c,.75),False)
        def shadow(self,cx,w=.34):
            self.disc((cx,.025),w,.035,(154,178,190))
            self.disc((cx+.05,.028),w*.72,.026,(178,198,205))
        def head(self,cx,top,skin,hair,style='short',way=1):
            # a profile, chin about .24 below the crown
            q=lambda x,y:(cx+way*x,top+y)
            self.poly([q(-.055,0),q(.035,-.012),q(.075,-.055),q(.082,-.105),q(.105,-.135),q(.080,-.152),q(.088,-.175),q(.070,-.190),q(.078,-.215),q(.035,-.245),q(-.015,-.252),q(-.045,-.225),q(-.052,-.175),q(-.075,-.120),q(-.078,-.055)],skin)
            self.disc(q(-.018,-.145),.018,.024,shade(skin,.92)) # ear
            self.disc(q(.052,-.118),.008,.006,(38,28,24))
            self.line([q(.035,-.098),q(.068,-.094)],shade(hair,.8),.008)
            self.line([q(.062,-.190),q(.080,-.188)],mix(skin,(130,55,45),.55),.007)
            if style=='short':
                self.poly([q(-.085,-.035),q(-.055,.008),q(.025,.014),q(.082,-.025),q(.088,-.070),q(.040,-.058),q(.018,-.085),q(-.010,-.065),q(-.038,-.105),q(-.052,-.165),q(-.082,-.150),q(-.090,-.090)],hair)
            elif style=='bob':
                self.poly([q(-.095,-.020),q(-.055,.018),q(.035,.018),q(.090,-.030),q(.092,-.085),q(.045,-.075),q(.020,-.105),q(-.005,-.080),q(-.020,-.210),q(-.035,-.300),q(-.105,-.285),q(-.112,-.150)],hair)
                self.line([q(-.075,-.040),q(-.085,-.170),q(-.080,-.270)],shade(hair,1.35),.012)
            elif style=='bun':
                self.disc(q(-.095,-.035),.052,.052,hair)
                self.poly([q(-.088,-.030),q(-.040,.014),q(.045,.010),q(.088,-.040),q(.085,-.082),q(.035,-.070),q(.005,-.095),q(-.025,-.075),q(-.045,-.160),q(-.080,-.145),q(-.092,-.085)],hair)
            elif style=='curls':
                for x,y,r in [(-.07,-.04,.055),(-.035,0,.06),(.015,.005,.058),(.06,-.025,.052),(-.085,-.10,.05),(-.05,-.07,.058),(0,-.055,.055),(.055,-.075,.045),(-.075,-.16,.042)]:
                    self.disc(q(x,y),r,r,hair)
            elif style=='long':
                self.poly([q(-.095,-.015),q(-.045,.018),q(.045,.012),q(.092,-.040),q(.088,-.085),q(.040,-.075),q(.010,-.105),q(-.010,-.080),q(-.018,-.240),q(-.005,-.430),q(-.070,-.470),q(-.125,-.400),q(-.112,-.180)],hair)
                for o in (-.085,-.055,-.028): self.line([q(o,-.05),q(o-.012,-.24),q(o+.008,-.42)],shade(hair,1.3),.009)
        def sleeve(self,qq,w0,w1,c):
            self.limb(qq,w0+.020,w1+.018,shade(c,.52)); self.limb(qq,w0,w1,c)
            self.line(qq,shade(c,1.16),.010,170)
        def hand(self,q,skin,way=1):
            self.disc(q,.032,.045,skin); self.line([(q[0]+way*.015,q[1]-.035),(q[0]+way*.025,q[1]-.075)],skin,.018)

    # Original commuters. Coordinates are metres, feet near .02, crowns near 1.8.
    def blue_coat():
        f=Fig(.94); f.shadow(.47,.36)
        coat=(24,74,150); dark=shade(coat,.68); skin=(151,98,70); pants=(35,48,78)
        f.limb([(.45,.98),(.35,.58),(.20,.10)],.19,.12,shade(pants,.78)); f.shoe((.18,.015),(35,30,34))
        f.limb([(.50,.98),(.62,.60),(.74,.12)],.195,.125,pants); f.shoe((.75,.035),(48,38,34))
        # far arm behind coat
        f.sleeve([(.43,1.43),(.31,1.13),(.25,.88)],.13,.085,dark); f.hand((.25,.84),skin)
        # long raincoat, front opening and storm flap
        f.poly([(.36,1.50),(.47,1.56),(.59,1.50),(.64,1.28),(.62,1.02),(.69,.72),(.63,.64),(.48,.70),(.31,.63),(.28,.76),(.34,1.05),(.32,1.30)],coat)
        f.poly([(.36,1.50),(.47,1.56),(.49,1.25),(.48,.70),(.31,.63),(.28,.76),(.34,1.05),(.32,1.30)],dark)
        f.poly([(.49,1.54),(.59,1.50),(.63,1.30),(.55,1.18),(.50,1.30)],shade(coat,1.18))
        f.poly([(.45,1.57),(.53,1.58),(.60,1.49),(.51,1.42),(.43,1.48)],(238,176,38)) # scarf at throat
        f.line([(.51,1.42),(.50,1.05),(.52,.72)],shade(coat,.55),.010)
        for y in (1.32,1.17,1.02,.87): f.disc((.545,y),.012,.012,(222,190,95))
        f.line([(.34,1.04),(.62,1.00)],shade(coat,.62),.035) # belt
        f.rect((.48,.985),(.55,1.035),(205,170,80),.006)
        for x in (.38,.43,.58,.63): f.line([(x,1.00),(x-.02,.82),(x+.01,.68)],shade(coat,.72),.008)
        # near arm down to a market tote
        f.sleeve([(.57,1.44),(.68,1.16),(.66,.92)],.145,.09,shade(coat,.9)); f.hand((.66,.89),skin)
        f.line([(.66,.91),(.61,.80)],(70,48,30),.012); f.line([(.66,.91),(.76,.80)],(70,48,30),.012)
        f.poly([(.57,.82),(.80,.82),(.83,.55),(.78,.48),(.59,.49),(.54,.57)],(232,214,178))
        f.poly([(.57,.82),(.68,.82),(.68,.49),(.59,.49),(.54,.57)],(198,178,142))
        f.rect((.58,.76),(.81,.805),(196,54,42),.004)
        for x,c in [(.62,(62,138,72)),(.69,(238,128,34)),(.76,(74,150,78))]: f.disc((x,.855),.035,.045,c)
        f.head(.50,1.82,skin,(35,25,22),'curls')
        return f.im

    def yellow_dress():
        f=Fig(.92); f.shadow(.46,.34)
        dress=(242,178,24); dark=shade(dress,.78); skin=(104,66,48); teal=(0,104,112)
        f.limb([(.43,.92),(.34,.55),(.22,.10)],.145,.092,shade(skin,.88)); f.shoe((.20,.015),(178,38,42),heel=1)
        f.limb([(.50,.92),(.63,.58),(.72,.13)],.15,.095,skin); f.shoe((.73,.04),(198,44,46),heel=1)
        f.sleeve([(.42,1.42),(.30,1.15),(.24,.94)],.135,.095,shade(teal,.75)); f.hand((.24,.90),skin)
        # A-line dress under a cropped cardigan
        f.poly([(.38,1.48),(.55,1.50),(.60,1.20),(.56,1.04),(.70,.66),(.63,.58),(.46,.64),(.27,.57),(.25,.68),(.38,1.04),(.34,1.22)],dress)
        f.poly([(.38,1.48),(.47,1.52),(.47,.64),(.27,.57),(.25,.68),(.38,1.04),(.34,1.22)],dark)
        for x in (.34,.42,.54,.62): f.line([(x,1.02),(x-.025,.82),(x+.015,.63)],shade(dress,.72),.009)
        f.poly([(.35,1.50),(.45,1.57),(.58,1.51),(.63,1.28),(.60,1.08),(.51,1.12),(.50,1.34),(.43,1.12),(.34,1.08),(.32,1.30)],teal)
        f.poly([(.43,1.54),(.51,1.54),(.50,1.34),(.43,1.12),(.40,1.32)],dress)
        f.line([(.38,1.05),(.57,1.03)],(178,38,42),.028)
        # near arm, red satchel on a long strap
        f.sleeve([(.57,1.44),(.68,1.18),(.63,.96)],.12,.078,teal); f.hand((.63,.92),skin)
        f.line([(.40,1.50),(.58,1.12),(.70,.88)],(92,34,30),.014)
        f.poly([(.61,.90),(.82,.87),(.84,.66),(.78,.60),(.62,.62),(.58,.70)],(190,36,44))
        f.poly([(.61,.90),(.82,.87),(.83,.78),(.70,.73),(.59,.79)],shade((190,36,44),.78))
        f.disc((.71,.76),.018,.014,(226,190,95))
        f.head(.49,1.80,skin,(28,22,20),'bob')
        f.disc((.43,1.63),.014,.020,(238,196,80)) # earring
        return f.im.transpose(Image.FLIP_LEFT_RIGHT)

    def red_hat():
        f=Fig(.94); f.shadow(.47,.36)
        coat=(0,116,92); dark=shade(coat,.68); skin=(226,178,142); pants=(64,52,86); red=(198,28,38)
        f.limb([(.45,.97),(.33,.58),(.19,.11)],.185,.118,shade(pants,.8)); f.shoe((.17,.02),(54,36,30))
        f.limb([(.51,.97),(.62,.60),(.76,.14)],.19,.122,pants); f.shoe((.77,.055),(74,46,34))
        f.sleeve([(.42,1.42),(.29,1.14),(.22,.92)],.125,.082,dark); f.hand((.22,.88),skin)
        f.poly([(.35,1.50),(.48,1.57),(.60,1.49),(.64,1.22),(.59,1.00),(.66,.70),(.58,.63),(.46,.69),(.29,.62),(.27,.78),(.35,1.04),(.31,1.28)],coat)
        f.poly([(.35,1.50),(.47,1.57),(.48,.69),(.29,.62),(.27,.78),(.35,1.04),(.31,1.28)],dark)
        f.poly([(.46,1.56),(.57,1.52),(.55,1.30),(.48,1.18),(.43,1.34)],(244,232,205)) # blouse
        f.line([(.48,1.20),(.48,.92),(.50,.70)],shade(coat,.55),.010)
        for y in (1.12,.98,.84): f.disc((.52,y),.012,.012,(240,210,130))
        f.rect((.34,.86),(.45,.96),shade(coat,.82),.008); f.rect((.53,.85),(.63,.95),shade(coat,.9),.008)
        # near arm carrying a closed umbrella point-down
        f.sleeve([(.58,1.43),(.69,1.17),(.68,.95)],.135,.086,shade(coat,.92)); f.hand((.68,.91),skin)
        f.line([(.68,.96),(.82,.38)],(54,42,34),.012)
        f.poly([(.68,.94),(.735,.90),(.82,.40),(.795,.36),(.70,.72)],(112,54,150))
        f.poly([(.68,.94),(.71,.92),(.79,.38),(.77,.37),(.69,.72)],(82,38,116))
        f.line([(.68,.96),(.64,1.02),(.60,1.00)],(54,42,34),.012)
        f.head(.50,1.78,skin,(92,58,34),'long')
        # crimson cloche with a teal band, worn low
        f.poly([(.385,1.705),(.40,1.80),(.46,1.865),(.55,1.865),(.62,1.80),(.65,1.715),(.58,1.685),(.45,1.685)],red)
        f.poly([(.385,1.705),(.46,1.865),(.50,1.87),(.50,1.685),(.45,1.685)],shade(red,.78))
        f.line([(.395,1.725),(.52,1.705),(.645,1.73)],(0,92,104),.030)
        f.disc((.42,1.74),.025,.035,(242,178,24))
        return f.im

    def pair():
        f=Fig(1.28); f.shadow(.62,.48)
        coat=(112,42,116); dark=shade(coat,.7); skin=(188,130,96)
        # adult at left
        f.limb([(.38,.98),(.29,.58),(.16,.10)],.185,.118,(42,44,62)); f.shoe((.14,.015),(38,32,32))
        f.limb([(.44,.98),(.55,.60),(.66,.13)],.19,.122,(55,58,80)); f.shoe((.67,.045),(52,40,36))
        f.sleeve([(.36,1.43),(.24,1.15),(.19,.92)],.125,.082,dark); f.hand((.19,.88),skin)
        f.poly([(.29,1.51),(.42,1.58),(.54,1.50),(.58,1.24),(.54,1.00),(.61,.70),(.52,.63),(.40,.69),(.23,.62),(.21,.78),(.29,1.05),(.25,1.29)],coat)
        f.poly([(.29,1.51),(.41,1.58),(.42,.69),(.23,.62),(.21,.78),(.29,1.05),(.25,1.29)],dark)
        f.poly([(.40,1.57),(.49,1.58),(.55,1.50),(.47,1.42),(.38,1.48)],(42,170,166))
        f.line([(.44,1.42),(.43,1.02),(.45,.70)],shade(coat,.55),.010)
        for y in (1.28,1.13,.98): f.disc((.475,y),.011,.011,(232,202,120))
        # adult near arm reaching down to the child's hand
        f.sleeve([(.52,1.44),(.64,1.18),(.74,.98)],.13,.082,shade(coat,.92))
        # child, orange jacket and teal trousers, mid-hop
        orange=(240,104,22); cskin=(128,82,58)
        f.limb([(.94,.66),(.86,.40),(.76,.12)],.135,.09,(0,96,104)); f.shoe((.74,.035),(238,238,232))
        f.limb([(.99,.66),(1.08,.44),(1.16,.18)],.14,.092,(0,116,124)); f.shoe((1.17,.10),(30,90,170))
        f.poly([(.86,1.02),(.96,1.08),(1.06,1.02),(1.10,.82),(1.07,.62),(.96,.58),(.84,.62),(.82,.84)],orange)
        f.poly([(.86,1.02),(.95,1.08),(.96,.58),(.84,.62),(.82,.84)],shade(orange,.8))
        f.line([(.97,1.05),(.97,.62)],shade(orange,.62),.009)
        f.rect((.86,.76),(.94,.84),shade(orange,.88),.006)
        f.sleeve([(.88,.99),(.80,.98),(.75,.97)],.095,.065,shade(orange,.9)) # arm up to adult
        f.limb([(.85,.99),(.80,.97)],.01,.01,orange)
        f.hand((.75,.96),cskin); f.hand((.75,.99),skin)
        f.sleeve([(1.05,.99),(1.15,.82),(1.12,.67)],.095,.062,orange); f.hand((1.12,.63),cskin)
        # small green backpack
        f.poly([(.80,1.00),(.90,1.03),(.92,.78),(.86,.70),(.78,.76)],(38,150,82))
        f.head(.43,1.83,skin,(42,28,24),'bun')
        f.head(.98,1.28,cskin,(30,22,18),'curls')
        return f.im

    def balloon():
        f=Fig(1.02); f.shadow(.45,.35)
        suit=(0,128,140); dark=shade(suit,.7); skin=(214,164,126)
        f.limb([(.40,.98),(.30,.58),(.17,.10)],.19,.122,shade(suit,.76)); f.shoe((.15,.015),(240,236,228))
        f.limb([(.46,.98),(.58,.60),(.69,.13)],.195,.125,suit); f.shoe((.70,.045),(210,52,48))
        f.sleeve([(.37,1.43),(.25,1.16),(.20,.94)],.12,.08,dark); f.hand((.20,.90),skin)
        # jumpsuit with a coral top under an open jacket
        f.poly([(.30,1.51),(.43,1.58),(.55,1.50),(.59,1.24),(.55,.96),(.34,.94),(.29,1.24)],suit)
        f.poly([(.30,1.51),(.42,1.58),(.43,.95),(.34,.94),(.29,1.24)],dark)
        f.poly([(.41,1.56),(.51,1.53),(.50,1.20),(.47,.98),(.41,1.18)],(244,96,72))
        f.line([(.33,.99),(.56,.97)],shade(suit,.58),.030)
        f.rect((.45,.955),(.51,1.0),(224,190,95),.005)
        # near arm raised only to shoulder height, string to a coral balloon
        f.sleeve([(.53,1.44),(.66,1.30),(.72,1.18)],.125,.08,shade(suit,.94)); f.hand((.73,1.16),skin)
        f.line([(.73,1.18),(.78,1.38),(.82,1.52)],(70,62,58),.006)
        f.disc((.84,1.72),.145,.175,(232,52,58))
        f.disc((.795,1.72),.105,.170,(198,34,48))
        f.disc((.885,1.79),.035,.075,(255,142,128))
        f.poly([(.805,1.555),(.845,1.555),(.825,1.515)],(178,30,42),False)
        f.head(.45,1.82,skin,(64,40,26),'short')
        return f.im.transpose(Image.FLIP_LEFT_RIGHT)

    def instrument():
        f=Fig(.96); f.shadow(.47,.36)
        coat=(178,74,34); dark=shade(coat,.72); skin=(120,78,56); pants=(38,62,58)
        f.limb([(.44,.98),(.33,.58),(.19,.11)],.185,.118,shade(pants,.82)); f.shoe((.17,.02),(40,32,28))
        f.limb([(.50,.98),(.61,.60),(.74,.14)],.19,.122,pants); f.shoe((.75,.055),(58,42,34))
        f.sleeve([(.41,1.43),(.28,1.16),(.22,.94)],.125,.082,dark); f.hand((.22,.90),skin)
        f.poly([(.34,1.51),(.47,1.58),(.59,1.50),(.63,1.24),(.58,1.00),(.64,.72),(.55,.65),(.44,.70),(.28,.64),(.26,.80),(.34,1.05),(.30,1.29)],coat)
        f.poly([(.34,1.51),(.46,1.58),(.46,.70),(.28,.64),(.26,.80),(.34,1.05),(.30,1.29)],dark)
        # green scarf, one end down the front
        f.poly([(.40,1.57),(.52,1.59),(.59,1.51),(.50,1.44),(.39,1.49)],(24,140,92))
        f.poly([(.48,1.47),(.55,1.45),(.54,1.16),(.49,1.10),(.46,1.22)],(18,118,78))
        for x in (.475,.50,.525): f.line([(x,1.13),(x,1.06)],(18,118,78),.008)
        f.line([(.45,1.38),(.45,1.00),(.47,.71)],shade(coat,.55),.010)
        # near arm and a navy instrument case
        f.sleeve([(.57,1.44),(.68,1.17),(.67,.96)],.13,.084,shade(coat,.94)); f.hand((.67,.92),skin)
        f.line([(.61,.90),(.67,.94),(.74,.89)],(36,34,40),.014)
        f.poly([(.56,.89),(.80,.86),(.86,.72),(.82,.48),(.72,.40),(.58,.45),(.52,.62)],(28,42,92))
        f.poly([(.56,.89),(.68,.88),(.68,.43),(.58,.45),(.52,.62)],(20,32,72))
        f.line([(.55,.72),(.85,.70)],(206,174,92),.010)
        for x in (.62,.76): f.rect((x-.018,.685),(x+.018,.735),(220,188,105),.004)
        f.head(.49,1.83,skin,(24,20,18),'short')
        # flat cap
        f.poly([(.38,1.76),(.43,1.85),(.54,1.87),(.62,1.80),(.68,1.76),(.58,1.73),(.44,1.73)],(44,74,70))
        f.line([(.39,1.755),(.67,1.755)],shade((44,74,70),.7),.018)
        return f.im

    FIGS=[blue_coat,yellow_dress,red_hat,pair,balloon,instrument]

    def mosaic(im,seed=1,out=(512,1024)):
        # about a centimetre a tessera at life size, rows and pieces deliberately uneven.
        # Grout is a colour in the picture, not a hole in it, so a coat stays a solid coat.
        src=im.resize(out,Image.LANCZOS); a=np.asarray(src).astype('f4'); alpha=a[...,3]
        # a narrow umber edge, grown from the silhouette
        edge=np.asarray(Image.fromarray((alpha>24).astype('u1')*255).filter(ImageFilter.MaxFilter(5))).astype('f4')
        base=np.zeros_like(a); base[...,:3]=(154,148,136); base[...,3]=np.maximum(alpha,0)
        base[(edge>0)&(alpha<=24)]=(74,62,52,255)
        canvas=Image.fromarray(np.clip(base,0,255).astype('u1')); d=ImageDraw.Draw(canvas,'RGBA')
        r=np.random.default_rng(seed); y=0
        while y<out[1]:
            h=int(r.integers(5,9)); x=-int(r.integers(0,5))
            while x<out[0]:
                w=int(r.integers(4,10)); x0,x1,y0,y1=max(0,x),min(out[0],x+w),y,min(out[1],y+h)
                if x1>x0 and y1>y0:
                    cell=a[y0:y1,x0:x1]; m=cell[...,3]>40
                    if m.mean()>.22:
                        c=((np.median(cell[m][:,:3],axis=0)-128)*1.16+128)*.72*r.normal(1,.085,3)  # the people grid lifts a wall decal well past its tile
                        if r.random()<.10: c=c*r.uniform(.84,1.16,3)
                        inset=r.uniform(.22,.55)
                        d.rounded_rectangle((x+inset,y+inset,x+w-inset,y+h-inset),1.4,fill=(*tuple(int(v) for v in np.clip(c,0,255)),255))
                x+=w
            y+=h
        # clip tiles to the grown silhouette
        o=np.asarray(canvas).copy(); o[edge<=0]=0
        return Image.fromarray(o)
    return {f'decal_ts_person_{c}': mosaic(fn(), i + 3) for i, (c, fn) in enumerate(zip(WIDTHS, FIGS))}
