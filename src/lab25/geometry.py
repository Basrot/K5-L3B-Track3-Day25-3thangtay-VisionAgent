"""Hình học box & thống kê. Hệ chuẩn duy nhất: [xmin, ymin, xmax, ymax] trong 0–1000."""
from __future__ import annotations

import math

from .constants import ABSTAIN_REASONS, BOX_AREA_MAX, BOX_AREA_MIN, DECISIONS


def iou(box_a, box_b) -> float:
    """IoU của 2 box [xmin, ymin, xmax, ymax] (cùng hệ toạ độ).

    - Trả 0.0 nếu một trong hai box là None / rỗng / suy biến (diện tích 0).
    - Kết quả nằm trong [0, 1].
    """
    def bounds(box):
        if box is None:
            return None
        try:
            if len(box) != 4 or any(isinstance(v, bool) for v in box):
                return None
            values = tuple(float(v) for v in box)
        except (TypeError, ValueError, OverflowError):
            return None
        if not all(math.isfinite(v) for v in values):
            return None
        x1, y1, x2, y2 = values
        if x2 <= x1 or y2 <= y1:
            return None
        return values

    a, b = bounds(box_a), bounds(box_b)
    if a is None or b is None:
        return 0.0

    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    intersection_w = max(0.0, min(ax2, bx2) - max(ax1, bx1))
    intersection_h = max(0.0, min(ay2, by2) - max(ay1, by1))
    intersection = intersection_w * intersection_h
    area_a = (ax2 - ax1) * (ay2 - ay1)
    area_b = (bx2 - bx1) * (by2 - by1)
    union = area_a + area_b - intersection
    if union <= 0.0:
        return 0.0
    return min(1.0, max(0.0, intersection / union))


def box_area_ratio(box) -> float:
    """Tỉ lệ diện tích box (0–1000) so với toàn ảnh."""
    x1, y1, x2, y2 = map(float, box)
    return max(0.0, x2 - x1) * max(0.0, y2 - y1) / 1_000_000.0


def box_errors(box) -> list[str]:
    """Danh sách lỗi của một box chuẩn 0–1000 (rỗng = hợp lệ).

    Quy tắc (theo đề, Bước 5 – quy tắc 2):
      * đúng 4 số (int/float, không phải bool, không NaN)
      * 0 <= xmin < xmax <= 1000 và 0 <= ymin < ymax <= 1000
      * BOX_AREA_MIN < area_ratio < BOX_AREA_MAX
    """
    errors = []
    if box is None:
        return ["box must contain exactly four numbers"]
    try:
        if len(box) != 4:
            return ["box must contain exactly four numbers"]
    except TypeError:
        return ["box must contain exactly four numbers"]

    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           for value in box):
        return ["box coordinates must be finite numbers"]
    try:
        values = [float(value) for value in box]
    except (TypeError, ValueError, OverflowError):
        return ["box coordinates must be finite numbers"]
    if not all(math.isfinite(value) for value in values):
        return ["box coordinates must be finite numbers"]

    xmin, ymin, xmax, ymax = values
    if not (0 <= xmin < xmax <= 1000 and 0 <= ymin < ymax <= 1000):
        errors.append("box coordinates must satisfy 0 <= min < max <= 1000")
        return errors

    area_ratio = (xmax - xmin) * (ymax - ymin) / 1_000_000.0
    if not BOX_AREA_MIN < area_ratio < BOX_AREA_MAX:
        errors.append("box area ratio must be strictly between configured limits")
    return errors


def prediction_errors(pred: dict) -> list[str]:
    """Kiểm tra schema + nhất quán abstain/box của 1 dòng prediction (rỗng = hợp lệ).

    Quy tắc 1: abstain == True  -> decision == "ABSTAIN", abstain_reason ∈ ABSTAIN_REASONS,
                                   box_norm1000 là None hoặc [].
    Quy tắc 2: abstain == False -> decision ∈ {APPROVE, REJECT}, abstain_reason là None,
                                   box_norm1000 hợp lệ theo box_errors().
    Cũng yêu cầu: image_id (str), category (str), latency_ms > 0, model_name (str).
    """
    if not isinstance(pred, dict):
        return ["prediction must be an object"]

    errors = []
    for field in ("image_id", "category", "model_name"):
        if not isinstance(pred.get(field), str):
            errors.append(f"{field} must be a string")

    latency = pred.get("latency_ms")
    try:
        valid_latency = (not isinstance(latency, bool)
                         and isinstance(latency, (int, float))
                         and math.isfinite(float(latency)) and latency > 0)
    except (OverflowError, TypeError, ValueError):
        valid_latency = False
    if not valid_latency:
        errors.append("latency_ms must be a positive finite number")

    abstain = pred.get("abstain")
    if not isinstance(abstain, bool):
        errors.append("abstain must be a boolean")
        return errors

    decision = pred.get("decision")
    reason = pred.get("abstain_reason")
    box = pred.get("box_norm1000")
    if abstain:
        if decision != "ABSTAIN":
            errors.append("abstaining prediction must have decision ABSTAIN")
        if reason not in ABSTAIN_REASONS:
            errors.append("abstaining prediction has an invalid abstain_reason")
        if "box_norm1000" not in pred:
            errors.append("abstaining prediction must include box_norm1000 as null or empty")
        elif box not in (None, []):
            errors.append("abstaining prediction must not contain a box")
    else:
        if decision not in ("APPROVE", "REJECT"):
            errors.append("non-abstaining decision must be APPROVE or REJECT")
        if "abstain_reason" not in pred:
            errors.append("non-abstaining prediction must include abstain_reason as null")
        if reason is not None:
            errors.append("non-abstaining prediction must have no abstain_reason")
        errors.extend(f"box_norm1000: {error}" for error in box_errors(box))
    return errors


def wilson_ci(k: int, n: int, z: float = 1.96) -> tuple[float, float]:
    """Khoảng tin cậy Wilson score cho tỉ lệ k/n. n == 0 -> (0.0, 1.0)."""
    if isinstance(n, bool) or not isinstance(n, int) or n < 0:
        raise ValueError("n must be a non-negative integer")
    if isinstance(k, bool) or not isinstance(k, int) or k < 0 or k > n:
        raise ValueError("k must be an integer between 0 and n")
    try:
        valid_z = (not isinstance(z, bool) and isinstance(z, (int, float))
                   and math.isfinite(float(z)) and z > 0)
    except (OverflowError, TypeError, ValueError):
        valid_z = False
    if not valid_z:
        raise ValueError("z must be a positive finite number")
    if n == 0:
        return (0.0, 1.0)

    p = k / n
    z2 = float(z) ** 2
    denominator = 1.0 + z2 / n
    center = (p + z2 / (2.0 * n)) / denominator
    margin = (float(z) * math.sqrt(p * (1.0 - p) / n + z2 / (4.0 * n * n))) / denominator
    return (max(0.0, center - margin), min(1.0, center + margin))
