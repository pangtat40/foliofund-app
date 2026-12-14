"""Render FolioFund demo video: PIL frames -> ffmpeg + voiceover. 1080x1920."""

import json
import math
import os
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

from scenes import SCENES

HERE = Path(__file__).parent
W, H, FPS = 1080, 1920, 30
GAP, LEAD, TAIL = 0.35, 0.25, 0.9

BG_TOP = (10, 22, 40)
BG_BOT = (16, 38, 60)
CARD = (20, 40, 66)
CARD_EDGE = (45, 90, 130)
TEAL = (20, 184, 166)
TEAL_D = (13, 148, 136)
GOLD = (245, 183, 49)
CREAM = (255, 248, 230)
GREEN = (52, 211, 153)
RED = (248, 113, 113)
TEXT = (244, 246, 255)
MUTED = (154, 184, 205)
DARK = (8, 18, 32)

FB = "/usr/share/fonts/truetype/noto/NotoSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/noto/NotoSans-Regular.ttf"
FS = "/usr/share/fonts/truetype/noto/NotoSans-SemiBold.ttf"
FM = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
_fonts = {}


def font(path, size):
    if (path, size) not in _fonts:
        _fonts[(path, size)] = ImageFont.truetype(path, size)
    return _fonts[(path, size)]


def ease(p):
    p = max(0.0, min(1.0, p))
    return 1 - (1 - p) ** 3


def prog(lt, t0, dur=0.55):
    return ease((lt - t0) / dur)


def make_bg():
    img = Image.new("RGB", (W, H), BG_TOP)
    for y in range(H):
        t = y / H
        c = tuple(int(BG_TOP[i] + (BG_BOT[i] - BG_TOP[i]) * t) for i in range(3))
        ImageDraw.Draw(img).line([(0, y), (W, y)], fill=c)
    for cx, cy, r, col in [(920, 240, 430, TEAL), (120, 1620, 390, GOLD)]:
        for i in range(24, 0, -1):
            rr = r * i / 24
            lay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
            ImageDraw.Draw(lay).ellipse([cx - rr, cy - rr, cx + rr, cy + rr],
                                        fill=col + (4,))
            img = Image.alpha_composite(img.convert("RGBA"), lay).convert("RGB")
    d = ImageDraw.Draw(img, "RGBA")
    for gx in range(60, W, 90):
        for gy in range(60, H, 90):
            d.ellipse([gx - 2, gy - 2, gx + 2, gy + 2], fill=(255, 255, 255, 14))
    return img


BG = make_bg()
LOGO = Image.open(HERE / "logo.png").convert("RGBA")


def layer(img, box, draw_fn, alpha, dy=0):
    if alpha <= 0.003:
        return
    x0, y0, x1, y1 = box
    lay = Image.new("RGBA", (x1 - x0, y1 - y0), (0, 0, 0, 0))
    draw_fn(ImageDraw.Draw(lay), x1 - x0, y1 - y0)
    if alpha < 0.999:
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * alpha)))
    img.paste(lay, (x0, y0 + int(dy)), lay)


def rr(d, box, rad, fill=None, outline=None, width=1):
    d.rounded_rectangle(box, radius=rad, fill=fill, outline=outline, width=width)


def text_w(d, s, f):
    return d.textbbox((0, 0), s, font=f)[2]


def center_text(d, cx, y, s, f, fill):
    d.text((cx - text_w(d, s, f) / 2, y), s, font=f, fill=fill)


