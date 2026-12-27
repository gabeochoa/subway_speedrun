# The standing sign that says the elevator is out, put where you find out too late.
def build(m):
    # a weighted easel: face at a slight tilt, legs behind, sandbag over the bar
    slab(m, V3((-.34, -.10, .30)), (.68, 0, 0), (0, .10, 1.02), (0, .025, 0), 'car_dark', r=(0, 0, .4, .4))
    slab(m, V3((-.325, -.112, .32)), (.65, 0, 0), (0, .098, .98), (0, .006, 0), 'flat_elevator_sign', r=(0, 0, .5, 1), faces={'f': (0, 0, .5, 1)})
    for s in (-1, 1):
        rod(m, (s * .30, .02, 1.28), (s * .34, .42, 0), .013, 'steel', 8)
        rod(m, (s * .30, -.08, .34), (s * .32, -.16, 0), .013, 'steel', 8)
        m.box(s * .32 - .05, s * .32 + .05, -.22, -.10, 0, .025, 'prop_rubber', scale=.1)
    rod(m, (-.32, .24, .52), (.32, .24, .52), .010, 'steel', 7)
    ball(m, (0, .24, .46), (.22, .07, .10), 'soft_elevator_sign', (0, 0, 1, 1), 12, 7, wobble=.08, seed=4)
    # a paper update taped over the date, because the date moved
    slab(m, V3((-.16, -.135, .48)), (.32, 0, .015), (0, .012, .13), (0, .005, 0), 'flat_elevator_sign', r=(.5, .5, 1, .75), faces={'f': (.5, .5, 1, .75)})
def paint():
    pic = Image.new('RGB', (512, 512), (246, 246, 248)); q = ImageDraw.Draw(pic)
    q.rectangle((0, 0, 256, 92), fill=(14, 56, 130))
    q.text((150, 18), 'Elevator', font=font(42), fill=(250, 250, 252), anchor='ma')
    # wheelchair symbol, drawn plainly
    q.ellipse((38, 12, 56, 30), fill=(250, 250, 252)); q.line((44, 32, 40, 58), fill=(250, 250, 252), width=8)
    q.line((40, 58, 68, 58), fill=(250, 250, 252), width=8); q.line((68, 58, 76, 80), fill=(250, 250, 252), width=7)
    q.arc((14, 38, 66, 90), 300, 160, fill=(250, 250, 252), width=7)
    q.text((128, 112), 'Out of', font=font(58), fill=(20, 22, 30), anchor='ma')
    q.text((128, 174), 'service', font=font(58), fill=(20, 22, 30), anchor='ma')
    q.rectangle((18, 252, 238, 258), fill=(190, 44, 36))
    q.text((128, 282), 'Use the elevator', font=font(27), fill=(30, 34, 46), anchor='ma')
    q.text((128, 318), 'at the other end', font=font(27), fill=(30, 34, 46), anchor='ma')
    q.text((128, 354), 'of the hall', font=font(27), fill=(30, 34, 46), anchor='ma')
    q.polygon([(96, 420), (150, 420), (150, 400), (188, 438), (150, 476), (150, 456), (96, 456)], fill=(14, 56, 130))
    q.rectangle((256, 256, 512, 384), fill=(248, 246, 238)); q.text((384, 282), 'back in service', font=font(26, False), fill=(34, 34, 90), anchor='ma')
    q.text((384, 320), 'next week?', font=font(30, False), fill=(34, 34, 90), anchor='ma')
    q.rectangle((340, 256, 428, 278), fill=(228, 218, 196))
    a = np.asarray(pic, 'f4') / 255; a *= (.9 + .1 * noise(512, 512, [(80, 1), (12, .4)], 23))[..., None]
    s = np.full((128, 128, 3), (.22, .24, .20), 'f4'); s *= (.7 + .3 * noise(128, 128, [(22, 1)], 6))[..., None]
    return {'flat_elevator_sign': a, 'soft_elevator_sign': s}
