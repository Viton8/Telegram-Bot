"""Собирает карточки лекции в media/cards из текстов content/lessons.py."""

from __future__ import annotations

import re
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from content.lessons import LESSONS  # noqa: E402

OUT = ROOT / "media" / "cards"
W = 1080

BG = (11, 18, 32)
CARD = (22, 32, 51)
WHITE = (248, 250, 252)
MUTED = (148, 163, 184)
CODE_BG = (8, 14, 26)

THEMES = {
    "db_connect": ((45, 212, 191), "Подключение"),
    "data_ops": ((96, 165, 250), "Данные"),
    "visualization": ((196, 141, 253), "Визуализация"),
    "integration": ((251, 191, 36), "Компоненты"),
}

FONT_TITLE = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 54)
FONT_BODY = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 34)
FONT_BODY_B = ImageFont.truetype(r"C:\Windows\Fonts\segoeuib.ttf", 34)
FONT_SMALL = ImageFont.truetype(r"C:\Windows\Fonts\segoeui.ttf", 26)
FONT_CODE = ImageFont.truetype(r"C:\Windows\Fonts\consola.ttf", 30)


def _strip_inline(text: str) -> str:
    text = re.sub(r"</?(b|i|code)>", "", text)
    return text.replace("&lt;", "<").replace("&gt;", ">").replace("&amp;", "&")


def _blocks(html: str) -> list[tuple[str, str]]:
    chunks = re.split(r"<pre>|</pre>", html)
    blocks: list[tuple[str, str]] = []
    for index, chunk in enumerate(chunks):
        if index % 2 == 1:
            blocks.append(("code", chunk.strip("\n")))
            continue
        chunk = chunk.strip("\n")
        if chunk.strip():
            blocks.append(("text", chunk))
    return blocks


def _wrap(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, width: int) -> list[str]:
    words = text.split()
    if not words:
        return [""]
    lines: list[str] = []
    current = words[0]
    for word in words[1:]:
        trial = f"{current} {word}"
        if draw.textlength(trial, font=font) <= width:
            current = trial
        else:
            lines.append(current)
            current = word
    lines.append(current)
    return lines


def _wrap_code(draw: ImageDraw.ImageDraw, text: str, width: int) -> list[str]:
    if not text:
        return [" "]
    if draw.textlength(text, font=FONT_CODE) <= width:
        return [text]
    lines: list[str] = []
    current = ""
    for token in re.findall(r"\s+|\S+", text):
        trial = current + token
        if draw.textlength(trial, font=FONT_CODE) <= width:
            current = trial
            continue
        if current.strip():
            lines.append(current.rstrip())
        current = token.lstrip() if lines else token
        if draw.textlength(current, font=FONT_CODE) > width:
            chunk = ""
            for char in current:
                if draw.textlength(chunk + char, font=FONT_CODE) <= width:
                    chunk += char
                else:
                    lines.append(chunk)
                    chunk = char
            current = chunk
    if current:
        lines.append(current.rstrip())
    return lines or [" "]


def _text_lines(draw: ImageDraw.ImageDraw, html: str, width: int) -> list[tuple[str, str]]:
    """Возвращает (kind, line): title, body, callout, code."""
    lines: list[tuple[str, str]] = []
    title_taken = False
    for kind, raw in _blocks(html):
        if kind == "code":
            for code_line in raw.splitlines() or [""]:
                for wrapped in _wrap_code(draw, code_line, width - 36):
                    lines.append(("code", wrapped))
            lines.append(("gap", ""))
            continue
        for paragraph in re.split(r"\n+", raw):
            plain = _strip_inline(paragraph).strip()
            if not plain:
                continue
            bold = paragraph.strip().startswith("<b>") and paragraph.strip().endswith("</b>")
            if bold and not title_taken:
                for wrapped in _wrap(draw, plain, FONT_TITLE, width):
                    lines.append(("title", wrapped))
                title_taken = True
                continue
            style = "callout" if plain.startswith(("Зачем:", "Частая ошибка:")) else "body"
            font = FONT_BODY
            for wrapped in _wrap(draw, plain, font, width - (28 if style == "callout" else 0)):
                lines.append((style, wrapped))
            lines.append(("gap", ""))
    while lines and lines[-1][0] == "gap":
        lines.pop()
    return lines


def _measure(lines: list[tuple[str, str]]) -> int:
    height = 210
    for kind, _ in lines:
        if kind == "title":
            height += 70
        elif kind == "code":
            height += 42
        elif kind == "gap":
            height += 8
        elif kind == "callout":
            height += 48
        else:
            height += 48
    return height + 160


def _rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int, fill: tuple[int, int, int]) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=fill)