def wrap(d, s, f, max_w):
    lines, cur = [], ""
    for w in s.split():
        trial = f"{cur} {w}".strip()
        if text_w(d, trial, f) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def chip(d, cx, y, s, fill, fg=DARK, fsize=34, pad=30):
    f = font(FB, fsize)
    w = text_w(d, s, f) + pad * 2
    rr(d, [cx - w / 2, y, cx + w / 2, y + fsize + 30], (fsize + 30) // 2, fill=fill)
    center_text(d, cx, y + 13, s, f, fg)
    return w


def header(img, lt, label):
    p = prog(lt, 0.0, 0.45)
    layer(img, (0, 104, W, 190),
          lambda d, w, h: chip(d, W // 2, 0, label, TEAL, fsize=36),
          p, dy=(1 - p) * -26)


def title(img, lt, lines, y=252, size=92, t0=0.12):
    p = prog(lt, t0, 0.6)

    def draw(d, w, h):
        yy = 0
        for ln in lines:
            center_text(d, W // 2, yy, ln, font(FB, size), TEXT + (255,))
            yy += int(size * 1.18)
    layer(img, (0, y, W, y + int(size * 1.18) * len(lines) + 10), draw, p,
          dy=(1 - p) * 44)


def card(img, lt, box, t0=0.35):
    p = prog(lt, t0, 0.65)
    layer(img, box,
          lambda d, w, h: rr(d, [2, 2, w - 2, h - 2], 44, fill=CARD + (255,),
                             outline=CARD_EDGE + (255,), width=3),
          p, dy=(1 - p) * 70)
    return p


def check(d, cx, cy, r, col=GREEN):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (255,))
    d.line([(cx - r * 0.45, cy + r * 0.02), (cx - r * 0.12, cy + r * 0.38),
            (cx + r * 0.5, cy - r * 0.36)], fill=DARK + (255,),
           width=max(5, r // 4), joint="curve")


def book(d, cx, cy, s=1.0, t=0.0):
    """Open folio centered at cx, cy (logo motif)."""
    bob = math.sin(t * 2.0) * 8 * s
    cy += bob

    def poly(pts, fill):
        d.polygon([(cx + x * s, cy + y * s) for x, y in pts], fill=fill + (255,))
    poly([(0, -110), (-70, -140), (-175, -140), (-175, 105), (-70, 105), (0, 135)], TEAL_D)
    poly([(0, -110), (70, -140), (175, -140), (175, 105), (70, 105), (0, 135)], TEAL)
    poly([(0, -92), (-62, -118), (-155, -118), (-155, 88), (-62, 88), (0, 114)], CREAM)
    poly([(0, -92), (62, -118), (155, -118), (155, 88), (62, 88), (0, 114)],
         (243, 231, 199))
    d.line([(cx, cy - 92 * s), (cx, cy + 114 * s)],
           fill=(210, 190, 150, 255), width=max(3, int(5 * s)))
    for i, yy in enumerate([-58, -24, 10, 44]):
        for sx, wd in [(-1, 78 if i % 2 == 0 else 56), (1, 56 if i % 2 == 0 else 78)]:
            x0 = cx + (26 if sx > 0 else -26 - wd) * s
            rr(d, [x0, cy + yy * s, x0 + wd * s, cy + (yy + 13) * s],
               int(6 * s), fill=(148, 184, 196, 255))


def coin(d, cx, cy, r, label=""):
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(217, 149, 20, 255))
    d.ellipse([cx - r + 8, cy - r + 8, cx + r - 8, cy + r - 8], fill=GOLD + (255,))
    if label:
        center_text(d, cx, cy - r * 0.42, label, font(FB, int(r * 0.85)),
                    DARK + (255,))


def browser_bar(d, x0, y0, x1, url):
    for i, c in enumerate([RED, GOLD, GREEN]):
        cx = x0 + 44 + i * 52
        d.ellipse([cx - 15, y0 + 30, cx + 15, y0 + 60], fill=c + (255,))
    rr(d, [x0 + 210, y0 + 16, x1 - 36, y0 + 76], 30, fill=DARK + (255,))
    center_text(d, (x0 + 210 + x1 - 36) // 2, y0 + 28, url, font(FS, 33),
                MUTED + (255,))


def button(img, lt, y, label, t0, fill=TEAL, fg=DARK, pulse_at=None):
    p = prog(lt, t0)
    click = 1.0
    if pulse_at and lt > pulse_at:
        click = 1.0 + 0.04 * math.sin((lt - pulse_at) * 6)

    def draw(d, w, h):
        bw, bh = int(600 * click), int(116 * click)
        x0, y0 = (w - bw) // 2, (h - bh) // 2
        rr(d, [x0, y0, x0 + bw, y0 + bh], 58, fill=fill + (255,))
        center_text(d, w // 2, y0 + 30, label, font(FB, 48), fg + (255,))
    layer(img, (80, y, W - 80, y + 150), draw, p, dy=(1 - p) * 40)


def row(img, lt, y, t0, draw_fn, x0=140, x1=W - 140, h=140):
    p = prog(lt, t0, 0.55)
    layer(img, (x0, y, x1, y + h), draw_fn, p, dy=(1 - p) * 46)


def info_row(name, sub, col=TEAL, mark="check"):
    def draw(d, w, h):
        rr(d, [2, 2, w - 2, h - 2], 32, fill=DARK + (255,),
           outline=CARD_EDGE + (255,), width=2)
        if mark == "check":
            check(d, 72, h // 2, 36, col)
        elif mark == "coin":
            coin(d, 72, h // 2, 40, "F")
        else:
            d.ellipse([36, h // 2 - 36, 108, h // 2 + 36], fill=col + (255,))
            center_text(d, 72, h // 2 - 30, mark, font(FB, 48), DARK + (255,))
        d.text((140, 24), name, font=font(FB, 46), fill=TEXT + (255,))
        d.text((140, 86), sub, font=font(FB, 40), fill=col + (255,))
    return draw


# ---------------------------------------------------------------- scenes

def sc_hook(img, lt, dur):
    header(img, lt, "FOLIOFUND · GENLAYER")
    title(img, lt, ["Archives funded", "batch by batch,", "judged on-chain"], size=88)
    p = prog(lt, 0.55, 0.7)
    layer(img, (W // 2 - 330, 620, W // 2 + 330, 1080),
          lambda d, w, h: book(d, w // 2, h // 2, s=1.55, t=lt), p,
          dy=(1 - p) * 60)
    for i, (label, cx, cy) in enumerate(
            [("Batch #12", 250, 660), ("APPROVED", 838, 780), ("Batch #13", 262, 980)]):
        pp = prog(lt, 1.6 + i * 0.55)
        bob = math.sin(lt * 2.6 + i * 1.7) * 10

        def draw(d, w, h, label=label):
            chip(d, w // 2, 8, label, GOLD if "APPR" in label else TEAL, fsize=38)
        layer(img, (cx - 190, int(cy + bob), cx + 190, int(cy + bob) + 96),
              draw, pp)
    p2 = prog(lt, 3.4, 0.6)

    def draw_total(d, w, h):
        rr(d, [2, 2, w - 2, h - 2], 40, fill=CARD + (255,),
           outline=TEAL + (255,), width=3)
        center_text(d, w // 2, 28, "FolioFund", font(FB, 72), TEXT + (255,))
        center_text(d, w // 2, 118, "Community archive digitization fund",
                    font(FS, 38), MUTED + (255,))
    layer(img, (130, 1150, W - 130, 1340), draw_total, p2, dy=(1 - p2) * 50)


def sc_wallet(img, lt, dur):
    header(img, lt, "STEP 1 · WALLET")
    title(img, lt, ["One-click", "demo wallet"])
    card(img, lt, (80, 520, W - 80, 1420), t0=0.35)
    p = prog(lt, 0.7)
    layer(img, (80, 520, W - 80, 760),
          lambda d, w, h: browser_bar(d, 0, 0, w, "pangtat40.github.io/foliofund-app"),
          p, dy=(1 - p) * 40)
    button(img, lt, 660, "Create demo wallet", 1.4, pulse_at=2.6)
    row(img, lt, 860, 3.2, info_row("Demo wallet ready", "0x7f3a…9c21 · Studionet",
                                    TEAL, mark="F"))
    row(img, lt, 1030, 4.1, info_row("Faucet funded", "+100 test GEN", GOLD,
                                     mark="coin"))
    p2 = prog(lt, 5.0)
    layer(img, (80, 1220, W - 80, 1330),
          lambda d, w, h: chip(d, w // 2, 0, "No real funds needed", GREEN,
                               fsize=40),
          p2, dy=(1 - p2) * 36)


def sc_campaign(img, lt, dur):
    header(img, lt, "STEP 2 · SPONSOR")
    title(img, lt, ["Sponsor a", "campaign"])
    card(img, lt, (80, 520, W - 80, 1420), t0=0.35)
    row(img, lt, 580, 0.8, info_row("Village photo archive, 1960s",
                                    "Digitization goal", TEAL, mark="1"))
    row(img, lt, 750, 1.7, info_row("Campaign budget", "500 GEN in escrow",
                                    GOLD, mark="coin"))
    row(img, lt, 920, 2.6, info_row("Price per batch", "25 GEN / approved batch",
                                    TEAL, mark="check"))
    button(img, lt, 1120, "Create campaign", 3.6, pulse_at=4.8)
    p = prog(lt, 5.6)
    layer(img, (80, 1300, W - 80, 1400),
          lambda d, w, h: center_text(d, w // 2, 0, "Funds locked in the contract",
                                      font(FS, 40), MUTED + (255,)),
          p)


def sc_submit(img, lt, dur):
    header(img, lt, "STEP 3 · ARCHIVIST")
    title(img, lt, ["Submit a", "batch manifest"])
    card(img, lt, (80, 520, W - 80, 1420), t0=0.35)
    p = prog(lt, 0.7)
    layer(img, (W // 2 - 300, 560, W // 2 + 300, 940),
          lambda d, w, h: book(d, w // 2, h // 2, s=1.25, t=lt), p,
          dy=(1 - p) * 50)
    row(img, lt, 970, 1.9, info_row("manifest.json", "48 scans · checksums · notes",
                                    TEAL, mark="F"))
    button(img, lt, 1150, "Submit manifest URL", 3.0, pulse_at=4.2)
    p2 = prog(lt, 5.0)
    layer(img, (80, 1320, W - 80, 1410),
          lambda d, w, h: chip(d, w // 2, 0, "Batch #12 · PENDING", GOLD, fsize=38),
          p2, dy=(1 - p2) * 34)


def sc_verdict(img, lt, dur):
    header(img, lt, "STEP 4 · VALIDATORS + LLM")
    title(img, lt, ["Judged by", "consensus"])
    card(img, lt, (80, 520, W - 80, 1440), t0=0.35)
    steps = [("Validators fetch manifest", "Same URL, every node", TEAL, "1"),
             ("LLM checks the batch", "Quality · completeness · dupes", GOLD, "2"),
             ("Equivalence consensus", "Validators must agree", TEAL, "3")]
    for i, (name, sub, col, mark) in enumerate(steps):
        row(img, lt, 580 + i * 165, 0.8 + i * 1.1, info_row(name, sub, col, mark))
    verdicts = [("APPROVE", GREEN), ("CORRECT", GOLD),
                ("REJECT", RED), ("DUPLICATE", MUTED)]
    for i, (label, col) in enumerate(verdicts):
        pp = prog(lt, 4.4 + i * 0.5)
        big = label == "APPROVE"
        scale = 1.0 + (0.10 * math.sin(max(0.0, lt - 6.6) * 5) if big and lt > 6.6 else 0)

        def draw(d, w, h, label=label, col=col, big=big, scale=scale):
            chip(d, w // 2, int(20 - 20 * scale), label, col,
                 fsize=int((44 if big else 36) * scale))
        layer(img, (110 + (i % 2) * 450, 1100 + (i // 2) * 130,
                    110 + (i % 2 + 1) * 450, 1100 + (i // 2) * 130 + 120), draw, pp,
              dy=(1 - pp) * 34)


def sc_payout(img, lt, dur):
    header(img, lt, "STEP 5 · FINALIZE")
    title(img, lt, ["Challenge window,", "then payout"], size=84)
    card(img, lt, (80, 520, W - 80, 1420), t0=0.35)
    row(img, lt, 580, 0.8, info_row("Bonded challenges open", "Anyone can dispute",
                                    GOLD, mark="!"))
    # progress bar for challenge window
    p = prog(lt, 1.9)

    def draw_bar(d, w, h):
        rr(d, [60, 20, w - 60, 76], 28, fill=DARK + (255,),
           outline=CARD_EDGE + (255,), width=2)
        frac = ease((lt - 2.2) / 2.6)
        if frac > 0.02:
            rr(d, [66, 26, 66 + (w - 132) * frac, 70], 22, fill=TEAL + (255,))
        center_text(d, w // 2, 96, "Challenge window closing…", font(FS, 38),
                    MUTED + (255,))
    layer(img, (110, 760, W - 110, 920), draw_bar, p, dy=(1 - p) * 40)
    row(img, lt, 950, 4.6, info_row("Batch finalized", "No valid challenge", GREEN))
    row(img, lt, 1120, 5.5, info_row("Archivist paid", "+25 GEN automatically",
                                     GOLD, mark="coin"))


def sc_outro(img, lt, dur):
    header(img, lt, "FOLIOFUND")
    title(img, lt, ["Preserving history,", "one verified", "batch at a time"],
          size=80, y=240)
    p = prog(lt, 0.8, 0.7)
    logo = LOGO.resize((330, 330), Image.LANCZOS)
    if p > 0.003:
        lay = logo.copy()
        lay.putalpha(lay.getchannel("A").point(lambda v: int(v * p)))
        img.paste(lay, (W // 2 - 165, int(620 + (1 - p) * 50)), lay)
    row(img, lt, 1000, 2.2, info_row("Pro-rata refunds", "Unused funds return to sponsors",
                                     TEAL, mark="coin"), h=140)
    p2 = prog(lt, 3.4, 0.65)

    def draw_cta(d, w, h):
        rr(d, [2, 2, w - 2, h - 2], 48, fill=TEAL + (255,))
        center_text(d, w // 2, 26, "pangtat40.github.io/foliofund-app",
                    font(FB, 44), DARK + (255,))
        center_text(d, w // 2, 100, "Contract 0xeEB23d…27E7C · Studionet",
                    font(FM, 36), (10, 60, 55, 255))
    layer(img, (70, 1190, W - 70, 1370), draw_cta, p2, dy=(1 - p2) * 54)


DRAW = {"hook": sc_hook, "wallet": sc_wallet, "campaign": sc_campaign,
        "submit": sc_submit, "verdict": sc_verdict, "payout": sc_payout,
        "outro": sc_outro}


def subtitle(img, scene, lt, dur):
    words = scene["subs"].split()
    chunks, cur = [], []
    for w in words:
        cur.append(w)
        if len(cur) >= 7:
            chunks.append(cur)
            cur = []
    if cur:
        if chunks and len(cur) <= 2:
            chunks[-1] += cur
        else:
            chunks.append(cur)
    total = sum(len(c) for c in chunks)
    acc, current = 0, chunks[-1]
    for c in chunks:
        if lt <= (acc + len(c)) / total * dur:
            current = c
            break
        acc += len(c)
    d = ImageDraw.Draw(img, "RGBA")
    f = font(FB, 47)
    lines = wrap(d, " ".join(current), f, W - 200)
    lh = 62
    box_h = lh * len(lines) + 44
    y1 = H - 120
    y0 = y1 - box_h
    rr(d, [56, y0, W - 56, y1], 36, fill=(4, 10, 18, 205))
    for i, ln in enumerate(lines):
        center_text(d, W // 2, y0 + 24 + i * lh, ln, f, TEXT + (255,))


def main():
    durations = json.loads((HERE / "durations.json").read_text())
    starts, t = [], LEAD
    for s in SCENES:
        starts.append(t)
        t += durations[s["id"]] + GAP
    total = t - GAP + TAIL
    print(f"total {total:.2f}s, starts {[round(s, 2) for s in starts]}")

    def render_frame(time):
        idx = max(i for i, st in enumerate(starts) if time >= st - LEAD)
        scene = SCENES[idx]
        lt = time - starts[idx]
        dur = durations[scene["id"]]
        img = BG.copy()
        DRAW[scene["id"]](img, max(lt, 0.0), dur)
        if 0 <= lt <= dur + GAP:
            subtitle(img, scene, min(max(lt, 0.0), dur), dur)
        if idx + 1 < len(SCENES) and lt > dur + GAP - 0.32:
            nxt = SCENES[idx + 1]
            img2 = BG.copy()
            DRAW[nxt["id"]](img2, 0.0, durations[nxt["id"]])
            img = Image.blend(img, img2, ease((lt - (dur + GAP - 0.32)) / 0.32))
        return img

    if os.environ.get("SAMPLES"):
        out_dir = HERE / "frames"
        out_dir.mkdir(exist_ok=True)
        for i, s in enumerate(SCENES):
            for frac in (0.45, 0.85):
                tt = starts[i] + durations[s["id"]] * frac
                render_frame(tt).save(out_dir / f"{s['id']}-{int(frac * 100)}.png")
        print("samples saved")
        return

    out = HERE / "foliofund-demo.mp4"
    audio_inputs, filters = [], []
    for i, s in enumerate(SCENES):
        audio_inputs += ["-i", str(HERE / "audio" / f"{s['id']}.mp3")]
        delay = int(starts[i] * 1000)
        filters.append(f"[{i + 1}:a]adelay={delay}|{delay}[a{i}]")
    mix = "".join(f"[a{i}]" for i in range(len(SCENES)))
    filters.append(f"{mix}amix=inputs={len(SCENES)}:normalize=0,"
                   f"alimiter=limit=0.95[aout]")
    cmd = ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
           "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
           *audio_inputs,
           "-filter_complex", ";".join(filters),
           "-map", "0:v", "-map", "[aout]",
           "-c:v", "libx264", "-preset", "medium", "-crf", "20",
           "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
           "-t", f"{total:.3f}", "-movflags", "+faststart", str(out)]
    proc = subprocess.Popen(cmd, stdin=subprocess.PIPE,
                            stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
    n_frames = int(total * FPS)
    for n in range(n_frames):
        proc.stdin.write(render_frame(n / FPS).tobytes())
        if n % 300 == 0:
            print(f"frame {n}/{n_frames}", flush=True)
    proc.stdin.close()
    err = proc.stderr.read().decode()
    proc.wait()
    if proc.returncode != 0:
        print(err[-2000:], file=sys.stderr)
        sys.exit("ffmpeg failed")
    print("wrote", out, f"{out.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()
