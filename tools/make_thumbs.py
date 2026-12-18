#!/usr/bin/env python3
"""Editorial thumbnail cards (1200x675) for the unified content archive.

Reads tools/items.json (68 items). Each card carries the 구분 colour bar, a
구분/플랫폼 badge, the tag line, a large headline, one key point or metric in a
black highlight pill, the author, and — instead of the old ghost index number —
the 생성일 (created date) set large at the top right.
"""
import json
import os
import re
from PIL import Image, ImageDraw, ImageFont

W, H = 1200, 675
BG = "#F9F7F2"
INK = "#1C1917"
MUTED = "#7A7168"
FAINT = "#E7E0D4"

SANS = "/usr/share/fonts/pickle-hwp/NotoSansCJKkr-Regular.ttf"
SERIF = "/usr/share/fonts/pickle-hwp/NotoSerifCJKkr-Regular.ttf"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(os.path.dirname(HERE), "thumbs")
ITEMS_PATH = os.path.join(HERE, "items.json")
os.makedirs(OUT, exist_ok=True)

ACCENT = {
    "인사이트": ("#1E5F5B", "#E3EFEC"),
    "고반응 레퍼런스": ("#A83824", "#F7E7E2"),
    "일본 글감": ("#3E4C7C", "#E8EAF2"),
    "소셜 이슈": ("#7A3B6B", "#F1E6EE"),
    "학습·서재": ("#6B5220", "#F2EADA"),
}

MARGIN = 64
EMOJI = {
    "👀": "조회", "💬": "댓글", "❤️": "좋아요", "❤": "좋아요", "🔁": "리포스트",
    "↗": "공유", "👥": "팔로워", "🔥": "반응", "📌": "",
}


def font(path, size):
    return ImageFont.truetype(path, size)


def faux_bold(draw, xy, text, fnt, fill, weight=1.6, anchor=None):
    x, y = xy
    draw.text((x, y), text, font=fnt, fill=fill, anchor=anchor,
              stroke_width=int(round(weight)), stroke_fill=fill)


def wrap(draw, text, fnt, max_w):
    words = text.split(" ")
    lines, cur = [], ""
    for w in words:
        trial = (cur + " " + w).strip()
        if draw.textlength(trial, font=fnt) <= max_w or not cur:
            cur = trial
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    return lines


def cut(text, n):
    text = re.sub(r"\s+", " ", (text or "").strip())
    if len(text) <= n:
        return text
    head = text[: n - 1]
    if " " in head[8:]:
        head = head[: head.rfind(" ")]
    head = re.sub(r"[\s—–\-·,、]+$", "", head)
    return head + "…"


def clean_metrics(m):
    for k, v in EMOJI.items():
        m = m.replace(k, v)
    m = re.sub(r"\s{2,}", " ", m)
    m = re.sub(r"^[\s·]+", "", m)
    return m.strip()


def headline(title):
    """A compact headline: the part before the dash when it stands on its own."""
    t = re.sub(r"\s+", " ", title.strip())
    for sep in [" — ", " – ", " · "]:
        if sep in t:
            left = t.split(sep)[0].strip()
            if len(left) >= 8:
                return left
    return t


def subline(item):
    s = item.get("summary") or ""
    s = re.sub(r"^터진 핵심 이유\s*—?\s*", "", s)
    s = re.sub(r"\s+", " ", s).strip()
    first = re.split(r"(?<=[.!?])\s+", s)[0]
    if len(first) <= 74:
        return first
    head = first[:74]
    best = -1
    for sep in (" · ", " — ", ", ", "· "):
        i = head.rfind(sep)
        if i > 22:
            best = max(best, i)
    if best > 0:
        return head[:best].rstrip(" ·—,다") + "…"
    return cut(first, 74)


def highlight(item):
    if item.get("metrics"):
        return cut(clean_metrics(item["metrics"]), 30)
    pts = item.get("points") or []
    for p in pts:
        p = re.sub(r"\s+", " ", p).strip()
        if re.search(r"\d", p):
            return cut(p, 30)
    if pts:
        return cut(pts[0], 30)
    return cut(item.get("summary", ""), 30)


def date_label(d):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", d or "")
    return f"{m.group(1)}.{m.group(2)}.{m.group(3)}" if m else (d or "")


