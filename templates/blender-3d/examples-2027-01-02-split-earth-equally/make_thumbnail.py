from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
F = '/home/claude/work/split-earth/out3d/frames/'
BIG = '/usr/share/fonts/truetype/google-fonts/ofl/archivoblack/ArchivoBlack-Regular.ttf'
YEL, NAVY, ORANGE, WHITE = (255, 216, 77), (12, 22, 52), (255, 138, 31), (255, 255, 255)


def grade(im):
    im = ImageEnhance.Contrast(im).enhance(1.08); return ImageEnhance.Color(im).enhance(1.15)


def text_block(d, xy, lines, size, fill=None, anchor='mm', stroke=10):
    f = ImageFont.truetype(BIG, size); x, y = xy
    for i, (t, c) in enumerate(lines):
        d.text((x, y + i * size * 1.08), t, font=f, fill=c, anchor=anchor, stroke_width=stroke, stroke_fill=NAVY)


def panel(d, box, r=40, fill=(12, 22, 52, 205), outline=None, w=0):
    d.rounded_rectangle(box, r, fill=fill, outline=outline, width=w)


# ---------------- vertical 1080x1920 (Shorts feed)
g = grade(Image.open(F + '00030.png').convert('RGB').resize((1080, 1920), Image.LANCZOS))
ov = Image.new('RGBA', g.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
panel(d, (40, 200, 1040, 560))
text_block(d, (540, 305), [('SPLIT EARTH', WHITE), ('8 BILLION WAYS?', YEL)], 92)
ring = Image.open(F + '00760.png').convert('RGB').crop((10, 380, 215, 600)).resize((420, 451), Image.LANCZOS)
ring = grade(ring)
g = Image.alpha_composite(g.convert('RGBA'), ov)
d = ImageDraw.Draw(g)
d.rounded_rectangle((585, 1255, 1035, 1800), 36, fill=ORANGE)
g.paste(ring, (600, 1270))
panel(d, (600, 1700, 1020, 1785), r=28)
text_block(d, (810, 1743), [('YOUR GOLD?', YEL)], 58, YEL, stroke=0)
g.convert('RGB').save('/home/claude/work/thumb/thumb-vertical.jpg', quality=90)

# ---------------- horizontal 1280x720 (watch page / search)
bgf = grade(Image.open(F + '00030.png').convert('RGB'))
globe = bgf.crop((0, 300, 540, 960)).resize((590, 721), Image.LANCZOS)
cow = grade(Image.open(F + '00470.png').convert('RGB')).crop((0, 250, 540, 814)).resize((690, 720), Image.LANCZOS)
c = Image.new('RGB', (1280, 720), NAVY)
c.paste(cow, (590, 0)); c.paste(globe, (0, 0))
ov = Image.new('RGBA', c.size, (0, 0, 0, 0)); d = ImageDraw.Draw(ov)
panel(d, (615, 30, 1250, 240), r=34)
text_block(d, (932, 95), [('EARTH SPLIT', WHITE), ('8 BILLION WAYS', YEL)], 68, WHITE, stroke=6)
c = Image.alpha_composite(c.convert('RGBA'), ov); d = ImageDraw.Draw(c)
d.rounded_rectangle((900, 450, 1250, 690), 30, fill=ORANGE)
c.paste(ring.resize((215, 231), Image.LANCZOS), (915, 455))
text_block(d, (1180, 570), [('27', YEL), ('g', WHITE)], 60, YEL, stroke=6)
c.convert('RGB').save('/home/claude/work/thumb/thumb-16x9.jpg', quality=90)
