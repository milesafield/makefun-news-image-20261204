#!/usr/bin/env python3
"""The Daily Globe — front page of Friday 4 December 2026.

Draws a newspaper front page with PIL and writes it to /output/entry.png.
Deterministic: no clock, no randomness, no network. If PIL is missing,
copies the bundled entry.png instead (same bytes this program draws).
"""

import os
import shutil
import sys

W, H = 1024, 1024
PAPER = (253, 252, 247)
INK = (22, 21, 19)
RED = (163, 22, 33)
GREY = (90, 86, 80)
ORANGE = (214, 90, 30)
FLAME = (232, 140, 40)
SMOKE = (150, 146, 140)

LIB = "/usr/share/fonts/truetype/liberation/"
DEJAVU = "/usr/share/fonts/truetype/dejavu/"


def load_font(basename, size):
    """Liberation first, DejaVu as fallback, default bitmap font last."""
    from PIL import ImageFont

    for base in (LIB, DEJAVU):
        path = os.path.join(base, basename)
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except OSError:
                continue
    return ImageFont.load_default()


def wrap(draw, text, font, width):
    """Split text into lines that fit width (greedy, by words)."""
    lines = []
    for para in text.split("\n"):
        words = para.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for word in words[1:]:
            trial = cur + " " + word
            if draw.textlength(trial, font=font) <= width:
                cur = trial
            else:
                lines.append(cur)
                cur = word
        lines.append(cur)
    return lines


