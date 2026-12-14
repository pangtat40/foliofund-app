"""FolioFund logo: open folio + gold coin seal with check. 512x512 PNG."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

S = 4  # supersample
W = 512 * S
NAVY = (13, 27, 48, 255)
NAVY2 = (20, 42, 72, 255)
TEAL = (20, 184, 166, 255)
TEAL_D = (13, 148, 136, 255)
CREAM = (255, 248, 230, 255)
CREAM2 = (243, 231, 199, 255)
GOLD = (245, 183, 49, 255)
GOLD_D = (217, 149, 20, 255)
INK = (30, 58, 95, 255)
MUTED = (148, 184, 196, 255)


def sc(v):
    return v * S


img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
d = ImageDraw.Draw(img)

# rounded-square background with subtle vertical gradient
bg = Image.new("RGBA", (W, W), NAVY)
bd = ImageDraw.Draw(bg)
for y in range(W):
    t = y / W
    c = tuple(int(NAVY[i] + (NAVY2[i] - NAVY[i]) * t) for i in range(3)) + (255,)
    bd.line([(0, y), (W, y)], fill=c)
# soft teal glow top-right, gold glow bottom-left
for cx, cy, r, col in [(430, 70, 230, TEAL), (70, 450, 200, GOLD)]:
    for i in range(24, 0, -1):
        rr = sc(r) * i / 24
        lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
        ImageDraw.Draw(lay).ellipse(
            [sc(cx) - rr, sc(cy) - rr, sc(cx) + rr, sc(cy) + rr],
            fill=col[:3] + (5,))
        bg = Image.alpha_composite(bg, lay)
bd = ImageDraw.Draw(bg)
mask = Image.new("L", (W, W), 0)
ImageDraw.Draw(mask).rounded_rectangle([0, 0, W - 1, W - 1], radius=sc(104), fill=255)
img.paste(bg, (0, 0), mask)
d = ImageDraw.Draw(img)
d.rounded_rectangle([sc(3), sc(3), sc(509), sc(509)], radius=sc(101),
                    outline=(45, 90, 130, 255), width=sc(3))

# --- open book / folio ---
# cover (teal) slightly larger, offset down
cover_l = [(256, 150), (196, 122), (104, 122), (104, 368), (196, 368), (256, 396)]
cover_r = [(256, 150), (316, 122), (408, 122), (408, 368), (316, 368), (256, 396)]
d.polygon([(sc(x), sc(y)) for x, y in cover_l], fill=TEAL_D)
d.polygon([(sc(x), sc(y)) for x, y in cover_r], fill=TEAL)
# pages (cream) inset
page_l = [(256, 166), (202, 140), (122, 140), (122, 350), (202, 350), (256, 376)]
page_r = [(256, 166), (310, 140), (390, 140), (390, 350), (310, 350), (256, 376)]
d.polygon([(sc(x), sc(y)) for x, y in page_l], fill=CREAM)
d.polygon([(sc(x), sc(y)) for x, y in page_r], fill=CREAM2)
# spine line
d.line([(sc(256), sc(166)), (sc(256), sc(376))], fill=(210, 190, 150, 255), width=sc(5))
# text lines on pages (archive entries)
for i, y in enumerate([196, 230, 264, 298]):
    wdt = 78 if i % 2 == 0 else 58
    d.rounded_rectangle([sc(148), sc(y), sc(148 + wdt), sc(y + 13)],
                        radius=sc(6), fill=MUTED)
    wdt2 = 58 if i % 2 == 0 else 78
    d.rounded_rectangle([sc(286), sc(y), sc(286 + wdt2), sc(y + 13)],
                        radius=sc(6), fill=MUTED)
# small image block on left page top = scanned photo
d.rounded_rectangle([sc(148), sc(158), sc(192), sc(186)], radius=sc(6), fill=TEAL)
d.ellipse([sc(158), sc(164), sc(172), sc(178)], fill=GOLD)
d.polygon([(sc(148), sc(186)), (sc(168), sc(170)), (sc(184), sc(186))], fill=NAVY)

# --- gold coin seal overlapping bottom-right, with check ---
cx, cy, r = 368, 368, 82
d.ellipse([sc(cx - r), sc(cy - r), sc(cx + r), sc(cy + r)], fill=GOLD_D)
d.ellipse([sc(cx - r + 9), sc(cy - r + 9), sc(cx + r - 9), sc(cy + r - 9)], fill=GOLD)
d.ellipse([sc(cx - r + 24), sc(cy - r + 24), sc(cx + r - 24), sc(cy + r - 24)],
          outline=GOLD_D, width=sc(4))
# checkmark
d.line([(sc(cx - 38), sc(cy + 2)), (sc(cx - 12), sc(cy + 30)), (sc(cx + 42), sc(cy - 34))],
       fill=NAVY, width=sc(20), joint="curve")
for px, py in [(cx - 38, cy + 2), (cx - 12, cy + 30), (cx + 42, cy - 34)]:
    d.ellipse([sc(px - 10), sc(py - 10), sc(px + 10), sc(py + 10)], fill=NAVY)

out = img.resize((512, 512), Image.LANCZOS)
path = Path(__file__).parent / "logo.png"
out.save(path, optimize=True)
print(path, out.size, f"{path.stat().st_size / 1024:.0f} KB")
