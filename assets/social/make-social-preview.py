"""Social preview card, 1280x640, for github.com/swashbuckler999/decision-ledger.

GitHub crops social cards, so all content stays inside an 80px (=40pt @2x)
safe area; only the background treatment is allowed to bleed to the edge.
Verified at the bottom of this file rather than by eye.
"""
from PIL import Image, ImageDraw, ImageFilter, ImageFont

W, H, SAFE = 1280, 640, 80
BG     = (9, 11, 14)
INK    = (245, 242, 236)
BODY   = (196, 203, 211)
MUTED  = (126, 136, 147)
DIM    = (92, 101, 112)
AMBER  = (226, 167, 86)
ROSE   = (206, 136, 136)
FONTS  = "C:/Windows/Fonts/"
DECOR  = True


def _f(file, size, variation):
    f = ImageFont.truetype(FONTS + file, size)
    try:
        f.set_variation_by_name(variation)
    except Exception:
        pass
    return f


def mono(size, weight="Regular"):
    return _f("CascadiaMono.ttf", size, weight)


def serif(size, weight="Text"):
    return _f("SitkaVF.ttf", size, weight)


class Card:
    """A canvas that can draw genuinely translucent shapes.

    ImageDraw writes alpha rather than blending it, so a 6%-white fill drawn
    straight onto the canvas lands as solid white. Every translucent element
    goes onto its own layer and is composited.
    """

    def __init__(self):
        self.img = Image.new("RGBA", (W, H), BG + (255,))
        if DECOR:
            self._background()
        self.d = ImageDraw.Draw(self.img)

    def _background(self):
        # one soft warm pool behind the wordmark, not a stain across the floor
        glow = Image.new("L", (W, H), 0)
        ImageDraw.Draw(glow).ellipse((190, -150, 1090, 470), fill=52)
        self.img.paste(Image.new("RGB", (W, H), (168, 118, 56)), (0, 0),
                       glow.filter(ImageFilter.GaussianBlur(165)))
        # ledger ruling, barely there
        self.veil((0, 0, W, H), lambda dr: [
            dr.line((0, y, W, y), fill=(255, 255, 255, 6)) for y in range(0, H, 34)])
        # bound edge
        ImageDraw.Draw(self.img).rectangle((0, 0, W, 5), fill=AMBER)

    def veil(self, _box, paint):
        layer = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        paint(ImageDraw.Draw(layer))
        self.img = Image.alpha_composite(self.img, layer)
        self.d = ImageDraw.Draw(self.img)

    def chip(self, box, radius=10, fill=(255, 255, 255, 16), line=(255, 255, 255, 38)):
        self.veil(box, lambda dr: dr.rounded_rectangle(
            box, radius=radius, fill=fill, outline=line, width=1))

    def width(self, text, font):
        return self.d.textbbox((0, 0), text, font=font)[2]

    def text(self, xy, text, font, fill):
        self.d.text(xy, text, font=font, fill=fill)

    def centre(self, y, text, font, fill):
        self.text(((W - self.width(text, font)) // 2, y), text, font, fill)

    def dot(self, x, y, colour, r=5):
        self.d.ellipse((x - r, y - r, x + r, y + r), fill=colour)

    def out(self):
        return self.img.convert("RGB")


ROWS = [("ADR-0065", "accepted", AMBER),
        ("REJ-0012", "reversed", ROSE),
        ("ADR-0066", "accepted", AMBER)]


def variant_a():
    """Centred. Nothing to crop badly, reads down to a favicon."""
    c = Card()
    c.centre(104, "C L A U D E   C O D E   P L U G I N", mono(18, "SemiLight"), DIM)
    c.centre(150, "decision-ledger", mono(86, "Bold"), INK)
    c.d.line((W // 2 - 40, 276, W // 2 + 40, 276), fill=AMBER, width=4)
    c.centre(312, "Project memory that outlives the conversation.", serif(36), BODY)

    fid, fst = mono(22, "SemiBold"), mono(22, "Light")
    pad, gap = 20, 34
    widths = [pad + 16 + c.width(i, fid) + 13 + c.width(s, fst) + pad for i, s, _ in ROWS]
    x = (W - (sum(widths) + gap * (len(ROWS) - 1))) // 2
    for (rid, st, col), bw in zip(ROWS, widths):
        c.chip((x, 402, x + bw, 452))
        c.dot(x + pad + 4, 427, col)
        cx = x + pad + 17
        c.text((cx, 414), rid, fid, (211, 217, 225))
        c.text((cx + c.width(rid, fid) + 13, 414), st, fst, MUTED)
        x += bw + gap

    c.centre(492, "Every decision, and every rejection, with the reason it lost.",
             serif(27), MUTED)
    return c.out()


def variant_b():
    """Editorial. Identity left, the ledger itself as a quiet panel right."""
    c = Card()
    L = 92
    c.text((L, 112), "C L A U D E   C O D E   P L U G I N", mono(17, "SemiLight"), DIM)
    head = mono(64, "Bold")
    c.text((L, 152), "decision-", head, INK)
    c.text((L + c.width("decision-", head), 152), "ledger", head, AMBER)
    c.d.line((L, 252, L + 54, 252), fill=(126, 136, 147), width=3)
    for i, line in enumerate(["Project memory that", "outlives the conversation."]):
        c.text((L, 290 + i * 48), line, serif(37), BODY)
    for i, line in enumerate(["Every decision, and every rejection,", "with the reason it lost."]):
        c.text((L, 420 + i * 34), line, serif(25), MUTED)
    c.text((L, 516), "github.com/swashbuckler999/decision-ledger", mono(19, "SemiLight"), DIM)

    x0, y0, x1, y1 = 760, 150, 1190, 502
    c.chip((x0, y0, x1, y1), radius=16, fill=(255, 255, 255, 12), line=(255, 255, 255, 34))
    c.text((x0 + 28, y0 + 26), "docs/project-memory/", mono(18, "SemiLight"), DIM)
    c.veil((x0, y0, x1, y1), lambda dr: dr.line(
        (x0 + 28, y0 + 64, x1 - 28, y0 + 64), fill=(255, 255, 255, 30), width=1))
    rows = ROWS + [("ADR-0067", "accepted", AMBER)]
    for i, (rid, st, col) in enumerate(rows):
        y = y0 + 98 + i * 60
        c.dot(x0 + 34, y + 12, col)
        c.text((x0 + 56, y), rid, mono(26, "SemiBold"), (219, 225, 232))
        c.text((x1 - 28 - c.width(st, mono(22, "Light")), y + 4), st, mono(22, "Light"), MUTED)
    return c.out()


if __name__ == "__main__":
    import sys
    me = sys.modules[__name__]
    for name, fn in (("a", variant_a), ("b", variant_b)):
        fn().save(f"preview-{name}.png")
        me.DECOR, bg = False, BG
        me.BG = (0, 0, 0)
        bb = fn().getbbox()
        me.DECOR, me.BG = True, bg
        ok = bb[0] >= SAFE and bb[1] >= SAFE and bb[2] <= W - SAFE and bb[3] <= H - SAFE
        print(f"variant {name}: content {bb}  margins L{bb[0]} T{bb[1]} "
              f"R{W-bb[2]} B{H-bb[3]}  safe({SAFE}px): {ok}")