def draw_centered(draw, y, text, font, fill=INK):
    draw.text((W // 2, y), text, font=font, fill=fill, anchor="ma")


def rule(draw, y, x0=40, x1=984, width=1, fill=INK):
    draw.line([(x0, y), (x1, y)], fill=fill, width=width)


def draw_tanker(draw, x, y, w, h):
    """Small pictogram: tanker on waves with flame and smoke.

    All parts stay inside the (x, y, w, h) box; h is 120.
    """
    import math
    # smoke puffs
    for cx, cy, r in ((x + w * 0.42, y + 12, 14),
                      (x + w * 0.55, y + 6, 18),
                      (x + w * 0.68, y + 14, 12)):
        draw.ellipse([cx - r, cy - r, cx + r, cy + r], fill=SMOKE)
    # flames above mid-ship
    fx = x + w * 0.48
    fy = y + 62
    draw.polygon([(fx - 26, fy), (fx - 8, fy - 24), (fx + 2, fy - 2),
                  (fx + 14, fy - 28), (fx + 30, fy)], fill=FLAME)
    draw.polygon([(fx - 14, fy), (fx - 4, fy - 10), (fx + 4, fy + 2),
                  (fx + 12, fy - 12), (fx + 18, fy)], fill=ORANGE)
    # hull
    hull_top = y + 62
    hull_bot = y + 88
    draw.polygon([(x + 6, hull_top), (x + w - 6, hull_top),
                  (x + w - 26, hull_bot), (x + 26, hull_bot)], fill=INK)
    draw.line([(x + 6, hull_top + 6), (x + w - 6, hull_top + 6)],
              fill=RED, width=3)
    # deck: bridge block and funnel
    draw.rectangle([x + w * 0.62, hull_top - 30, x + w * 0.82, hull_top],
                   fill=INK)
    draw.rectangle([x + w * 0.30, hull_top - 20, x + w * 0.40, hull_top],
                   fill=INK)
    draw.rectangle([x + w * 0.30, hull_top - 28, x + w * 0.40, hull_top - 20],
                   fill=RED)
    # waves (two, inside the box)
    for wy in (hull_bot + 10, hull_bot + 22):
        pts = []
        for px in range(x, x + w + 1, 12):
            pts.append((px, wy + 3 * math.sin(px / 18.0)))
        draw.line(pts, fill=INK, width=2)


def draw_page():
    from PIL import Image, ImageDraw

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    f_mast = load_font("LiberationSerif-Bold.ttf", 96)
    f_date = load_font("LiberationSans-Bold.ttf", 19)
    f_kick = load_font("LiberationSans-Bold.ttf", 20)
    f_head = load_font("LiberationSerif-Bold.ttf", 60)
    f_stand = load_font("LiberationSerif-Regular.ttf", 23)
    f_h2 = load_font("LiberationSerif-Bold.ttf", 33)
    f_body = load_font("LiberationSerif-Regular.ttf", 18)
    f_h3 = load_font("LiberationSerif-Bold.ttf", 29)
    f_brief_h = load_font("LiberationSans-Bold.ttf", 18)
    f_brief = load_font("LiberationSans-Regular.ttf", 15)
    f_foot = load_font("LiberationSans-Regular.ttf", 14)

    # ---- masthead ----
    draw_centered(d, 22, "The Daily Globe", f_mast)
    rule(d, 138, width=3)
    rule(d, 144, width=1)
    d.text((40, 154), "FRIDAY 4 DECEMBER 2026", font=f_date, fill=INK)
    d.text((984, 154), "WORLD NEWS IN ONE IMAGE", font=f_date,
           fill=INK, anchor="ra")

    # ---- lead story ----
    y = 196
    d.text((40, y), "STRAIT OF HORMUZ", font=f_kick, fill=RED)
    y += 30
    d.text((40, y), "Three tankers hit", font=f_head, fill=INK)
    y += 66
    d.text((40, y), "in Strait of Hormuz", font=f_head, fill=INK)
    y += 66
    stand = ("Iran says the ships struck naval mines since Thursday night, "
             "as the United States turns back 163 vessels under its blockade "
             "and Houthi missiles reach Riyadh.")
    stand_lines = wrap(d, stand, f_stand, 600)
    sy = y + 6
    for line in stand_lines:
        d.text((40, sy), line, font=f_stand, fill=INK)
        sy += 30
    draw_tanker(d, 664, 336, 320, 120)

    rule(d, 470, width=2)

    # ---- second and third stories, two columns ----
    y = 492
    col_w = 452
    # left: Venezuela
    d.text((40, y), "González returns", font=f_h2, fill=INK)
    d.text((40, y + 40), "to Venezuela", font=f_h2, fill=INK)
    body1 = ("Edmundo González, 77, landed home after two years in Spanish "
             "exile, following the removal of Maduro from power. Crowds "
             "chanted “elections now” as Nobel laureate María Corina "
             "Machado greeted him.")
    by = y + 92
    for line in wrap(d, body1, f_body, col_w):
        d.text((40, by), line, font=f_body, fill=INK)
        by += 24
    # right: Sarov
    rx = 532
    d.text((rx, y), "Fire at Russia’s", font=f_h2, fill=INK)
    d.text((rx, y + 40), "nuclear centre kills five", font=f_h2, fill=INK)
    body2 = ("Five staff died in a fire during an incident at the Federal "
             "Nuclear Center in Sarov, Russia’s main nuclear research "
             "centre. Officials say radiation levels are normal and there "
             "is no threat to the public.")
    by = y + 92
    for line in wrap(d, body2, f_body, col_w):
        d.text((rx, by), line, font=f_body, fill=INK)
        by += 24
    # vertical divider between columns
    d.line([(512, 492), (512, 700)], fill=GREY, width=1)

    rule(d, 722, width=2)

    # ---- fourth story, full width ----
    y = 742
    d.text((40, y), "Kremlin reads out ‘fake’ call between leaders",
           font=f_h3, fill=INK)
    body3 = ("The Kremlin read out what it claims is a transcript of a call between "
             "Britain’s Andy Burnham and France’s Emmanuel Macron. Both offices "
             "denounced it as fake; Washington says Moscow is not serious about a peace deal.")
    by = y + 42
    for line in wrap(d, body3, f_body, 944):
        d.text((40, by), line, font=f_body, fill=INK)
        by += 24

    rule(d, 856, width=2)

    # ---- in brief ----
    y = 872
    d.text((40, y), "IN BRIEF", font=f_brief_h, fill=RED)
    briefs = [
        "Serbia: Vučić’s party to boycott the 27 December presidential election.",
        "Germany summons Russia’s envoy over a drone strike on its Kyiv embassy.",
        "OECD lifts its 2026 global growth forecast to 3.2%.",
        "India: central bank raises its repo rate by 50 basis points to 6%.",
        "Indonesia: riots linked to Papua independence kill 64.",
        "Nvidia chief grilled in the US Senate over China chips.",
    ]
    by = y + 32
    col2_x = 512
    for i, item in enumerate(briefs):
        bx = 40 if i % 2 == 0 else col2_x
        brow = by + (i // 2) * 40
        d.rectangle([bx, brow + 4, bx + 8, brow + 12], fill=RED)
        for j, line in enumerate(wrap(d, item, f_brief, 440)):
            d.text((bx + 16, brow + j * 20), line, font=f_brief, fill=INK)
    return img


def _chmod_tree(path):
    for root, dirs, files in os.walk(path):
        for name in dirs:
            try:
                os.chmod(os.path.join(root, name), 0o755)
            except OSError:
                pass
        for name in files:
            try:
                os.chmod(os.path.join(root, name), 0o644)
            except OSError:
                pass


def clear_output_dir(outdir):
    """Clear only the entries inside outdir; never touch outdir itself."""
    os.makedirs(outdir, exist_ok=True)
    for name in os.listdir(outdir):
        path = os.path.join(outdir, name)
        if os.path.isdir(path) and not os.path.islink(path):
            _chmod_tree(path)
            shutil.rmtree(path)
        else:
            try:
                os.chmod(path, 0o644)
            except OSError:
                pass
            os.unlink(path)


def main():
    outdir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    clear_output_dir(outdir)
    target = os.path.join(outdir, "entry.png")
    try:
        from PIL import Image  # noqa: F401  (checked for availability)
        img = draw_page()
        img.save(target, format="PNG")
    except ImportError:
        here = os.path.dirname(os.path.abspath(__file__))
        bundled = os.path.join(here, "entry.png")
        if not os.path.exists(bundled):
            raise
        shutil.copyfile(bundled, target)
    os.chmod(target, 0o644)
    try:
        os.chmod(outdir, 0o755)
    except OSError:
        pass
    print("wrote", target)


if __name__ == "__main__":
    main()
