#!/usr/bin/env python3
"""Render the front page for 'The World in One Image — 5 December 2026'.

Deterministic: fixed layout, fixed text, no clock, no randomness, no
environment reads. Running it twice produces a byte-identical PNG.
"""
import os

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
MARGIN = 40
CONTENT_W = W - 2 * MARGIN

PAPER = (248, 245, 238)
INK = (26, 26, 26)
RED = (163, 22, 33)
NAVY = (22, 38, 63)
NAVY_LIGHT = (38, 62, 96)
SEA = (16, 28, 46)
GRAY = (107, 107, 102)
JET = (214, 219, 226)
SUN = (232, 217, 160)
RULE = (26, 26, 26)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"


def font(name, size):
    return ImageFont.truetype(os.path.join(FONT_DIR, name), size)


SERIF_B = "DejaVuSerif-Bold.ttf"
SERIF = "DejaVuSerif.ttf"
SANS_B = "DejaVuSans-Bold.ttf"
SANS = "DejaVuSans.ttf"
SANS_I = "DejaVuSans.ttf"  # no oblique sans on this machine; plain sans for captions


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap measured with the real font; returns a list of lines."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=fnt) <= max_w:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def fit_size(draw, text, fnt_name, start, max_w, minimum=20):
    """Largest size <= start at which the text fits max_w on one line."""
    size = start
    while size > minimum:
        fnt = font(fnt_name, size)
        if draw.textlength(text, font=fnt) <= max_w:
            return fnt
        size -= 2
    return font(fnt_name, minimum)


def draw_panel(draw):
    """Stylised night scene over the Gulf: sky, sea, jet, rescue boat."""
    x0, y0, x1, y1 = MARGIN, 388, W - MARGIN, 540
    draw.rectangle([x0, y0, x1, y1], fill=NAVY)
    # horizon glow bands
    draw.rectangle([x0, y0 + 96, x1, y0 + 116], fill=NAVY_LIGHT)
    draw.rectangle([x0, y0 + 116, x1, y1], fill=SEA)
    # pale sun low over the water
    draw.ellipse([x0 + 52, y0 + 34, x0 + 108, y0 + 90], fill=SUN)
    # clouds
    draw.ellipse([x0 + 300, y0 + 30, x0 + 420, y0 + 52], fill=(52, 74, 106))
    draw.ellipse([x0 + 620, y0 + 44, x0 + 740, y0 + 64], fill=(52, 74, 106))
    # jet silhouette, nose to the right, banking down toward the sea
    bx, by = x0 + 560, y0 + 52
    body = [
        (bx, by + 6), (bx + 150, by - 2), (bx + 236, by + 8),
        (bx + 150, by + 14), (bx + 60, by + 18), (bx + 18, by + 16),
        (bx, by + 10),
    ]
    draw.polygon(body, fill=JET)
    # swept wing
    draw.polygon(
        [(bx + 88, by + 10), (bx + 138, by + 50), (bx + 112, by + 50),
         (bx + 76, by + 14)],
        fill=(186, 193, 202),
    )
    # tail fin
    draw.polygon(
        [(bx + 34, by + 8), (bx + 58, by - 22), (bx + 74, by + 6)],
        fill=(186, 193, 202),
    )
    # rescue drone boat on the water
    hx, hy = x0 + 180, y0 + 128
    draw.rectangle([hx, hy, hx + 92, hy + 12], fill=(226, 230, 235))
    draw.rectangle([hx + 40, hy - 12, hx + 48, hy], fill=(226, 230, 235))
    # wake lines
    for i, (wx, ww) in enumerate([(hx - 70, 54), (hx - 46, 34), (hx - 96, 30)]):
        draw.line([wx, hy + 4 + i * 5, wx + ww, hy + 4 + i * 5],
                  fill=(120, 140, 170), width=2)
    # thin frame
    draw.rectangle([x0, y0, x1, y1], outline=INK, width=2)


