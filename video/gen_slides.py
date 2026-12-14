#!/usr/bin/env python3
"""Слайды для видеоролика по лекции 1 (МДК 01.04)."""
import os
from PIL import Image, ImageDraw, ImageFont

W, H = 1280, 720
BG = (18, 24, 33)
FG = (232, 238, 244)
MUTED = (148, 163, 180)
ACCENT = (20, 184, 166)
CODE_BG = (30, 36, 48)
CODE_FG = (226, 232, 240)
CODE_CMT = (125, 211, 199)

FONT_DIR = "/usr/share/fonts/truetype/dejavu"
F_TITLE = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 58)
F_H1 = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans-Bold.ttf", 44)
F_BODY = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 30)
F_SMALL = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 20)
F_CODE = ImageFont.truetype(f"{FONT_DIR}/DejaVuSansMono.ttf", 27)
F_NUM = ImageFont.truetype(f"{FONT_DIR}/DejaVuSans.ttf", 18)

OUT = "/tmp/opencode/video/slides"


def wrap(draw, text, font, max_w):
    lines = []
    for raw in text.split("\n"):
        words = raw.split()
        if not words:
            lines.append("")
            continue
        cur = words[0]
        for w in words[1:]:
            cand = cur + " " + w
            if draw.textlength(cand, font=font) <= max_w:
                cur = cand
            else:
                lines.append(cur)
                cur = w
        lines.append(cur)
    return lines


def base(idx, total):
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)
    d.text((64, 34), "МДК 01.04  ·  Системное программирование  ·  лекция 1",
           font=F_SMALL, fill=MUTED)
    d.text((W - 64, H - 40), f"{idx}/{total}", font=F_NUM, fill=MUTED, anchor="ra")
    d.rectangle([64, H - 46, 64 + 90, H - 42], fill=ACCENT)
    return img, d


def slide_title(idx, total, title, subtitle):
    img, d = base(idx, total)
    lines = wrap(d, title, F_TITLE, W - 200)
    y = 230
    for ln in lines:
        d.text((100, y), ln, font=F_TITLE, fill=FG)
        y += 74
    d.rectangle([100, y + 18, 100 + 140, y + 24], fill=ACCENT)
    y += 60
    for ln in wrap(d, subtitle, F_BODY, W - 220):
        d.text((100, y), ln, font=F_BODY, fill=MUTED)
        y += 44
    return img


def slide_bullets(idx, total, title, bullets):
    img, d = base(idx, total)
    y = 130
    for ln in wrap(d, title, F_H1, W - 200):
        d.text((90, y), ln, font=F_H1, fill=ACCENT)
        y += 58
    y += 22
    for b in bullets:
        d.ellipse([92, y + 12, 104, y + 24], fill=ACCENT)
        for ln in wrap(d, b, F_BODY, W - 210):
            d.text((126, y), ln, font=F_BODY, fill=FG)
            y += 42
        y += 14
    return img


def slide_code(idx, total, title, code_lines):
    img, d = base(idx, total)
    y = 130
    for ln in wrap(d, title, F_H1, W - 200):
        d.text((90, y), ln, font=F_H1, fill=ACCENT)
        y += 58
    y += 24
    box_h = 26 * 2 + len(code_lines) * 38
    d.rounded_rectangle([90, y, W - 90, y + box_h], radius=14, fill=CODE_BG)
    yy = y + 22
    for line in code_lines:
        code, _, cmt = line.partition("//")
        d.text((116, yy), code.rstrip(), font=F_CODE, fill=CODE_FG)
        if cmt:
            x = 116 + d.textlength(code, font=F_CODE)
            d.text((x, yy), "//" + cmt, font=F_CODE, fill=CODE_CMT)
        yy += 38
    return img


def slide_outro(idx, total, title, lines):
    img, d = base(idx, total)
    y = 240
    for ln in wrap(d, title, F_TITLE, W - 200):
        d.text((100, y), ln, font=F_TITLE, fill=FG)
        y += 74
    d.rectangle([100, y + 16, 100 + 140, y + 22], fill=ACCENT)
    y += 56
    for ln in lines:
        for w in wrap(d, ln, F_BODY, W - 220):
            d.text((100, y), w, font=F_BODY, fill=MUTED)
            y += 44
    return img


def build(slides):
    os.makedirs(OUT, exist_ok=True)
    total = len(slides)
    for i, s in enumerate(slides, 1):
        kind = s["kind"]
        if kind == "title":
            img = slide_title(i, total, s["title"], s["subtitle"])
        elif kind == "bullets":
            img = slide_bullets(i, total, s["title"], s["bullets"])
        elif kind == "code":
            img = slide_code(i, total, s["title"], s["code"])
        else:
            img = slide_outro(i, total, s["title"], s["lines"])
        img.save(f"{OUT}/slide-{i:02d}.png")
        print("saved", f"slide-{i:02d}.png")
