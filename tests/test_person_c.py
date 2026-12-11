"""Person C contracts; validator doubles isolate the pending Person B module.

All generated images/traces live under pytest tmp_path, never submission/.
"""
import json
import unicodedata

import pytest
from PIL import Image

from lab25 import bonus, pipeline
from lab25.overlay import GOLD_COLOR, PRED_COLOR, draw_overlay, norm1000_to_pixels


@pytest.mark.parametrize("fields,reason", [
    ({"decision": "abstain", "abstain_reason": "occlusion"}, "OCCLUDED"),
    ({"decision": "APPROVE", "abstain": True}, "MISSING_EVIDENCE"),
    ({"abstain": True, "abstain_reason": "invented"}, "MISSING_EVIDENCE"),
])
def test_explicit_abstention_discards_box_without_calling_validator(monkeypatch, fields, reason):
    def unexpected(box):
        pytest.fail("Abstention must not require a box")
    monkeypatch.setattr(pipeline, "box_errors", unexpected)
    out = pipeline.enforce_consistency(fields, [100, 100, 500, 500])
    assert (out["decision"], out["abstain"], out["abstain_reason"], out["box_norm1000"]) == (
        "ABSTAIN", True, reason, None)


def test_consistency_normalizes_valid_decision_and_does_not_treat_string_false_as_true(monkeypatch):
    monkeypatch.setattr(pipeline, "box_errors", lambda box: [])
    fields = {"decision": " reject ", "abstain": "false", "abstain_reason": "BLURRY", "rationale": "intact"}
    out = pipeline.enforce_consistency(fields, [100.2, 200.6, 500.1, 800.8])
    assert out == {"decision": "REJECT", "abstain": False, "abstain_reason": None,
                   "box_norm1000": [100, 201, 500, 801], "rationale": "intact", "consistency_fix": None}
    assert fields["decision"] == " reject "  # no mutation of parsed model output


def test_consistency_uses_validator_and_rejects_box_that_becomes_invalid_after_rounding(monkeypatch):
    def validate(box):
        # Hand-checked area: 50.4*39.8=2005.92 but round(50.4)*round(39.8)=2000.
        return ["area too small"] if box == [0, 0, 50, 40] else []
    monkeypatch.setattr(pipeline, "box_errors", validate)
    out = pipeline.enforce_consistency({"decision": "APPROVE"}, [0, 0, 50.4, 39.8])
    assert out["decision"] == "ABSTAIN" and out["box_norm1000"] is None
    assert out["abstain_reason"] == "MISSING_EVIDENCE" and out["consistency_fix"]


def test_consistency_rejects_validator_error(monkeypatch):
    monkeypatch.setattr(pipeline, "box_errors", lambda box: ["outside image"])
    out = pipeline.enforce_consistency({"decision": "APPROVE"}, [-1, 0, 500, 500])
    assert out["decision"] == "ABSTAIN" and out["box_norm1000"] is None and out["consistency_fix"]


@pytest.mark.parametrize("fields", [{}, {"decision": "maybe"}, {"decision": 1}, None])
def test_consistency_missing_or_unusable_fields_fails_closed(fields):
    out = pipeline.enforce_consistency(fields, None)
    assert out["decision"] == "ABSTAIN" and out["abstain_reason"] == "MISSING_EVIDENCE"
    assert out["consistency_fix"]


def test_overlay_keeps_original_and_handles_abstention(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (320, 180), "white").save(source)
    original = source.read_bytes()
    out = draw_overlay(source, [100, 200, 900, 800], None, tmp_path / "nested" / "overlay.dat")
    with Image.open(out) as im:
        assert im.format == "PNG" and im.size == (320, 180)
        assert im.getpixel((32, 80)) == GOLD_COLOR
        assert PRED_COLOR not in {color for _, color in im.getcolors(320 * 180)}
    assert source.read_bytes() == original


def test_overlay_respects_exif_orientation_and_draws_full_edge(tmp_path):
    source = tmp_path / "rotated.jpg"
    exif = Image.Exif()
    exif[274] = 6
    Image.new("RGB", (80, 120), "white").save(source, exif=exif)
    out = draw_overlay(source, None, [0, 0, 1000, 1000], tmp_path / "out.png")
    with Image.open(out) as im:
        assert im.size == (120, 80)
        assert im.getpixel((119, 70)) == PRED_COLOR
        assert im.getpixel((60, 79)) == PRED_COLOR