def main():
    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    # top rule
    d.line([MARGIN, 26, W - MARGIN, 26], fill=RULE, width=2)

    # masthead
    mast = font(SERIF_B, 58)
    title = "THE WORLD IN ONE IMAGE"
    d.text(((W - d.textlength(title, font=mast)) / 2, 40), title,
           font=mast, fill=INK)
    date_f = font(SANS_B, 20)
    dateline = "SATURDAY, 5 DECEMBER 2026"
    d.text(((W - d.textlength(dateline, font=date_f)) / 2, 112), dateline,
           font=date_f, fill=INK)

    # double rule under the masthead
    d.line([MARGIN, 146, W - MARGIN, 146], fill=RULE, width=3)
    d.line([MARGIN, 152, W - MARGIN, 152], fill=RULE, width=1)

    # ---- lead story ----
    kick = font(SANS_B, 19)
    d.text((MARGIN, 168), "MIDDLE EAST  ·  STRAIT OF HORMUZ", font=kick, fill=RED)

    head = fit_size(d, "F-16 DOWN IN THE GULF", SERIF_B, 74, CONTENT_W)
    d.text((MARGIN, 196), "F-16 DOWN IN THE GULF", font=head, fill=INK)

    dek_f = font(SANS, 23)
    dek = ("A U.S. fighter jet went down near the Strait of Hormuz on Friday "
           "and its pilot was pulled from the water by an unmanned drone boat. "
           "President Trump says the pilot is in “great shape”; it is still "
           "unclear whether the jet was shot down.")
    y = 282
    for line in wrap(d, dek, dek_f, CONTENT_W):
        d.text((MARGIN, y), line, font=dek_f, fill=INK)
        y += 30

    draw_panel(d)

    cap_f = font(SANS_I, 15)
    caption = "A U.S. F-16 went down near the Strait of Hormuz on Friday. — WSJ · Reuters"
    d.text((MARGIN, 548), caption, font=cap_f, fill=GRAY)

    d.line([MARGIN, 578, W - MARGIN, 578], fill=RULE, width=2)

    # ---- two secondary stories ----
    col_w = (CONTENT_W - 24) // 2
    col_x = [MARGIN, MARGIN + col_w + 24]

    stories = [
        ("PAKISTAN", "HOSTAGES SEIZED AT PAKISTAN MINE",
         "Militants stormed Barrick’s Reko Diq copper-gold camp in "
         "Balochistan early on Saturday, taking hostages including foreign "
         "nationals. Troops launched a rescue operation.",
         "Reuters · AP"),
        ("CHINA", "TUNNEL FIRE KILLS 26 IN CHINA",
         "A truck caught fire in the Jikeng tunnel on the Shenyang-Haikou "
         "expressway in Fujian late on Friday, trapping vehicles in thick "
         "smoke. Most of the dead were passengers on a bus behind it.",
         "Reuters · CCTV"),
    ]
    for (x, (kick_t, head_t, body_t, src_t)) in zip(col_x, stories):
        d.text((x, 594), kick_t, font=kick, fill=RED)
        head_f = font(SERIF_B, 33)
        hy = 620
        for line in wrap(d, head_t, head_f, col_w):
            d.text((x, hy), line, font=head_f, fill=INK)
            hy += 40
        body_f = font(SANS, 19)
        by = hy + 6
        for line in wrap(d, body_t, body_f, col_w):
            d.text((x, by), line, font=body_f, fill=INK)
            by += 25
        src_f = font(SANS_B, 14)
        d.text((x, by + 6), src_t, font=src_f, fill=GRAY)

    d.line([MARGIN, 830, W - MARGIN, 830], fill=RULE, width=2)

    # ---- ALSO strip ----
    d.text((MARGIN, 846), "ALSO", font=font(SANS_B, 18), fill=INK)
    also = [
        ("FORT HOOD",
         "An Army firing squad is to execute the 2009 killer today, the "
         "military’s first execution in 65 years."),
        ("TUNISIA",
         "At least 23 migrants die after a boat sinks off the coast, in the "
         "latest deadly Mediterranean crossing."),
        ("KYIV",
         "Strikes hit the capital as the West presses Moscow to set a date "
         "for peace talks."),
    ]
    a_w = (CONTENT_W - 2 * 22) // 3
    a_x = [MARGIN, MARGIN + a_w + 22, MARGIN + 2 * (a_w + 22)]
    for (x, (label, text)) in zip(a_x, also):
        d.text((x, 872), label, font=font(SANS_B, 16), fill=RED)
        body_f = font(SANS, 16)
        ay = 894
        for line in wrap(d, text, body_f, a_w):
            d.text((x, ay), line, font=body_f, fill=INK)
            ay += 21

    # footer
    d.line([MARGIN, 972, W - MARGIN, 972], fill=RULE, width=1)
    foot_f = font(SANS, 15)
    foot = "Sources: Reuters · AP · WSJ · CNN · CCTV"
    d.text(((W - d.textlength(foot, font=foot_f)) / 2, 982), foot,
           font=foot_f, fill=GRAY)

    out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "entry.png")
    img.save(out, format="PNG")
    print("wrote", out)


if __name__ == "__main__":
    main()
