#!/usr/bin/env python3
"""
单列新闻渲染器 v6 - 移动端大字版
1080宽 · 手机CSS 17px标题/14px摘要 · 商务暗调
"""

import json, sys, os
from PIL import Image, ImageDraw, ImageFont


# ── 商务暗调配色 ──
C = {
    "bg":      "#0B0D12",
    "divider": "#242A38",
    "title":   "#F7F8FA",
    "body":    "#9AA3B2",
    "muted":   "#5A6270",
    "accent":  "#818CF8",
}


def hex_rgb(h):
    h = h.lstrip('#')
    return tuple(int(h[i:i+2], 16) for i in (0, 2, 4))


def load_font(size, bold=False):
    hira = "/System/Library/Fonts/Hiragino Sans GB.ttc"
    if os.path.exists(hira):
        try:
            return ImageFont.truetype(hira, size, index=2 if bold else 0)
        except:
            pass
    for p in ["/System/Library/Fonts/STHeiti Medium.ttc",
              "/System/Library/Fonts/HelveticaNeue.ttc",
              "/System/Library/Fonts/Supplemental/Arial Unicode.ttf"]:
        if os.path.exists(p):
            try:
                return ImageFont.truetype(p, size)
            except:
                continue
    return ImageFont.load_default()


def tw(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[2] - b[0]


def th(d, t, f):
    b = d.textbbox((0, 0), t, font=f)
    return b[3] - b[1]


def wrap(d, t, f, mw):
    lines, cur = [], ""
    for ch in t:
        if tw(d, cur + ch, f) > mw:
            if cur:
                lines.append(cur)
            cur = ch
        else:
            cur += ch
    if cur:
        lines.append(cur)
    return lines


def render(data, output):
    # ── 画布 ──
    W = 1080
    M = 48
    CW = W - 2 * M

    # ── 字号（按手机CSS像素反推）──
    # iPhone 390px CSS宽 / 1080px图 = 0.361缩放
    # 目标CSS: 主标题24px, 标题17px, 摘要14px, 标签/序号12px
    f_hero    = load_font(66, bold=True)   # → 24px CSS
    f_date    = load_font(36)              # → 13px CSS
    f_sub     = load_font(36)              # → 13px CSS
    f_num     = load_font(33, bold=True)   # → 12px CSS
    f_tag     = load_font(30, bold=True)   # → 11px CSS
    f_title   = load_font(47, bold=True)   # → 17px CSS
    f_summary = load_font(38)              # → 14px CSS
    f_footer  = load_font(28)              # → 10px CSS

    items = data.get("items", [])
    accent = data.get("accent_color", C["accent"])

    # ── 布局参数 ──
    PAD_Y = 48
    TAG_LINE_H = 44
    TAG_GAP = 24
    TITLE_LH = 66          # 标题行高
    TITLE_SUM_GAP = 18
    SUM_LH = 56            # 摘要行高

    # ── Pass 1: 高度计算 ──
    tmp = Image.new("RGB", (W, 100))
    td = ImageDraw.Draw(tmp)

    item_heights = []
    for it in items:
        h = PAD_Y
        h += TAG_LINE_H + TAG_GAP
        tl = wrap(td, it["title"], f_title, CW)
        h += len(tl) * TITLE_LH
        h += TITLE_SUM_GAP
        sl = wrap(td, it.get("summary", ""), f_summary, CW)
        h += len(sl) * SUM_LH
        h += PAD_Y
        item_heights.append(h)

    HEADER_H = 200
    FOOTER_H = 90
    total_h = HEADER_H + sum(item_heights) + FOOTER_H

    # ── Pass 2: 绘制 ──
    img = Image.new("RGB", (W, total_h), hex_rgb(C["bg"]))
    draw = ImageDraw.Draw(img)

    # ── 顶部强调线 ──
    draw.rectangle([(0, 0), (W, 6)], fill=hex_rgb(accent))

    # ── Header ──
    hy = 48
    draw.text((M, hy), data.get("title", "资讯"),
              font=f_hero, fill=hex_rgb(C["title"]))
    dt = data.get("date", "")
    dw = tw(draw, dt, f_date)
    draw.text((W - M - dw, hy + 28), dt,
              font=f_date, fill=hex_rgb(C["muted"]))
    sub = f"{len(items)} 条精选"
    draw.text((M, hy + 90), sub,
              font=f_sub, fill=hex_rgb(C["muted"]))
    sep_y = hy + 140
    draw.line([(M, sep_y), (W - M, sep_y)],
              fill=hex_rgb(C["divider"]), width=2)

    # ── 条目 ──
    cy = sep_y

    for idx, it in enumerate(items):
        ih = item_heights[idx]
        tc = it.get("tag_color", accent)
        y0 = cy

        # ── 序号 + 标签 ──
        row_y = y0 + PAD_Y
        num_str = f"{idx + 1:02d}"
        draw.text((M, row_y), num_str,
                  font=f_num, fill=hex_rgb(C["muted"]))
        num_w = tw(draw, num_str, f_num)

        tag = it.get("tag", "")
        if tag:
            tag_x = M + num_w + 20
            tag_tw = tw(draw, tag, f_tag) + 32
            tag_h = TAG_LINE_H
            tag_y = row_y - 4
            tr, tg, tb = hex_rgb(tc)
            br = int(tr * 0.15 + hex_rgb(C["bg"])[0] * 0.85)
            bg = int(tg * 0.15 + hex_rgb(C["bg"])[1] * 0.85)
            bb = int(tb * 0.15 + hex_rgb(C["bg"])[2] * 0.85)
            draw.rounded_rectangle(
                (tag_x, tag_y, tag_x + tag_tw, tag_y + tag_h),
                radius=8, fill=(br, bg, bb))
            tag_th = th(draw, tag, f_tag)
            draw.text((tag_x + 16, tag_y + (tag_h - tag_th) // 2 - 1),
                      tag, font=f_tag, fill=hex_rgb(tc))

        # ── 标题 ──
        ty = row_y + TAG_LINE_H + TAG_GAP
        tlines = wrap(draw, it["title"], f_title, CW)
        for ln in tlines:
            draw.text((M, ty), ln,
                      font=f_title, fill=hex_rgb(C["title"]))
            ty += TITLE_LH
        ty += TITLE_SUM_GAP

        # ── 摘要 ──
        slines = wrap(draw, it.get("summary", ""), f_summary, CW)
        for ln in slines:
            draw.text((M, ty), ln,
                      font=f_summary, fill=hex_rgb(C["body"]))
            ty += SUM_LH

        cy += ih

        # 分割线
        if idx < len(items) - 1:
            draw.line([(M, cy), (W - M, cy)],
                      fill=hex_rgb(C["divider"]), width=2)

    # ── Footer ──
    fy = total_h - FOOTER_H + 12
    draw.line([(M, fy - 12), (W - M, fy - 12)],
              fill=hex_rgb(C["divider"]), width=2)
    ft = "Tech News Aggregator · 数据来源：公开网络资讯"
    ftw = tw(draw, ft, f_footer)
    draw.text(((W - ftw) // 2, fy + 16), ft,
              font=f_footer, fill=hex_rgb(C["muted"]))

    img.save(output, "PNG", quality=95)
    return output


def main():
    import argparse
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--output", required=True)
    a = p.parse_args()
    with open(a.input, "r", encoding="utf-8") as f:
        data = json.load(f)
    out = render(data, a.output)
    print(f"✅ 图片已生成: {out}")


if __name__ == "__main__":
    main()
