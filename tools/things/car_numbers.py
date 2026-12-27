# One plate and ten digits. The game puts four of them on every plate, so every car can have its own number.
def plate(wide, tall):
    def build(m):
        m.box(-.006, .006, -wide / 2, wide / 2, 0, tall, 'flat_car_numbers', r=(0, .55, .45, 1))
        m.side(.007, -wide / 2, wide / 2, 0, tall, 'flat_car_numbers', (0, .55, .45, 1), 1)
        return []
    return build
def digit(i, tall=.175):
    def build(m):
        m.side(0, -tall/3, tall/3, 0, tall, 'flat_car_numbers_digits', (i / 10, 0, (i + 1) / 10, 1), 1)
        return []
    return build
PIECES = {'car_numbers_wide': plate(.60, .225), 'car_numbers_narrow': plate(.50, .19), 'car_numbers_inside': plate(.34, .13)}
PIECES.update({f'car_numbers_{i}': digit(i) for i in range(10)})
PIECES.update({f'car_numbers_small_{i}': digit(i, .105) for i in range(10)})
def paint():
    # black enamel, worn at the edges, with a screw in each corner
    a = np.full((256, 512, 3), .045, 'f4') * (.75 + .5 * noise(256, 512, [(60, 1), (8, .7), (2, .4)], 12))[..., None]
    im = Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')); d = ImageDraw.Draw(im)
    d.rectangle((4, 144, 226, 252), outline=(92, 92, 94), width=3)
    for x, y in ((16, 158), (214, 158), (16, 238), (214, 238)):
        d.ellipse((x - 6, y - 6, x + 6, y + 6), fill=(150, 148, 142)); d.line((x - 4, y + 2, x + 4, y - 2), fill=(70, 70, 72), width=3)
    digits = Image.new('RGB', (1024, 128), (12, 12, 13)); q = ImageDraw.Draw(digits)
    for i in range(10):
        q.text(((i + .5) * 102.4, 66), str(i), font=font(112), fill=(238, 238, 232), anchor='mm')
    g = np.asarray(digits).astype('f4') / 255; g *= (.82 + .18 * noise(128, 1024, [(50, 1), (6, .6)], 4))[..., None]
    return {'flat_car_numbers': im, 'flat_car_numbers_digits': g * .82}