def build(item):
    accent, soft = ACCENT[item["kind"]]
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # top accent bar
    d.rectangle([0, 0, W, 10], fill=accent)

    # ── 생성일 (top right, replaces the old ghost number) ──
    lab = font(SANS, 15)
    d.text((W - MARGIN, 44), "생 성 일", font=lab, fill=MUTED, anchor="rt")
    df = font(SANS, 36)
    faux_bold(d, (W - MARGIN + 1, 68), date_label(item["date"]), df, accent, weight=1.4, anchor="rt")
    d.line([(W - MARGIN - 214, 122), (W - MARGIN, 122)], fill=soft, width=3)

    # ── 구분 · 플랫폼 badge ──
    bf = font(SANS, 22)
    kind_txt = f'{item["kind"]} · {item["platform"]}'
    pad_x, pad_y = 18, 11
    bw = d.textlength(kind_txt, font=bf) + pad_x * 2
    bh = 22 + pad_y * 2
    d.rounded_rectangle([MARGIN, 44, MARGIN + bw, 44 + bh], radius=bh / 2, fill=accent)
    d.text((MARGIN + pad_x, 44 + pad_y), kind_txt, font=bf, fill="#FFFFFF")

    # ── tags badge (outline) under it ──
    tags = " ".join("#" + t.lstrip("#") for t in (item.get("tags") or [])[:3])
    if tags:
        tf = font(SANS, 19)
        tw = d.textlength(tags, font=tf) + 36
        d.rounded_rectangle([MARGIN, 98, MARGIN + min(tw, 640), 98 + 40], radius=20,
                            fill="#FFFFFF", outline=FAINT, width=2)
        d.text((MARGIN + 18, 108), cut(tags, 44), font=tf, fill=MUTED)

    # ── headline ──
    max_w = W - MARGIN * 2 - 20
    hl = headline(item["title"])
    sub = subline(item)
    sf = font(SANS, 25)
    sub_lines = wrap(d, sub, sf, max_w)[:2]
    sub_h = 36 * len(sub_lines) + 10
    title_top, pill_top = 172, 496
    max_title_h = pill_top - 14 - title_top - sub_h

    chosen = None
    for size in (64, 58, 52, 46, 40, 34):
        f = font(SANS, size)
        lines = wrap(d, hl, f, max_w)
        line_h = int(size * 1.24)
        if len(lines) <= 3 and len(lines) * line_h <= max_title_h \
                and max(d.textlength(l, font=f) for l in lines) <= max_w:
            chosen = (f, size, lines, line_h)
            break
    if chosen is None:
        f = font(SANS, 34)
        lines = wrap(d, hl, f, max_w)[:3]
        chosen = (f, 34, lines, int(34 * 1.24))
    tf, tsize, lines, line_h = chosen
    block_h = len(lines) * line_h + 6 + 36 * len(sub_lines)
    y = title_top + max(0, (max_title_h + sub_h - block_h) // 2)
    for line in lines:
        faux_bold(d, (MARGIN - 2, y), line, tf, INK, weight=2.0)
        y += line_h

    # ── sub line ──
    y += 10
    for line in sub_lines:
        d.text((MARGIN, y), line, font=sf, fill=MUTED)
        y += 36

    # ── highlight pill ──
    htext = highlight(item)
    hsize = 32
    hf = font(SANS, hsize)
    while d.textlength(htext, font=hf) + 56 > W - MARGIN * 2 - 40 and hsize > 22:
        hsize -= 2
        hf = font(SANS, hsize)
    hw = d.textlength(htext, font=hf) + 52
    hh = 68
    hy = pill_top
    d.rounded_rectangle([MARGIN, hy, MARGIN + hw, hy + hh], radius=14, fill=INK)
    d.text((MARGIN + 26, hy + hh / 2), htext, font=hf, fill="#FFFFFF", anchor="lm")

    # ── footer ──
    d.line([(MARGIN, 596), (W - MARGIN, 596)], fill=FAINT, width=2)
    ff = font(SANS, 22)
    d.rectangle([MARGIN, 618, MARGIN + 8, 646], fill=accent)
    d.text((MARGIN + 22, 626), cut(item.get("author") or "", 46), font=ff, fill=INK)

    path = os.path.join(OUT, item["slug"] + ".png")
    img.save(path, "PNG", optimize=True)
    return path


def main():
    items = json.load(open(ITEMS_PATH, encoding="utf-8"))
    for it in items:
        build(it)
    print("thumbs", len(items))


if __name__ == "__main__":
    main()
