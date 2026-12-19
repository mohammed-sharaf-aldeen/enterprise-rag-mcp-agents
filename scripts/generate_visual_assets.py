from pathlib import Path
import os
import textwrap

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch
from PIL import Image, ImageDraw, ImageFont


ROOT = Path(__file__).resolve().parents[1]
DOCS_DIR = ROOT / "docs"
SOCIAL_PATH = DOCS_DIR / "social-preview.png"
ARCHITECTURE_PATH = DOCS_DIR / "architecture.png"

BG = "#0B1220"
CARD = "#111C2E"
CARD_ALT = "#152238"
BORDER = "#2A3B55"
TEXT = "#F8FAFC"
MUTED = "#94A3B8"
ACCENT = "#38BDF8"
PURPLE = "#8B5CF6"
GREEN = "#34D399"


def font_path(name: str) -> str:
    windows_fonts = Path(os.environ.get("WINDIR", "C:/Windows")) / "Fonts"
    candidate = windows_fonts / name
    if candidate.exists():
        return str(candidate)
    return name


def wrap_text(draw, text, font, max_width):
    words = text.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textlength(candidate, font=font) <= max_width:
            current = candidate
            continue
        if current:
            lines.append(current)
            current = ""
        if draw.textlength(word, font=font) <= max_width:
            current = word
            continue
        for char in word:
            candidate = f"{current}{char}"
            if current and draw.textlength(candidate, font=font) > max_width:
                lines.append(current)
                current = char
            else:
                current = candidate
    if current:
        lines.append(current)
    return lines


def draw_fitted_text(
    draw,
    text,
    box,
    font_file,
    max_font,
    min_font,
    fill,
    line_spacing=6,
):
    left, top, right, bottom = box
    max_width = right - left
    max_height = bottom - top
    for size in range(max_font, min_font - 1, -1):
        font = ImageFont.truetype(font_file, size)
        lines = wrap_text(draw, text, font, max_width)
        multiline = "\n".join(lines)
        bbox = draw.multiline_textbbox(
            (0, 0),
            multiline,
            font=font,
            spacing=line_spacing,
        )
        width = bbox[2] - bbox[0]
        height = bbox[3] - bbox[1]
        if width <= max_width and height <= max_height:
            x = left + (max_width - width) / 2 - bbox[0]
            y = top + (max_height - height) / 2 - bbox[1]
            draw.multiline_text(
                (x, y),
                multiline,
                font=font,
                fill=fill,
                spacing=line_spacing,
                align="center",
            )
            actual = draw.multiline_textbbox(
                (x, y),
                multiline,
                font=font,
                spacing=line_spacing,
            )
            assert actual[0] >= left - 1
            assert actual[1] >= top - 1
            assert actual[2] <= right + 1
            assert actual[3] <= bottom + 1
            return
    raise AssertionError(f"Text does not fit: {text!r}")


