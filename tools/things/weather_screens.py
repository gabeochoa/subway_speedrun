# A tall information screen, newer than everything around it, showing made-up weather.
def build(m):
    m.box(-.46, .46, -.16, .16, 0, .05, 'car_dark', scale=.5)
    m.box(-.40, .40, -.055, .055, .05, 2.24, 'brushed', scale=.6)
    m.box(-.42, .42, -.07, .07, 2.20, 2.27, 'car_dark', scale=.4)
    for s in (-1, 1):
        m.front(s * .062, -.35, .35, .28, 2.08, 'glow_weather_screens', (0, 0, 1, 1), s)
        for x0, x1, h0, h1 in ((-.40,.40,2.08,2.14),(-.40,.40,.20,.28),(-.40,-.35,.28,2.08),(.35,.40,.28,2.08)):
            m.box(x0, x1, min(s*.055,s*.072), max(s*.055,s*.072), h0, h1, 'car_dark', scale=.35)
        for i in range(14): m.box(-.30+i*.045, -.285+i*.045, s*.055, s*.068, .10, .17, 'car_dark', scale=.15)
    for x in (-.34, .34): tube(m, (x, 0, .02), 'h', .035, .04, 'iron', 8)
def paint():
    h, w = 1024, 384; a = np.zeros((h, w, 3), 'f4')
    for y in range(h): a[y] = np.array((.05, .13, .30)) * (1 - y / h * .45) + np.array((.02, .05, .10)) * (y / h)
    pic = Image.fromarray((a*255).astype('u1')); d = ImageDraw.Draw(pic)
    d.text((28, 30), 'UNION SQ', font=font(34), fill=(190, 220, 245))
    d.text((28, 78), '7:05 pm', font=font(28, False), fill=(140, 180, 215))
    # moon and cloud, drawn plainly
    d.ellipse((238, 118, 330, 210), fill=(232, 230, 205)); d.ellipse((268, 104, 356, 196), fill=(24, 54, 104))
    for x, y, r in ((70,205,52),(125,185,66),(185,208,54)): d.ellipse((x-r,y-r*.62,x+r,y+r*.62), fill=(205,214,224))
    d.rectangle((28,208,228,240), fill=(205,214,224))
    d.text((28, 258), '48°', font=font(118), fill=(245, 248, 250))
    d.text((196, 292), 'Clear and\ncold tonight', font=font(30, False), fill=(190, 215, 238))
    d.line((28,430,w-28,430), fill=(80,130,175), width=3)
    rows = [('8 pm','47°','Clear'),('9 pm','46°','Clear'),('10 pm','44°','Windy'),('11 pm','42°','Clear'),('12 am','41°','Cold')]
    for i, (t, temp, what) in enumerate(rows):
        y = 462 + i*72
        d.text((28,y), t, font=font(30, False), fill=(170,200,228)); d.text((150,y-2), temp, font=font(34), fill=(240,245,248)); d.text((245,y), what, font=font(27, False), fill=(170,200,228))
        d.line((28,y+52,w-28,y+52), fill=(45,85,130), width=2)
    d.rectangle((0, 880, w, h), fill=(232, 234, 236))
    d.text((28, 905), 'Trains are running', font=font(31), fill=(25, 30, 38))
    d.text((28, 950), 'on or close to schedule', font=font(26, False), fill=(80, 88, 98))
    return {'glow_weather_screens': pic}
