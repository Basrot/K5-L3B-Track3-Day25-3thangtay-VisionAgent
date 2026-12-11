"""Bước 6 — Visual overlay: Gold box (xanh lá) + Predicted box (đỏ)."""
from __future__ import annotations

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps

GOLD_COLOR = (0, 200, 0)
PRED_COLOR = (230, 0, 0)


def norm1000_to_pixels(box, img_w: int, img_h: int) -> list[int]:
    """[xmin, ymin, xmax, ymax] 0–1000 -> pixel của ảnh kích thước (img_w, img_h)."""
    return [round(value * size / 1000) for value, size in zip(box, (img_w, img_h, img_w, img_h))]


def draw_overlay(image_path, gold_box, pred_box, out_path, caption: str = "") -> Path:
    """Vẽ gold (xanh lá) và pred (đỏ) lên ảnh gốc, lưu PNG vào out_path.

    - gold_box / pred_box: box 0–1000 hoặc None (bỏ qua box None).
    - Độ dày nét tỉ lệ với kích thước ảnh (≥ 3 px), có nhãn "GOLD"/"PRED".
    - caption (tuỳ chọn) in ở góc trên trái trên nền đen.
    """
    with Image.open(image_path) as source:
        image = ImageOps.exif_transpose(source).convert("RGB")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()
    width, height = image.size
    line_width = max(3, min(width, height) // 200)
    for box, color, label in ((gold_box, GOLD_COLOR, "GOLD"), (pred_box, PRED_COLOR, "PRED")):
        if box is None:
            continue
        x1, y1, x2, y2 = norm1000_to_pixels(box, width, height)
        # A normalized far edge of 1000 maps to width/height, outside the last pixel.
        coords = (max(0, min(width - 1, x1)), max(0, min(height - 1, y1)),
                  max(0, min(width - 1, x2)), max(0, min(height - 1, y2)))
        draw.rectangle(coords, outline=color, width=line_width)
        label_box = draw.textbbox((0, 0), label, font=font)
        label_height = label_box[3] - label_box[1] + 4
        label_width = label_box[2] - label_box[0] + 4
        tx = max(0, min(width - label_width, x1))
        ty = max(0, y1 - label_height)
        draw.rectangle((tx, ty, tx + label_width, ty + label_height), fill=color)
        draw.text((tx + 2, ty + 2 - label_box[1]), label, font=font, fill="white")
    if caption:
        bounds = draw.multiline_textbbox((2, 2), caption, font=font)
        draw.rectangle((0, 0, bounds[2] + 2, bounds[3] + 2), fill="black")
        draw.multiline_text((2, 2), caption, font=font, fill="white")
    out_path = Path(out_path)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    image.save(out_path, format="PNG")
    return out_path
