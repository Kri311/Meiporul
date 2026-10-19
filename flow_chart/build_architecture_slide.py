#!/usr/bin/env python3
"""Build the title-only 16:9 Meiporul architecture flowchart."""

from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
SVG_PATH = ROOT / "meiporul_pipeline_overview.svg"
PNG_PATH = ROOT / "meiporul_pipeline_overview.png"
WIDTH, HEIGHT = 2560, 1440
BG, INK = "#f6f8fb", "#23313c"
ROW_STYLES = [
    ("#edf5fb", "#4d7593"),
    ("#f2effa", "#74629b"),
    ("#edf6f0", "#4e7d61"),
    ("#fff4e5", "#a87532"),
]
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    path = FONT_DIR / name
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


TITLE = font("DejaVuSans-Bold.ttf", 48)
NODE_TITLE = font("DejaVuSans-Bold.ttf", 36)


class Flowchart:
    def __init__(self):
        self.image = Image.new("RGB", (WIDTH, HEIGHT), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.svg = [
            f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
            f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>',
            '<style>text{font-family:"DejaVu Sans",Arial,sans-serif}</style>',
        ]

    def label(self, x, y, value, fnt):
        self.draw.text((x, y), value, font=fnt, fill=INK, anchor="mm")
        self.svg.append(
            f'<text x="{x}" y="{y}" font-size="{fnt.size}" fill="{INK}" text-anchor="middle" dominant-baseline="middle" font-weight="700">{escape(value)}</text>'
        )

    def box(self, x, y, w, h, title, fill, stroke):
        radius = 18
        self.draw.rounded_rectangle((x, y, x + w, y + h), radius=radius, fill=fill, outline=stroke, width=4)
        self.svg.append(
            f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" fill="{fill}" stroke="{stroke}" stroke-width="4"/>'
        )
        self.label(x + w // 2, y + h // 2, title, NODE_TITLE)

    def arrow(self, points):
        self.draw.line(points, fill=INK, width=5, joint="curve")
        coords = " ".join(f"{x},{y}" for x, y in points)
        self.svg.append(
            f'<polyline points="{coords}" fill="none" stroke="{INK}" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"/>'
        )
        x1, y1 = points[-2]
        x2, y2 = points[-1]
        if x2 > x1:
            tip = [(x2, y2), (x2 - 19, y2 - 12), (x2 - 19, y2 + 12)]
        elif x2 < x1:
            tip = [(x2, y2), (x2 + 19, y2 - 12), (x2 + 19, y2 + 12)]
        elif y2 > y1:
            tip = [(x2, y2), (x2 - 12, y2 - 19), (x2 + 12, y2 - 19)]
        else:
            tip = [(x2, y2), (x2 - 12, y2 + 19), (x2 + 12, y2 + 19)]
        self.draw.polygon(tip, fill=INK)
        self.svg.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in tip)}" fill="{INK}"/>')

    def build(self):
        self.label(WIDTH // 2, 52, "MEIPORUL · BILINGUAL NEWS SYSTEM ARCHITECTURE", TITLE)

        xs = [65, 895, 1725]
        ys = [140, 430, 720, 1010]
        box_w, box_h = 770, 195
        row_centers = [y + box_h // 2 for y in ys]
        rows = [
            ["NEWS SOURCES", "SCHEDULER AND QUEUE", "FETCH, EXTRACT, VALIDATE"],
            ["BILINGUAL NER", "SEMANTIC EMBEDDINGS", "EVENT CLUSTERING"],
            ["TOPIC CLASSIFICATION", "ARTICLE AND EVENT SUMMARIES", "PERSISTENCE AND EXPORT"],
            ["FASTAPI EVENT API", "NEXT.JS READER", "OPERATE AND DEPLOY"],
        ]

        for row_index, titles in enumerate(rows):
            if row_index % 2:
                titles = list(reversed(titles))
            fill, stroke = ROW_STYLES[row_index]
            for col, title in enumerate(titles):
                self.box(xs[col], ys[row_index], box_w, box_h, title, fill, stroke)

        # Connect each row in reading order, reversing direction on alternate rows.
        for row_index in range(4):
            order = [0, 1, 2] if row_index % 2 == 0 else [2, 1, 0]
            for left_col, right_col in zip(order, order[1:]):
                if row_index % 2 == 0:
                    self.arrow([(xs[left_col] + box_w + 8, row_centers[row_index]),
                                (xs[right_col] - 8, row_centers[row_index])])
                else:
                    self.arrow([(xs[left_col] - 8, row_centers[row_index]),
                                (xs[right_col] + box_w + 8, row_centers[row_index])])

        # Turn the flow down at the end of each row into the next row.
        self.arrow([(xs[2] + box_w // 2, ys[0] + box_h + 8),
                    (xs[2] + box_w // 2, ys[1] - 8)])
        self.arrow([(xs[0] + box_w // 2, ys[1] + box_h + 8),
                    (xs[0] + box_w // 2, ys[2] - 8)])
        self.arrow([(xs[2] + box_w // 2, ys[2] + box_h + 8),
                    (xs[2] + box_w // 2, ys[3] - 8)])

        self.svg.append("</svg>")
        SVG_PATH.write_text("\n".join(self.svg), encoding="utf-8")
        self.image.save(PNG_PATH, format="PNG", optimize=True)
        print(f"SVG: {SVG_PATH}")
        print(f"PNG: {PNG_PATH}")
        print(f"Canvas: {WIDTH} x {HEIGHT} (16:9)")


if __name__ == "__main__":
    Flowchart().build()