def test_overlay_caption_and_no_boxes(tmp_path):
    source = tmp_path / "source.png"
    Image.new("RGB", (240, 160), "white").save(source)
    out = draw_overlay(source, None, None, tmp_path / "out.png", caption="ABSTAIN\nBLURRY")
    with Image.open(out) as im:
        assert im.getpixel((0, 0)) == (0, 0, 0)
        assert im.getpixel((239, 159)) == (255, 255, 255)
    assert norm1000_to_pixels([100, 200, 500, 1000], 640, 480) == [64, 96, 320, 480]


@pytest.mark.parametrize("box,pixel", [
    ([-50, -20, 50, 50], (0, 0)),
    ([950, 950, 1050, 1050], (99, 99)),
    ([1000, 1000, 1000, 1000], (99, 99)),
])
def test_crop_expands_near_edges_without_padding_or_losing_requested_region(box, pixel):
    im = Image.new("RGB", (100, 100), "white")
    im.putpixel(pixel, (255, 0, 0))
    cropped = bonus.crop_norm1000(im, box)
    assert cropped.size == (448, 448)
    assert min(cropped.getchannel("G").getextrema()) < 250
    assert cropped.getpixel((224, 224)) == (255, 255, 255)


def test_crop_tiny_source_uses_available_pixels_and_does_not_shrink_large_crop():
    im = Image.new("RGB", (8, 4), (20, 40, 60))
    assert bonus.crop_norm1000(im, [500, 500, 500, 500]).size == (896, 448)
    large = Image.new("RGB", (1000, 500), "white")
    assert bonus.crop_norm1000(large, [0, 0, 1000, 1000]).size == (1000, 500)
    assert large.size == (1000, 500)


@pytest.mark.parametrize("box", [None, [], [1, 2, 3], [True, 0, 1000, 1000], [0, 0, float('nan'), 1000]])
def test_crop_invalid_tool_arguments_raise_clear_error(box):
    with pytest.raises(ValueError):
        bonus.crop_norm1000(Image.new("RGB", (100, 100)), box)


@pytest.mark.parametrize("pred,gold,expected", [
    ("  ĐẶNG\tVĂN\nA  ", "đặng văn a", (0.0, 0.0, 0.0)),
    (unicodedata.normalize("NFD", "Tiếng Việt"), "Tiếng Việt", (0.0, 0.0, 0.0)),
    ("d", "đ", (1.0, 0.0, 1.0)),
    ("", "a", (1.0, 1.0, 0.0)),
    ("", "", (0.0, 0.0, 0.0)),
    ("abc", "", (1.0, 1.0, 0.0)),
    ("aaaa", "a", (3.0, 3.0, 0.0)),
    ("e", "ế", (1.0, 0.0, 1.0)),
])
def test_cer_handles_unicode_empty_text_and_insertions(pred, gold, expected):
    result = bonus.diacritic_cer(pred, gold)
    assert (result["cer"], result["cer_no_diacritics"], result["diacritic_share"]) == expected


def test_som_rejects_bool_float_and_non_integer_strings():
    assert bonus.som_ids_to_box([True, False, 6.0, 1.5, "6.0", "garbage"]) is None
    assert bonus.som_ids_to_box([" 6 ", 6, None, 17]) == [250, 250, 500, 500]
    assert bonus.som_ids_to_box([2, 5], rows=2, cols=3) == [333, 0, 667, 1000]


def test_zoom_tool_loop_uses_crop_and_logs_separate_trace(tmp_path):
    from client import VLMClient
    from lab25.constants import SYNTHETIC_MARKER_KEY
    from PIL.PngImagePlugin import PngInfo
    path = tmp_path / "handwriting.png"
    meta = PngInfo()
    meta.add_text(SYNTHETIC_MARKER_KEY, json.dumps({"kind": "invoice", "box": [100, 200, 600, 700],
                                                 "total_text": "250.000đ"}))
    Image.new("RGB", (640, 480), "white").save(path, pnginfo=meta)
    client = VLMClient(tmp_path / "bonus_traces.jsonl", backend="mock")
    result = bonus.zoom_agent(client, path, "test_invoice", "Read the handwriting", tmp_path / "crops")
    assert result["answer"] == "250.000đ" and len(result["trace_ids"]) == 2
    assert len(result["zoom_steps"]) == 1
    assert (tmp_path / "crops" / result["zoom_steps"][0]["crop"]).exists()
    assert not (tmp_path / "raw_traces.jsonl").exists()
