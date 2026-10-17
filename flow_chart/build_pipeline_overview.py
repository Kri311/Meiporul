#!/usr/bin/env python3
"""Create a compact, readable end-to-end pipeline overview for Meiporul."""

from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parent
PNG_PATH = ROOT / "meiporul_pipeline_overview.png"
SVG_PATH = ROOT / "meiporul_pipeline_overview.svg"

WIDTH, HEIGHT = 2000, 2200
BG = "#f7f5ef"
PANEL = "#fffefa"
INK = "#172321"
BODY = "#34423b"
MUTED = "#607068"
GREEN = "#285a46"
GREEN_BG = "#e8f0ea"
GOLD = "#a87518"
GOLD_BG = "#fff2d8"
RULE = "#aebbb2"

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def load_font(filename, size):
    path = FONT_DIR / filename
    return ImageFont.truetype(str(path), size) if path.exists() else ImageFont.load_default()


F_TITLE = load_font("DejaVuSans-Bold.ttf", 39)
F_SUBTITLE = load_font("DejaVuSans.ttf", 23)
F_PHASE = load_font("DejaVuSans-Bold.ttf", 25)
F_CARD = load_font("DejaVuSans-Bold.ttf", 25)
F_BODY = load_font("DejaVuSans.ttf", 21)
F_FOOT = load_font("DejaVuSans.ttf", 20)


def text_width(draw, value, font):
    return draw.textbbox((0, 0), value, font=font)[2]


def wrap_text(draw, value, font, limit):
    words = value.split()
    lines = []
    line = ""
    for word in words:
        candidate = f"{line} {word}".strip()
        if line and text_width(draw, candidate, font) > limit:
            lines.append(line)
            line = word
        else:
            line = candidate
    if line:
        lines.append(line)
    return lines