def create_social_preview():
    width, height = 1280, 640
    image = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(image)

    bold = font_path("segoeuib.ttf")
    regular = font_path("segoeui.ttf")

    draw_fitted_text(
        draw,
        "Enterprise RAG & MCP Agents",
        (56, 42, 1224, 116),
        bold,
        52,
        38,
        TEXT,
    )
    draw_fitted_text(
        draw,
        "Grounded enterprise answers with RAG, MCP tools, and agentic automation",
        (56, 124, 1224, 166),
        regular,
        22,
        16,
        MUTED,
    )

    feature_cards = [
        ("Grounded RAG", "Semantic retrieval, citations, and a similarity threshold."),
        ("MCP Automation", "Policy search, leave lookup, and IT ticket actions."),
        ("Pydantic AI Agent", "Structured responses and tool-aware orchestration."),
        ("Streamlit Workspace", "Document Q&A and agent chat in one local UI."),
    ]
    card_x = [56, 400]
    card_y = [206, 368]
    card_w, card_h = 326, 144
    for index, (title, description) in enumerate(feature_cards):
        x = card_x[index % 2]
        y = card_y[index // 2]
        draw.rounded_rectangle(
            (x, y, x + card_w, y + card_h),
            radius=18,
            fill=CARD,
            outline=BORDER,
            width=2,
        )
        draw_fitted_text(
            draw,
            title,
            (x + 20, y + 16, x + card_w - 20, y + 58),
            bold,
            23,
            16,
            TEXT,
        )
        draw_fitted_text(
            draw,
            description,
            (x + 20, y + 68, x + card_w - 20, y + card_h - 18),
            regular,
            17,
            12,
            MUTED,
        )

    pipeline = (780, 206, 444, 306)
    px, py, pw, ph = pipeline
    draw.rounded_rectangle(
        (px, py, px + pw, py + ph),
        radius=20,
        fill=CARD_ALT,
        outline=BORDER,
        width=2,
    )
    draw_fitted_text(
        draw,
        "RAG + MCP Pipeline",
        (px + 24, py + 18, px + pw - 24, py + 58),
        bold,
        24,
        18,
        TEXT,
    )
    steps = [
        "Documents",
        "Embeddings + Vector Store",
        "Semantic Retrieval",
        "MCP Tools + AI Agents",
        "Grounded Response",
    ]
    start_y = py + 78
    row_h = 43
    for index, step in enumerate(steps):
        cy = start_y + index * row_h + 20
        if index:
            draw.line(
                (px + 39, cy - 33, px + 39, cy - 12),
                fill=BORDER,
                width=3,
            )
        draw.ellipse(
            (px + 25, cy - 14, px + 53, cy + 14),
            fill=ACCENT if index < 3 else PURPLE,
        )
        draw_fitted_text(
            draw,
            str(index + 1),
            (px + 27, cy - 12, px + 51, cy + 12),
            bold,
            15,
            11,
            BG,
        )
        draw_fitted_text(
            draw,
            step,
            (px + 72, cy - 18, px + pw - 24, cy + 18),
            regular,
            18,
            12,
            TEXT,
        )

    pills = [
        ("Python", 104),
        ("ChromaDB", 122),
        ("sentence-transformers", 210),
        ("Pydantic AI", 140),
        ("FastMCP", 116),
        ("Ollama / OpenAI", 176),
        ("Streamlit", 116),
    ]
    pill_y, pill_h, gap = 574, 44, 12
    pill_x = 56
    for label, pill_w in pills:
        draw.rounded_rectangle(
            (pill_x, pill_y, pill_x + pill_w, pill_y + pill_h),
            radius=22,
            fill=CARD,
            outline=BORDER,
            width=2,
        )
        draw_fitted_text(
            draw,
            label,
            (pill_x + 10, pill_y + 8, pill_x + pill_w - 10, pill_y + pill_h - 8),
            regular,
            16,
            11,
            TEXT,
        )
        pill_x += pill_w + gap

    assert pill_x - gap <= 1224
    image.save(SOCIAL_PATH)
    assert image.size == (1280, 640)


def fit_matplotlib_text(
    ax,
    text,
    box,
    renderer,
    max_font,
    min_font,
    color,
    weight="normal",
    wrap_width=24,
):
    left, bottom, right, top = box
    display_box = (
        ax.transAxes.transform((left, bottom)),
        ax.transAxes.transform((right, top)),
    )
    max_width = display_box[1][0] - display_box[0][0]
    max_height = display_box[1][1] - display_box[0][1]

    for size in range(max_font, min_font - 1, -1):
        wrapped = "\n".join(textwrap.wrap(text, width=wrap_width))
        artist = ax.text(
            (left + right) / 2,
            (bottom + top) / 2,
            wrapped,
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=size,
            fontweight=weight,
            color=color,
            linespacing=1.15,
        )
        bbox = artist.get_window_extent(renderer)
        if bbox.width <= max_width and bbox.height <= max_height:
            assert bbox.x0 >= display_box[0][0] - 1
            assert bbox.x1 <= display_box[1][0] + 1
            assert bbox.y0 >= display_box[0][1] - 1
            assert bbox.y1 <= display_box[1][1] + 1
            return artist, bbox
        artist.remove()
    raise AssertionError(f"Matplotlib text does not fit: {text!r}")


def create_architecture_diagram():
    fig, ax = plt.subplots(figsize=(16, 9), dpi=100)
    fig.patch.set_facecolor(BG)
    ax.set_facecolor(BG)
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis("off")

    fig.text(
        0.03,
        0.93,
        "Enterprise RAG + MCP Architecture",
        fontsize=30,
        fontweight="bold",
        color=TEXT,
        ha="left",
        va="top",
    )
    fig.text(
        0.03,
        0.865,
        "From internal documents to grounded, actionable answers",
        fontsize=16,
        color=MUTED,
        ha="left",
        va="top",
    )

    card_specs = [
        ("01", "Documents", "Markdown • Text • PDF", ACCENT),
        ("02", "Embeddings / Vector Store", "all-MiniLM-L6-v2 • ChromaDB", PURPLE),
        ("03", "Semantic Retrieval", "Cosine similarity • Top-k", GREEN),
        ("04", "MCP Tools & AI Agents", "Pydantic AI • FastMCP", ACCENT),
        ("05", "Grounded Enterprise Response", "Citations • Threshold guard", PURPLE),
    ]
    card_y, card_h, card_w = 0.30, 0.34, 0.17
    card_x = [0.025, 0.215, 0.405, 0.595, 0.785]

    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    title_boxes = []
    subtitle_boxes = []

    for index, (number, title, subtitle, accent) in enumerate(card_specs):
        x = card_x[index]
        patch = FancyBboxPatch(
            (x, card_y),
            card_w,
            card_h,
            boxstyle="round,pad=0.012,rounding_size=0.018",
            facecolor=CARD,
            edgecolor=BORDER,
            linewidth=2,
        )
        ax.add_patch(patch)
        ax.add_patch(
            Circle(
                (x + 0.035, card_y + card_h - 0.055),
                0.020,
                facecolor=accent,
                edgecolor="none",
                transform=ax.transAxes,
            )
        )
        ax.text(
            x + 0.035,
            card_y + card_h - 0.055,
            number,
            transform=ax.transAxes,
            ha="center",
            va="center",
            fontsize=11,
            fontweight="bold",
            color=BG,
        )

        title_artist, title_bbox = fit_matplotlib_text(
            ax,
            title,
            (x + 0.018, card_y + 0.14, x + card_w - 0.018, card_y + card_h - 0.08),
            renderer,
            17,
            11,
            TEXT,
            weight="bold",
            wrap_width=18,
        )
        subtitle_artist, subtitle_bbox = fit_matplotlib_text(
            ax,
            subtitle,
            (x + 0.018, card_y + 0.035, x + card_w - 0.018, card_y + 0.12),
            renderer,
            12,
            9,
            MUTED,
            wrap_width=26,
        )
        title_boxes.append(title_bbox)
        subtitle_boxes.append(subtitle_bbox)
        assert subtitle_bbox.y1 <= title_bbox.y0
        assert title_artist is not None and subtitle_artist is not None

    for index in range(len(card_specs) - 1):
        ax.annotate(
            "",
            xy=(card_x[index + 1], card_y + card_h / 2),
            xytext=(card_x[index] + card_w, card_y + card_h / 2),
            xycoords=ax.transAxes,
            textcoords=ax.transAxes,
            arrowprops={
                "arrowstyle": "-|>",
                "color": ACCENT,
                "linewidth": 2.5,
                "shrinkA": 2,
                "shrinkB": 2,
            },
        )

    fig.text(
        0.03,
        0.075,
        "Ingestion",
        fontsize=12,
        fontweight="bold",
        color=ACCENT,
        ha="left",
        va="center",
    )
    fig.text(
        0.13,
        0.075,
        "500-character chunks • 80-character overlap • persistent cosine index",
        fontsize=12,
        color=MUTED,
        ha="left",
        va="center",
    )
    fig.text(
        0.70,
        0.075,
        "LLM: Ollama or OpenAI",
        fontsize=12,
        fontweight="bold",
        color=GREEN,
        ha="left",
        va="center",
    )

    fig.savefig(
        ARCHITECTURE_PATH,
        dpi=100,
        facecolor=BG,
        bbox_inches="tight",
        pad_inches=0.12,
    )
    plt.close(fig)

    with Image.open(ARCHITECTURE_PATH) as architecture:
        assert architecture.width >= 1400
        assert architecture.height >= 800


def main():
    DOCS_DIR.mkdir(parents=True, exist_ok=True)
    create_social_preview()
    create_architecture_diagram()
    print(f"Created {SOCIAL_PATH}")
    print(f"Created {ARCHITECTURE_PATH}")


if __name__ == "__main__":
    main()
