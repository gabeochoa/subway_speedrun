# A station agent as they work now, outside the booth: the bodies are picked for a light blue long sleeve shirt,
# navy trousers and black shoes, and over that a loose yellow customer service vest ending at the hip, navy cap,
# badge, radio at the shoulder, identity card, keys and a tablet pouch. No agency marks.
FLOOR = False
def agent(dy=0., cap=.54):
  def build(m):
      def shell(cd, profile, mat, r, n=32):
          rings = [[(math.cos(2 * math.pi * j / n) * a, cd + math.sin(2 * math.pi * j / n) * b, h) for a, b, h in profile] for j in range(n + 1)]
          lo, hi = profile[0][2], profile[-1][2]; v = lambda h: r[1] + (1 - (h - lo) / (hi - lo)) * (r[3] - r[1])
          loft(m, rings, [(mat, (r[0], v(b[2]), r[2], v(a[2])), None) for a, b in zip(profile, profile[1:])], [j / n for j in range(n + 1)], closed=False, smooth=True, away=False)
      # hem at the hips, a little flare, chest, then in to the shoulders; the top ring is the neck opening
      shell(-.11, [(.212, .157, -.38), (.208, .153, -.34), (.216, .159, -.14), (.226, .163, .04), (.218, .156, .15), (.182, .134, .225), (.105, .092, .268), (.082, .074, .275)], 'soft_staff_vest', (0, 0, 1, 1))
      for s in (-1, 1):   # patch pockets with flaps, and a chest pocket
          m.box(s * .105 - .062, s * .105 + .062, -.282, -.258, -.30, -.16, 'soft_staff_vest', r=(.02, .72, .10, .92))
          m.box(s * .105 - .066, s * .105 + .066, -.286, -.256, -.175, -.145, 'soft_staff_vest', r=(.02, .68, .10, .73))
      m.box(-.155, -.055, -.278, -.258, .02, .12, 'soft_staff_vest', r=(.02, .72, .09, .86))
      m.box(.105, .165, -.290, -.252, .10, .20, 'car_dark', scale=.12)       # radio at the shoulder
      rod(m, (.150, -.270, .20), (.158, -.262, .34), .004, 'car_dark', 8)    # its aerial
      m.box(.185, .235, -.20, -.05, -.36, -.14, 'car_dark', scale=.15)       # tablet pouch on the hip
      for k in range(3): rod(m, (-.205, -.17, -.20), (-.215 + k * .012, -.18, -.27 - k * .012), .0035, 'brushed', 6)
      # lanyard and identity card
      rod(m, (-.055, -.20, .26), (-.012, -.292, .02), .005, 'car_dark', 6); rod(m, (.055, -.20, .26), (.012, -.292, .02), .005, 'car_dark', 6)
      m.box(-.038, .038, -.300, -.292, -.075, .025, 'flat_staff_card', r=(0, 0, 1, 1))
      for i in range(len(m.p)):
          pts, mat, uv, ns = m.p[i]; m.p[i] = ([V3((q[0], q[1], q[2] + dy)) for q in pts], mat, uv, ns)
      # navy uniform cap with a peak and a small badge
      shell(-.12, [(.107, .117, cap), (.111, .121, cap + .045), (.102, .112, cap + .095), (.078, .086, cap + .128), (.036, .042, cap + .148), (.004, .004, cap + .152)], 'soft_staff_cap', (0, 0, 1, 1), 26)
      slab(m, (-.080, -.228, cap + .012), (.160, 0, 0), (0, -.082, -.016), (0, 0, -.006), 'soft_staff_cap')
      m.box(-.018, .018, -.242, -.232, cap + .035, cap + .075, 'brushed', scale=.08)
  return build
def build(m): agent()(m)
PIECES = {'ask_staff_woman': agent(-.13, .35)}
def paint():
    cloth = (.92 + .12 * noise(512, 1024, [(18, 1), (4, .5), (1, .3)], 7))[..., None]
    im = Image.fromarray((np.clip(np.full((512, 1024, 3), (.96, .78, .08), 'f4') * cloth, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
    navy = (24, 34, 74)
    d.rectangle((0, 0, 1024, 18), fill=navy); d.rectangle((0, 486, 1024, 512), fill=navy)          # neck and hem trim
    for x in (92, 420, 604, 932): d.rectangle((x, 0, x + 13, 190), fill=navy)                      # armhole binding
    d.polygon([(724, 0), (812, 0), (774, 150), (762, 150)], fill=(150, 178, 214))  # shirt and collar in the open neck
    d.polygon([(724, 0), (768, 0), (762, 60)], fill=(24, 34, 74)); d.polygon([(812, 0), (768, 0), (774, 60)], fill=(24, 34, 74))
    d.rectangle((762, 130, 774, 512), fill=navy)                                                      # the zip, centre front
    for y in range(140, 500, 14): d.line((764, y, 772, y), fill=(190, 196, 205), width=3)
    for y in (250, 380):   # two silver stripes round the body
        d.rectangle((0, y, 1024, y + 34), fill=(208, 216, 222)); d.rectangle((0, y, 1024, y + 6), fill=navy); d.rectangle((0, y + 28, 1024, y + 34), fill=navy)
    for x in (150, 362, 662, 874): d.rectangle((x, 0, x + 34, 255), fill=(208, 216, 222))   # and over the shoulders, front and back
    for text, cx, y, size in (('CUSTOMER', 256, 120, 58), ('SERVICE', 256, 182, 58), ('CUSTOMER SERVICE', 660, 105, 22)):
        f = font(size); d.text((cx - d.textlength(text, font=f) / 2, y), text, font=f, fill=navy)
    r = np.random.default_rng(5)
    for _ in range(500):
        x, y = r.integers(0, 1024), r.integers(330, 512); d.point((x, y), fill=(150, 128, 60))
    card = Image.new('RGB', (128, 160), (238, 240, 244)); e = ImageDraw.Draw(card)
    e.rectangle((0, 0, 128, 34), fill=navy); e.rectangle((34, 46, 94, 104), fill=(170, 182, 196)); e.ellipse((50, 54, 78, 82), fill=(128, 96, 78)); e.polygon([(38, 104), (90, 104), (78, 84), (50, 84)], fill=(40, 48, 80))
    for k in range(3): e.line((18, 118 + k * 12, 110, 118 + k * 12), fill=(90, 96, 110), width=4)
    return {'soft_staff_vest': im, 'flat_staff_card': card, 'soft_staff_cap': np.full((128, 128, 3), (.07, .09, .20), 'f4') * (.9 + .15 * noise(128, 128, [(8, 1)], 4))[..., None]}
