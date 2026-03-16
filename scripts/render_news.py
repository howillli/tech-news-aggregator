#!/usr/bin/env python3
"""
Tech News Aggregator - 科技新闻信息图片渲染器
将结构化新闻数据渲染为精美的深色主题信息图片。
"""

import json
import sys
import os
import textwrap
import math

def check_and_install_pillow():
    try:
        from PIL import Image, ImageDraw, ImageFont
        return True
    except ImportError:
        import subprocess
        subprocess.check_call([sys.executable, "-m", "pip", "install", "Pillow", "-q"])
        return True

check_and_install_pillow()

from PIL import Image, ImageDraw, ImageFont


# ── 配色方案 ──
COLORS = {
    "bg_primary": "#0F172A",
    "bg_secondary": "#1E293B",
    "bg_card": "#1E293B",
    "bg_card_hover": "#334155",
    "text_primary": "#F8FAFC",
    "text_secondary": "#94A3B8",
    "text_muted": "#64748B",
    "border": "#334155",
    "accent": "#38BDF8",
}

CATEGORY_COLORS = [
    "#6366F1",  # 人工智能 - 靛蓝
    "#22D3EE",  # 智能手机 - 青色
    "#F43F5E",  # 芯片半导体 - 玫红
    "#10B981",  # 通信技术 - 翠绿
    "#F59E0B",  # 智能硬件 - 琥珀
    "#8B5CF6",  # 机器人 - 紫色
    "#EC4899",  # 量子科技 - 粉色
    "#EF4444",  # 航天能源 - 红色
]

CATEGORY_ICONS = ["🤖", "📱", "🔬", "📡", "⌚", "🦾", "⚛️", "🚀"]


def hex_to_rgb(hex_color):
    hex_color = hex_color.lstrip('#')
    return tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))


def rgb_with_alpha(hex_color, alpha):
    r, g, b = hex_to_rgb(hex_color)
    return (r, g, b, int(alpha * 255))