class Overview:
    def __init__(self):
        self.image = Image.new("RGB", (WIDTH, HEIGHT), BG)
        self.draw = ImageDraw.Draw(self.image)
        self.svg = [f'<rect width="{WIDTH}" height="{HEIGHT}" fill="{BG}"/>']

    @staticmethod
    def svg_rect(x, y, w, h, fill, stroke=RULE, width=2, radius=10, dash=None):
        dash_attr = f' stroke-dasharray="{dash}"' if dash else ""
        return (f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{radius}" '
                f'fill="{fill}" stroke="{stroke}" stroke-width="{width}"{dash_attr}/>')

    def add_text(self, x, y, value, font, color=INK, *, svg_size=None, weight=None):
        self.draw.text((x, y), value, font=font, fill=color)
        size = svg_size or font.size
        weight_attr = ' font-weight="bold"' if weight else ""
        self.svg.append(
            f'<text x="{x}" y="{y + size}" font-family="DejaVu Sans" '
            f'font-size="{size}" fill="{color}"{weight_attr}>{escape(value)}</text>'
        )

    def line(self, points, color=GREEN, width=5, arrow_at_end=True):
        self.draw.line(points, fill=color, width=width, joint="curve")
        coords = " ".join(f"{x},{y}" for x, y in points)
        self.svg.append(f'<polyline points="{coords}" fill="none" stroke="{color}" '
                        f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
        if arrow_at_end and len(points) >= 2:
            x0, y0 = points[-2]
            x1, y1 = points[-1]
            if x1 > x0:
                tri = [(x1, y1), (x1 - 15, y1 - 10), (x1 - 15, y1 + 10)]
            elif x1 < x0:
                tri = [(x1, y1), (x1 + 15, y1 - 10), (x1 + 15, y1 + 10)]
            elif y1 > y0:
                tri = [(x1, y1), (x1 - 10, y1 - 15), (x1 + 10, y1 - 15)]
            else:
                tri = [(x1, y1), (x1 - 10, y1 + 15), (x1 + 10, y1 + 15)]
            self.draw.polygon(tri, fill=color)
            self.svg.append(f'<polygon points="{" ".join(f"{x},{y}" for x,y in tri)}" fill="{color}"/>')

    def card(self, x, y, w, h, title, points, *, accent=GREEN, fill=PANEL, label=None):
        self.draw.rounded_rectangle((x, y, x + w, y + h), radius=13, fill=fill, outline=accent, width=3)
        self.draw.rounded_rectangle((x, y, x + w, y + 10), radius=6, fill=accent)
        self.svg.append(self.svg_rect(x, y, w, h, fill, accent, 3, 13))
        self.svg.append(f'<rect x="{x}" y="{y}" width="{w}" height="10" rx="5" fill="{accent}"/>')
        self.add_text(x + 20, y + 22, title, F_CARD, INK, weight=True)
        if label:
            pill_w = text_width(self.draw, label, F_FOOT) + 26
            pill_x = x + w - pill_w - 16
            self.draw.rounded_rectangle((pill_x, y + 17, pill_x + pill_w, y + 48), radius=15,
                                        fill=GREEN_BG, outline=accent, width=1)
            self.svg.append(self.svg_rect(pill_x, y + 17, pill_w, 31, GREEN_BG, accent, 1, 15))
            self.add_text(pill_x + 13, y + 21, label, F_FOOT, accent, svg_size=18, weight=True)

        body_x = x + 24
        cursor_y = y + 72
        line_height = 27
        max_width = w - 48
        for point in points:
            lines = wrap_text(self.draw, point, F_BODY, max_width - 24)
            self.draw.ellipse((body_x, cursor_y + 9, body_x + 8, cursor_y + 17), fill=accent)
            self.svg.append(f'<circle cx="{body_x + 4}" cy="{cursor_y + 13}" r="4" fill="{accent}"/>')
            for i, line in enumerate(lines):
                self.add_text(body_x + 18, cursor_y + i * line_height, line, F_BODY, BODY)
            cursor_y += len(lines) * line_height + 11

    def phase(self, y, number, name, note):
        self.draw.rounded_rectangle((52, y, WIDTH - 52, y + 44), radius=7, fill=INK)
        self.svg.append(self.svg_rect(52, y, WIDTH - 104, 44, INK, INK, 1, 7))
        self.add_text(70, y + 7, f"PHASE {number}  ·  {name}", F_PHASE, "#fffefa", weight=True)
        note_w = text_width(self.draw, note, F_FOOT)
        self.add_text(WIDTH - 72 - note_w, y + 11, note, F_FOOT, "#d5e0d8", svg_size=18)

    def build(self):
        # Title block
        self.draw.rounded_rectangle((52, 34, WIDTH - 52, 132), radius=14,
                                    fill="#ffffff", outline=INK, width=2)
        self.svg.append(self.svg_rect(52, 34, WIDTH - 104, 98, "#ffffff", INK, 2, 14))
        title = "MEIPORUL — BILINGUAL NEWS PIPELINE"
        tw = text_width(self.draw, title, F_TITLE)
        self.add_text((WIDTH - tw) // 2, 48, title, F_TITLE, INK, weight=True)
        subtitle = "From English / Tamil feed collection to persisted event summaries and the Next.js reader"
        sw = text_width(self.draw, subtitle, F_SUBTITLE)
        self.add_text((WIDTH - sw) // 2, 96, subtitle, F_SUBTITLE, MUTED)

        left, card_w, card_h, gap = 52, 610, 300, 33
        xs = [left, left + card_w + gap, left + 2 * (card_w + gap)]
        row_ys = [198, 602, 1006, 1410]

        # Phase 1: source acquisition and persistence
        self.phase(153, "1", "COLLECT AND PREPARE", "RSS → clean article records")
        row1 = [
            ("1  ·  NEWS SOURCES", [
                "Configured RSS and Google News feeds cover English and Tamil outlets.",
                "Collect title, URL, outlet, publication time, feed text and image metadata.",
                "The recurring ingest job discovers new and updated stories.",
            ]),
            ("2  ·  FETCH AND VALIDATE", [
                "Trafilatura extracts publisher pages; RSS text is the fallback.",
                "Apply freshness, URL/content deduplication, title/page and body quality checks.",
                "Choose a relevant lead image and reject generic feed artwork.",
            ]),
            ("3  ·  CLEAN AND STORE", [
                "Remove HTML, repeated headlines, publisher boilerplate and broken fragments.",
                "Normalize language, title, body, dateline and source identity.",
                "Persist canonical articles in PostgreSQL; rebuild the CSV export from the database.",
            ]),
        ]
        for x, (title, points) in zip(xs, row1):
            self.card(x, row_ys[0], card_w, card_h, title, points, label="INGESTION")
        self._row_arrows(xs, row_ys[0], card_w, card_h, direction=1)

        # Phase 2: per-article entity and semantic processing. Read right-to-left.
        phase2_y = row_ys[1] - 74
        self.phase(phase2_y, "2", "ENRICH AND GROUP", "article features → event clusters")
        self._phase_connector(xs[2] + card_w // 2, row_ys[0] + card_h, phase2_y, row_ys[1])
        row2 = [
            ("4  ·  BILINGUAL NER", [
                "Prefer the local fine-tuned Google MuRIL token classifier; Babelscape WikiNeural is fallback.",
                "Extract PERSON, ORGANIZATION, LOCATION, EVENT and DATE entities.",
                "Normalize Tamil forms, apply aliases and link entity mentions across stories.",
            ]),
            ("5  ·  SEMANTIC EMBEDDINGS", [
                "intfloat/multilingual-e5-base creates normalized 768-value vectors.",
                "Represent headline + body; headline weight is about 0.65 and long bodies are chunked.",
                "Store vector and model ID; re-embed when text or model changes.",
            ]),
            ("6  ·  EVENT CLUSTERING", [
                "DBSCAN groups normalized multilingual E5 vectors by cosine distance.",
                "Publication-date guards and bounded typed-NER overlap corroborate matches.",
                "Complete-link refinement splits transitive chains; noise stays a standalone story.",
            ]),
        ]
        for x, (title, points) in zip(xs[::-1], row2):
            self.card(x, row_ys[1], card_w, card_h, title, points, label="MODEL")
        self._row_arrows(xs[::-1], row_ys[1], card_w, card_h, direction=-1)

        # Phase 3: labels and grounded summaries
        phase3_y = row_ys[2] - 74
        self.phase(phase3_y, "3", "CLASSIFY AND SUMMARIZE", "event-ready, source-grounded content")
        self._phase_connector(xs[0] + card_w // 2, row_ys[1] + card_h, phase3_y, row_ys[2])
        row3 = [
            ("7  ·  TOPIC CLASSIFICATION", [
                "Selected supervised model: multilingual E5 + Logistic Regression.",
                "E5 + typed-NER fusion and fine-tuned MuRIL are supported experiments.",
                "Fallbacks: multilingual zero-shot, then bilingual rules; event topic is member majority.",
            ]),
            ("8  ·  ARTICLE SUMMARIES", [
                "Base model: csebuetnlp/mT5_multilingual_XLSum; optional local LoRA fine-tune.",
                "Generate English/Tamil bullets, check source support/language, filter links and encoding noise.",
                "If generation fails or is weakly grounded, use extractive source sentences.",
            ]),
            ("9  ·  EVENT SUMMARY + EXPORT", [
                "Store article bullets by content/model hash; regenerate only when inputs change.",
                "Merge stored same-language bullets into event summaries before page requests.",
                "PostgreSQL remains the source of truth; enriched CSVs support inspection/export.",
            ]),
        ]
        for x, (title, points) in zip(xs, row3):
            self.card(x, row_ys[2], card_w, card_h, title, points,
                      label="MODEL" if "SUMMAR" in title else "FEATURE")
        self._row_arrows(xs, row_ys[2], card_w, card_h, direction=1)

        # Phase 4: serve and deploy. Read right-to-left.
        phase4_y = row_ys[3] - 74
        self.phase(phase4_y, "4", "SERVE THE READER", "stored event data → bilingual web UI")
        self._phase_connector(xs[2] + card_w // 2, row_ys[2] + card_h, phase4_y, row_ys[3])
        row4 = [
            ("10  ·  FASTAPI EVENT API", [
                "Reads PostgreSQL events, articles, images, topics, entities and stored summaries.",
                "Serves event lists/details and article timelines; page views do not run summarization.",
                "The reader refreshes event data from the API while the ingest pipeline runs separately.",
            ]),
            ("11  ·  NEXT.JS WEB UI", [
                "English/Tamil topic feed, event cards, source links and coverage timelines.",
                "Search and date filters; dedicated breaking-news section; event detail and entities.",
                "Prioritize image + 3-or-more-point cards; move image-less, short-summary cards down.",
            ]),
            ("12  ·  OPERATE AND DEPLOY", [
                "Run the RSS/enrichment daemon, FastAPI backend and Next.js frontend as services.",
                "Configure PostgreSQL, API base URL, model settings and secrets in the environment.",
                "Feed cycles refresh data; model training remains an explicit offline job.",
            ]),
        ]
        for x, (title, points) in zip(xs[::-1], row4):
            self.card(x, row_ys[3], card_w, card_h, title, points, label="APP")
        self._row_arrows(xs[::-1], row_ys[3], card_w, card_h, direction=-1)

        # The offline training and evaluation branch is visually separated.
        branch_y = 1757
        self.draw.rounded_rectangle((52, branch_y, WIDTH - 52, 2115), radius=14,
                                    fill=GOLD_BG, outline=GOLD, width=3)
        self.svg.append(self.svg_rect(52, branch_y, WIDTH - 104, 358, GOLD_BG, GOLD, 3, 14, "10 7"))
        self.add_text(76, branch_y + 19, "OFFLINE TRAINING AND EVALUATION  ·  OPTIONAL", F_PHASE, INK, weight=True)
        col_w = 574
        branch_xs = [76, 713, 1350]
        branch_cols = [
            ("NER · MuRIL", [
                "Fine-tune token classification from BIO annotations.",
                "Track exact-span precision, recall, macro/micro F1 and token accuracy.",
                "Auto-annotated labels are weak supervision, not gold truth.",
            ]),
            ("TOPICS · E5 + LR", [
                "Train from reviewed bilingual topic labels; compare E5 and E5 + NER.",
                "Use macro-F1 for model selection; also report accuracy and language scores.",
                "Current saved selection is E5-only; NER fusion missed the gain threshold.",
            ]),
            ("SUMMARIES + CLUSTERS", [
                "Optional mT5 LoRA training uses reviewed English/Tamil bullets; record validation loss.",
                "ROUGE-1/2/L and chrF need human reference summaries.",
                "Clustering evaluation uses reviewed article pairs: accuracy, precision, recall and F1.",
            ]),
        ]
        for x, (title, points) in zip(branch_xs, branch_cols):
            self.add_text(x, branch_y + 76, title, F_CARD, GOLD, weight=True)
            cy = branch_y + 120
            for point in points:
                lines = wrap_text(self.draw, point, F_BODY, col_w - 30)
                self.draw.ellipse((x, cy + 9, x + 8, cy + 17), fill=GOLD)
                self.svg.append(f'<circle cx="{x + 4}" cy="{cy + 13}" r="4" fill="{GOLD}"/>')
                for i, line in enumerate(lines):
                    self.add_text(x + 18, cy + i * 26, line, F_BODY, BODY)
                cy += len(lines) * 26 + 10

        self.add_text(
            76, 2131,
            "SAVED SCORES  ·  Topics: E5 0.4806 vs E5+NER 0.4496 held-out macro F1  ·  NER MuRIL: 0.8815 macro F1 (weak labels)",
            F_FOOT, INK,
        )
        self.add_text(
            76, 2163,
            "Clustering macro F1: Tamil 0.4499 / English 0.4315  ·  Summary and fallback scores: not measured  ·  Full comparisons: src/backend/docs/model_evaluation_and_comparison.md",
            F_FOOT, INK,
        )

        # Main flow connectors are drawn after the boxes so the arrowheads
        # remain visible in both output formats.
        self.save()

    def _row_arrows(self, ordered_xs, y, w, h, direction):
        center_y = y + h // 2
        for index in range(2):
            if direction > 0:
                start = ordered_xs[index] + w + 3
                end = ordered_xs[index + 1] - 5
            else:
                start = ordered_xs[index] - 3
                end = ordered_xs[index + 1] + w + 5
            self.line([(start, center_y), (end, center_y)], arrow_at_end=True)

    def _phase_connector(self, x, previous_card_bottom, phase_y, next_row_y):
        # Route the handoff visibly into and out of the phase bar. The bar
        # labels each transition while keeping the main stages compact.
        self.line([(x, previous_card_bottom + 6), (x, phase_y - 5)], color=GREEN, width=5)
        self.line([(x, phase_y + 49), (x, next_row_y - 5)], color=GREEN, width=5)

    def save(self):
        self.image.save(PNG_PATH, format="PNG", optimize=True)
        svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{WIDTH}" height="{HEIGHT}" viewBox="0 0 {WIDTH} {HEIGHT}">',
               *self.svg, "</svg>"]
        SVG_PATH.write_text("\n".join(svg), encoding="utf-8")
        print(f"PNG: {PNG_PATH}")
        print(f"SVG: {SVG_PATH}")
        print(f"Size: {WIDTH} x {HEIGHT}")


if __name__ == "__main__":
    from build_architecture_slide import Flowchart

    Flowchart().build()
