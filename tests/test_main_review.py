"""Read-only review contracts, using hand-checked temporary fixtures, never submission data."""
import json
from types import SimpleNamespace

import pytest
from PIL import Image

from client import TraceLogger
from lab25.io_utils import sha256_file, write_jsonl


def test_review_requires_exact_three_ids_before_scoring(tmp_path):
    from review_main import review_main
    write_jsonl(tmp_path / "gold.jsonl", [
        {"image_id": name, "split": "main", "category": category, "has_handwriting": category == "invoice"}
        for name, category in (("dmg", "damage"), ("pod", "pod"), ("inv", "invoice"))
    ])
    write_jsonl(tmp_path / "predictions_main.jsonl", [{"image_id": "dmg"}] * 3)
    with pytest.raises(ValueError, match="prediction"):
        review_main(tmp_path, None)


def test_trace_review_rejects_broken_chain_and_duplicate_ids(tmp_path):
    from review_main import verified_traces
    path = tmp_path / "traces.jsonl"
    logger = TraceLogger(path)
    row = logger.log({"trace_id": "first", "raw_response": "test fixture"})
    assert set(verified_traces(path)) == {"first"}
    row["raw_response"] = "changed"
    write_jsonl(path, [row])
    with pytest.raises(ValueError, match="hash"):
        verified_traces(path)
    path.unlink()
    logger = TraceLogger(path)
    logger.log({"trace_id": "same"})
    logger.log({"trace_id": "same"})
    with pytest.raises(ValueError, match="trace_id"):
        verified_traces(path)


@pytest.fixture
def main_artifacts(tmp_path, monkeypatch):
    import review_main as review
    # These are Person B interfaces, not implementations under test here. Three equal boxes
    # have independently known IoU 1; the review must still invalidate bad trace linkage.
    monkeypatch.setattr(review, "iou", lambda a, b: 1.0 if a == b else 0.0)
    monkeypatch.setattr(review, "prediction_errors", lambda p: [])
    monkeypatch.setattr(review, "box_errors", lambda box: [])
    monkeypatch.setattr(review, "wilson_ci", lambda k, n: (0.4385, 1.0) if k == 3 else (0.2077, 0.9385))
    monkeypatch.setattr(review, "enforce_consistency", lambda fields, box: {
        "decision": fields["decision"], "abstain": False, "abstain_reason": None, "box_norm1000": box})
    logger = TraceLogger(tmp_path / "raw_traces.jsonl")
    gold, preds = [], []
    for index, category in enumerate(("damage", "pod", "invoice")):
        iid = f"test_{category}"
        image = tmp_path / "images" / "main" / f"{iid}.png"
        image.parent.mkdir(parents=True, exist_ok=True)
        Image.new("RGB", (200, 100), (index * 30, 60, 80)).save(image)
        box = [100, 100, 500, 500]
        digest = sha256_file(image)
        gold.append({"image_id": iid, "split": "main", "category": category,
                     "has_handwriting": category == "invoice", "file": f"images/main/{iid}.png",
                     "gold_box_norm1000": box, "gold_decision": "APPROVE", "sha256": digest})
        logger.log({"trace_id": iid, "image_id": iid, "stage": "main", "backend": "openai",
                    "model": "Qwen/Qwen3-VL-4B-Instruct", "image_sha256": digest,
                    "raw_response": json.dumps({"decision": "APPROVE", "bbox_2d": box}),
                    "latency_ms": 10, "processed_image_wh": [400, 200]})
        preds.append({"image_id": iid, "category": category, "trace_id": iid, "decision": "APPROVE",
                      "abstain": False, "abstain_reason": None, "box_norm1000": box,
                      "model_name": "Qwen/Qwen3-VL-4B-Instruct", "latency_ms": 10, "variant": "baseline"})
    write_jsonl(tmp_path / "gold.jsonl", gold)
    write_jsonl(tmp_path / "predictions_main.jsonl", preds)
    return tmp_path, SimpleNamespace(to_standard_box=lambda box, w, h: box)


def test_main_review_scores_without_stress_and_includes_handwriting_evidence(main_artifacts):
    from review_main import review_main, render_review
    sub, converter = main_artifacts
    result = review_main(sub, converter)
    assert result["n"] == 3 and result["miou"] == 1.0
    assert result["strict_joint_pass"] == result["decision_correct"] == result["iou_pass"] == 3
    text = render_review(result, sub, sub.parent / "review.md")
    assert "test_invoice" in text and "bbox_2d" in text and "95% Wilson" in text
    assert "overlays/test_invoice.png" in text.replace("\\", "/")
    assert not (sub / "predictions_stress.jsonl").exists()


@pytest.mark.parametrize("change", ["trace_id", "trace_id_list", "trace_id_object", "box", "decision", "model", "image", "latency"])
def test_bad_linkage_counts_as_invalid_without_reducing_denominator(main_artifacts, change):
    from review_main import review_main
    sub, converter = main_artifacts
    preds = [json.loads(line) for line in (sub / "predictions_main.jsonl").read_text().splitlines()]
    if change == "trace_id":
        preds[0]["trace_id"] = "test_invoice"
    elif change == "trace_id_list":
        preds[0]["trace_id"] = []
    elif change == "trace_id_object":
        preds[0]["trace_id"] = {}
    elif change == "box":
        preds[0]["box_norm1000"] = [100, 100, 600, 600]
    elif change == "decision":
        preds[0]["decision"] = "REJECT"
    elif change == "model":
        preds[0]["model_name"] = "mock-vlm"
    elif change == "image":
        Image.new("RGB", (200, 100), "red").save(sub / "images/main/test_damage.png")
    else:
        preds[0]["latency_ms"] = 0
    write_jsonl(sub / "predictions_main.jsonl", preds)
    result = review_main(sub, converter)
    assert result["n"] == 3 and result["strict_joint_pass"] == 2
    assert result["rows"][0]["errors"] and not result["rows"][0]["valid"]


def test_converter_uses_server_processed_dimensions(main_artifacts):
    from review_main import review_main
    sub, _ = main_artifacts
    sizes = []
    def convert(box, width, height):
        sizes.append((width, height))
        return box
    review_main(sub, SimpleNamespace(to_standard_box=convert))
    assert sizes == [(400, 200)] * 3


def test_review_does_not_overwrite_submission_or_source_artifacts(main_artifacts):
    from review_main import main
    sub, _ = main_artifacts
    output = sub / "report.md"
    output.write_text("team report", encoding="utf-8")
    with pytest.raises(SystemExit) as exc:
        main(["--submission", str(sub), "--output", str(output)])
    assert exc.value.code == 2 and output.read_text() == "team report"