def get_font(size, bold=False):
    """尝试加载系统中文字体"""
    font_paths = [
        "/System/Library/Fonts/PingFang.ttc",
        "/System/Library/Fonts/STHeiti Light.ttc",
        "/System/Library/Fonts/STHeiti Medium.ttc",
        "/System/Library/Fonts/Hiragino Sans GB.ttc",
        "/Library/Fonts/Arial Unicode.ttf",
        "/System/Library/Fonts/Supplemental/Arial Unicode.ttf",
    ]
    for fp in font_paths:
        if os.path.exists(fp):
            try:
                return ImageFont.truetype(fp, size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_rounded_rect(draw, xy, radius, fill=None, outline=None, width=1):
    """绘制圆角矩形"""
    x1, y1, x2, y2 = xy
    if fill:
        draw.rounded_rectangle(xy, radius=radius, fill=fill, outline=outline, width=width)
    elif outline:
        draw.rounded_rectangle(xy, radius=radius, outline=outline, width=width)


def text_width(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[2] - bbox[0]


def text_height(draw, text, font):
    bbox = draw.textbbox((0, 0), text, font=font)
    return bbox[3] - bbox[1]


def wrap_text(draw, text, font, max_width):
    """中文友好的文本换行"""
    lines = []
    current_line = ""
    for char in text:
        test_line = current_line + char
        w = text_width(draw, test_line, font)
        if w > max_width:
            if current_line:
                lines.append(current_line)
            current_line = char
        else:
            current_line = test_line
    if current_line:
        lines.append(current_line)
    return lines


def render_news_image(data, output_path):
    """主渲染函数"""
    W = 1200
    MARGIN = 40
    CARD_GAP = 20
    INNER_PAD = 24
    COL_GAP = 20

    # 字体
    font_title_main = get_font(36, bold=True)
    font_date = get_font(18)
    font_cat_title = get_font(20, bold=True)
    font_news_title = get_font(16, bold=True)
    font_news_summary = get_font(14)
    font_icon = get_font(28)
    font_footer = get_font(13)
    font_badge = get_font(11)

    # ── 第一遍：计算总高度 ──
    tmp_img = Image.new("RGB", (W, 100))
    tmp_draw = ImageDraw.Draw(tmp_img)

    col_width = (W - 2 * MARGIN - COL_GAP) // 2
    card_content_width = col_width - 2 * INNER_PAD

    categories = data.get("categories", [])

    card_heights = []
    for cat in categories:
        h = INNER_PAD  # top padding
        # 分类标题行
        h += 32  # icon + title line
        h += 16  # gap after title

        for item in cat.get("items", []):
            # 新闻标题
            title_lines = wrap_text(tmp_draw, item["title"], font_news_title, card_content_width - 16)
            h += len(title_lines) * 22
            h += 4
            # 摘要
            summary_lines = wrap_text(tmp_draw, item.get("summary", ""), font_news_summary, card_content_width - 16)
            h += len(summary_lines) * 20
            h += 16  # item gap

        h += INNER_PAD  # bottom padding
        card_heights.append(h)

    # 双列布局计算
    n = len(categories)
    left_cards = list(range(0, n, 2))
    right_cards = list(range(1, n, 2))

    def col_total(indices):
        return sum(card_heights[i] for i in indices) + max(0, len(indices) - 1) * CARD_GAP

    left_h = col_total(left_cards)
    right_h = col_total(right_cards)
    content_h = max(left_h, right_h)

    # 总高度
    HEADER_H = 120
    FOOTER_H = 60
    total_h = HEADER_H + content_h + FOOTER_H + 2 * MARGIN

    # ── 第二遍：实际绘制 ──
    img = Image.new("RGBA", (W, total_h), hex_to_rgb(COLORS["bg_primary"]) + (255,))
    draw = ImageDraw.Draw(img)

    # ── 顶部渐变装饰线 ──
    gradient_h = 4
    for x in range(W):
        ratio = x / W
        if ratio < 0.25:
            color = hex_to_rgb("#6366F1")
        elif ratio < 0.5:
            color = hex_to_rgb("#22D3EE")
        elif ratio < 0.75:
            color = hex_to_rgb("#10B981")
        else:
            color = hex_to_rgb("#F59E0B")
        draw.line([(x, 0), (x, gradient_h)], fill=color + (255,))

    # ── Header ──
    header_y = gradient_h + 30
    title_text = data.get("title", "科技新闻日报")
    draw.text((MARGIN, header_y), title_text, fill=hex_to_rgb(COLORS["text_primary"]) + (255,), font=font_title_main)

    date_text = data.get("date", "")
    date_w = text_width(draw, date_text, font_date)
    draw.text((W - MARGIN - date_w, header_y + 12), date_text, fill=hex_to_rgb(COLORS["text_secondary"]) + (255,), font=font_date)

    # 副标题
    subtitle = f"覆盖 {len(categories)} 大科技领域 · {sum(len(c.get('items',[])) for c in categories)} 条精选资讯"
    draw.text((MARGIN, header_y + 50), subtitle, fill=hex_to_rgb(COLORS["text_muted"]) + (255,), font=font_date)

    # 分隔线
    line_y = header_y + 80
    draw.line([(MARGIN, line_y), (W - MARGIN, line_y)], fill=hex_to_rgb(COLORS["border"]) + (255,), width=1)

    # ── 卡片绘制 ──
    def draw_card(cat_index, x, y):
        cat = categories[cat_index]
        ch = card_heights[cat_index]
        color = CATEGORY_COLORS[cat_index % len(CATEGORY_COLORS)]

        # 卡片背景
        draw_rounded_rect(draw, (x, y, x + col_width, y + ch), radius=16,
                          fill=hex_to_rgb(COLORS["bg_card"]) + (255,),
                          outline=hex_to_rgb(COLORS["border"]) + (255,), width=1)

        # 左侧色条
        draw_rounded_rect(draw, (x, y, x + 5, y + ch), radius=2,
                          fill=hex_to_rgb(color) + (255,))

        cy = y + INNER_PAD

        # 分类标题行
        icon_text = CATEGORY_ICONS[cat_index % len(CATEGORY_ICONS)]
        # 图标背景圆
        icon_bg_size = 32
        draw_rounded_rect(draw, (x + INNER_PAD, cy, x + INNER_PAD + icon_bg_size, cy + icon_bg_size),
                          radius=8, fill=hex_to_rgb(color) + (40,))
        draw.text((x + INNER_PAD + 4, cy + 2), icon_text, font=font_icon,
                  fill=hex_to_rgb(COLORS["text_primary"]) + (255,))

        cat_name = cat.get("name", "未分类")
        draw.text((x + INNER_PAD + icon_bg_size + 12, cy + 6), cat_name,
                  font=font_cat_title, fill=hex_to_rgb(color) + (255,))

        # 条数徽章
        count_text = f"{len(cat.get('items', []))}条"
        badge_w = text_width(draw, count_text, font_badge) + 16
        badge_x = x + col_width - INNER_PAD - badge_w
        draw_rounded_rect(draw, (badge_x, cy + 4, badge_x + badge_w, cy + 24),
                          radius=10, fill=hex_to_rgb(color) + (30,))
        draw.text((badge_x + 8, cy + 6), count_text, font=font_badge,
                  fill=hex_to_rgb(color) + (255,))

        cy += 32 + 16

        # 新闻条目
        for idx, item in enumerate(cat.get("items", [])):
            # 圆点标记
            dot_y = cy + 6
            draw.ellipse((x + INNER_PAD + 2, dot_y, x + INNER_PAD + 8, dot_y + 6),
                         fill=hex_to_rgb(color) + (255,))

            # 标题
            title_lines = wrap_text(draw, item["title"], font_news_title, card_content_width - 16)
            for line in title_lines:
                draw.text((x + INNER_PAD + 16, cy), line,
                          font=font_news_title, fill=hex_to_rgb(COLORS["text_primary"]) + (255,))
                cy += 22
            cy += 4

            # 摘要
            summary = item.get("summary", "")
            if summary:
                summary_lines = wrap_text(draw, summary, font_news_summary, card_content_width - 16)
                for line in summary_lines:
                    draw.text((x + INNER_PAD + 16, cy), line,
                              font=font_news_summary, fill=hex_to_rgb(COLORS["text_secondary"]) + (255,))
                    cy += 20

            cy += 16

    cards_start_y = line_y + 24

    # 左列
    cy_left = cards_start_y
    for i in left_cards:
        draw_card(i, MARGIN, cy_left)
        cy_left += card_heights[i] + CARD_GAP

    # 右列
    cy_right = cards_start_y
    for i in right_cards:
        draw_card(i, MARGIN + col_width + COL_GAP, cy_right)
        cy_right += card_heights[i] + CARD_GAP

    # ── Footer ──
    footer_y = total_h - FOOTER_H
    draw.line([(MARGIN, footer_y), (W - MARGIN, footer_y)],
              fill=hex_to_rgb(COLORS["border"]) + (255,), width=1)
    footer_text = "Tech News Aggregator · 数据来源：公开网络资讯 · 由 AI 自动整理生成"
    ft_w = text_width(draw, footer_text, font_footer)
    draw.text(((W - ft_w) // 2, footer_y + 20), footer_text,
              font=font_footer, fill=hex_to_rgb(COLORS["text_muted"]) + (255,))

    # 保存
    img = img.convert("RGB")
    img.save(output_path, "PNG", quality=95)
    return output_path


def main():
    import argparse
    parser = argparse.ArgumentParser(description="科技新闻信息图片渲染器")
    parser.add_argument("--input", required=True, help="JSON 数据文件路径")
    parser.add_argument("--output", required=True, help="输出图片路径")
    args = parser.parse_args()

    with open(args.input, "r", encoding="utf-8") as f:
        data = json.load(f)

    output = render_news_image(data, args.output)
    print(f"✅ 图片已生成: {output}")


if __name__ == "__main__":
    main()
