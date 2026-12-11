"""converter.py — quy đổi box thô của model về chuẩn DUY NHẤT của Lab 25:
[xmin, ymin, xmax, ymax] trong hệ 0–1000.

Điền 2 hằng số theo KẾT QUẢ convention_probe.json (đừng đoán!), rồi hoàn thiện to_standard_box.
Script chấm của TA import file này và kiểm tra nó khớp với convention_probe.json.
"""

# Kết quả thăm dò trên Qwen3-VL-4B (xem convention_probe.json -> inferred_scale / inferred_order)
# Measured via the real Qwen endpoint on the current three candidate probe images.
# Coordinate calibration does not establish the source images' BYOD eligibility.
INFERRED_SCALE = "norm1000"  # "norm1000" | "relative01" | "absolute_pixels"
INFERRED_ORDER = "xyxy"  # "xyxy" | "yxyx"


def to_standard_box(raw_box, img_w, img_h):
    """raw_box (4 số theo quy ước của model) -> [xmin, ymin, xmax, ymax] 0–1000 (float).

    - Đổi thứ tự trục theo INFERRED_ORDER, đổi thang đo theo INFERRED_SCALE
      (absolute_pixels: chia cho img_w / img_h rồi × 1000).
    - Sắp xếp lại để xmin <= xmax, ymin <= ymax; clip vào [0, 1000].
    """
    import math

    if INFERRED_SCALE not in ("norm1000", "relative01", "absolute_pixels"):
        raise ValueError("Set INFERRED_SCALE from convention_probe.json before converting boxes")
    if INFERRED_ORDER not in ("xyxy", "yxyx"):
        raise ValueError("Set INFERRED_ORDER from convention_probe.json before converting boxes")
    if isinstance(img_w, bool) or isinstance(img_h, bool) or img_w <= 0 or img_h <= 0:
        raise ValueError("image width and height must be positive")
    try:
        if raw_box is None or len(raw_box) != 4 or any(isinstance(v, bool) for v in raw_box):
            raise ValueError("raw_box must contain exactly four numbers")
        values = [float(v) for v in raw_box]
    except (TypeError, OverflowError) as exc:
        raise ValueError("raw_box must contain exactly four numbers") from exc
    if not all(math.isfinite(v) for v in values):
        raise ValueError("raw_box coordinates must be finite")

    if INFERRED_ORDER == "yxyx":
        y1, x1, y2, x2 = values
    else:
        x1, y1, x2, y2 = values

    if INFERRED_SCALE == "relative01":
        x1, x2 = x1 * 1000.0, x2 * 1000.0
        y1, y2 = y1 * 1000.0, y2 * 1000.0
    elif INFERRED_SCALE == "absolute_pixels":
        x1, x2 = x1 / img_w * 1000.0, x2 / img_w * 1000.0
        y1, y2 = y1 / img_h * 1000.0, y2 / img_h * 1000.0

    xmin, xmax = sorted((x1, x2))
    ymin, ymax = sorted((y1, y2))
    return [round(min(1000.0, max(0.0, v)), 1) for v in (xmin, ymin, xmax, ymax)]
