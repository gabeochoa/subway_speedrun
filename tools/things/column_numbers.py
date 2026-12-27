# A small survey number sprayed on a column web, a little crooked and half painted over.
FLOOR=False
def plate(word):
    def build(m): m.front(-.012,-.09,.09,1.20,1.27,f'decal_column_{word}',(0,0,1,1),-1)
    return build
build=plate('214')
PIECES={f'column_{n}':plate(n) for n in ('218','222','226','230')}
def paint():
    out={}
    for word in ('214','218','222','226','230'):
        h,w=64,192; pic=Image.new('RGBA',(w,h),(0,0,0,0)); d=ImageDraw.Draw(pic)
        d.text((24,6),word,font=font(52),fill=(220,218,206,205))
        pic=pic.rotate(-3 if int(word)%8 else 4, resample=Image.BILINEAR, center=(w/2,h/2))
        a=np.asarray(pic).astype('f4')/255
        a[...,3]*=(.30+.65*noise(h,w,[(26,1),(6,.6)],int(word)))
        a[:,128:,:3]=np.array((.24,.20,.10)); a[:,128:,3]*=.55  # painted over since
        out[f'decal_column_{word}']=a
    return out