def _diagram(draw: ImageDraw.ImageDraw, lesson_id: str, accent: tuple[int, int, int], top: int) -> int:
    if lesson_id == "db_connect":
        _rounded(draw, (120, top, 420, top + 160), 28, (30, 41, 59))
        _rounded(draw, (660, top, 960, top + 160), 28, accent)
        draw.text((180, top + 58), "Клиент", font=FONT_BODY_B, fill=WHITE)
        draw.text((730, top + 58), "Сервер", font=FONT_BODY_B, fill=(11, 18, 32))
        draw.line((430, top + 80, 640, top + 80), fill=accent, width=8)
        draw.polygon([(640, top + 64), (680, top + 80), (640, top + 96)], fill=accent)
        return top + 200
    if lesson_id == "data_ops":
        labels = ["SQL", "План", "Ответ"]
        x = 120
        for label in labels:
            _rounded(draw, (x, top, x + 220, top + 120), 24, (30, 41, 59))
            draw.text((x + 70, top + 40), label, font=FONT_BODY_B, fill=accent)
            if label != "Ответ":
                draw.line((x + 230, top + 60, x + 280, top + 60), fill=accent, width=6)
            x += 300
        return top + 160
    if lesson_id == "visualization":
        colors = [accent, (96, 165, 250), (251, 191, 36), (248, 113, 113)]
        box = (390, top, 690, top + 300)
        start = -90
        for extent, color in zip((120, 80, 90, 70), colors):
            draw.pieslice(box, start=start, end=start + extent, fill=color)
            start += extent
        draw.ellipse((480, top + 90, 600, top + 210), fill=CARD)
        return top + 340
    labels = ["Экран", "Сервис", "База"]
    y = top
    for label in labels:
        _rounded(draw, (280, y, 800, y + 100), 24, (30, 41, 59))
        draw.text((470, y + 30), label, font=FONT_BODY_B, fill=accent)
        if label != "База":
            draw.line((540, y + 104, 540, y + 140), fill=accent, width=6)
        y += 150
    return y


def render_card(lesson_id: str, index: int, total: int, html: str | None, diagram: bool) -> Path:
    accent, section = THEMES[lesson_id]
    probe = ImageDraw.Draw(Image.new("RGB", (W, 10)))
    lines = _text_lines(probe, html or "", W - 200) if html else []
    extra = 360 if diagram else 0
    height = _measure(lines) + extra
    image = Image.new("RGB", (W, height), BG)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 18, height), fill=accent)
    draw.ellipse((760, -160, 1240, 280), fill=(accent[0], accent[1], accent[2]))
    overlay = Image.new("RGB", (W, height), BG)
    overlay_draw = ImageDraw.Draw(overlay)
    overlay_draw.ellipse((760, -160, 1240, 280), fill=accent)
    image = Image.blend(image, overlay, 0.18)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 18, height), fill=accent)

    _rounded(draw, (64, 56, 1016, height - 56), 36, CARD)
    draw.text((104, 96), f"{section}   ·   шаг {index + 1} из {total}", font=FONT_SMALL, fill=accent)

    y = 150
    if diagram:
        y = _diagram(draw, lesson_id, accent, y + 10)

    cursor = 0
    title_underlined = False
    while cursor < len(lines):
        kind, line = lines[cursor]
        if kind == "title":
            y += 8
            draw.text((104, y), line, font=FONT_TITLE, fill=WHITE)
            y += 68
            if not title_underlined:
                draw.line((104, y, 360, y), fill=accent, width=6)
                y += 24
                title_underlined = True
        elif kind == "code":
            block = [line]
            cursor += 1
            while cursor < len(lines) and lines[cursor][0] == "code":
                block.append(lines[cursor][1])
                cursor += 1
            _rounded(draw, (96, y, 984, y + 42 * len(block) + 16), 16, CODE_BG)
            for offset, code_line in enumerate(block):
                draw.text((116, y + 10 + offset * 42), code_line, font=FONT_CODE, fill=(186, 230, 253))
            y += 42 * len(block) + 32
            continue
        elif kind == "gap":
            y += 6
        elif kind == "callout":
            block = [line]
            cursor += 1
            while cursor < len(lines) and lines[cursor][0] == "callout":
                block.append(lines[cursor][1])
                cursor += 1
            box_h = 20 + 46 * len(block)
            _rounded(draw, (96, y, 984, y + box_h), 16, (30, 41, 59))
            draw.rectangle((96, y, 108, y + box_h), fill=accent)
            for offset, callout_line in enumerate(block):
                draw.text((128, y + 10 + offset * 46), callout_line, font=FONT_BODY_B, fill=WHITE)
            y += box_h + 16
            continue
        else:
            draw.text((104, y), line, font=FONT_BODY, fill=WHITE)
            y += 48
        cursor += 1

    draw.text((104, height - 108), "DataBase Assistant", font=FONT_SMALL, fill=MUTED)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{lesson_id}_{index:02d}.png"
    image.save(path, "PNG")
    return path


def main() -> None:
    for lesson_id, meta in LESSONS.items():
        steps = meta["steps"]
        for index, step in enumerate(steps):
            html = step.get("text")
            caption = step.get("caption")
            diagram = step.get("kind") == "photo"
            source = html or f"<b>Схема</b>\n\n{caption or ''}"
            path = render_card(lesson_id, index, len(steps), source, diagram)
            print(path.name, path.stat().st_size)


if __name__ == "__main__":
    main()
